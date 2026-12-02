# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/common/wg_async.py
from __future__ import absolute_import, division
import sys
import time
import weakref
from collections import deque
from future.utils import raise_
from past.builtins import xrange
from soft_exception import SoftException
import BigWorld
from BWUtil import AsyncReturn
from functools import wraps, partial
from inspect import isgeneratorfunction
from constants import IS_DEVELOPMENT, IS_CLIENT, IS_BOT, IS_BASEAPP, IS_CELLAPP
from debug_utils import LOG_CURRENT_EXCEPTION, LOG_WARNING, LOG_DEBUG, LOG_DEBUG_DEV, LOG_DEBUG_DEV_NICE

def wg_return(value):
    raise AsyncReturn(value)


def wg_async(func):
    if (IS_BASEAPP or IS_CELLAPP) and not isgeneratorfunction(func):
        LOG_WARNING('wg_async: not a generator:', func.__module__, func.__name__)
    _context = '{}.{}'.format(func.__module__, func.__qualname__ if hasattr(func, '__qualname__') else func.__name__)

    @wraps(func)
    def wrapper(*args, **kwargs):
        gen = func(*args, **kwargs)
        promise = _Promise(_context)
        executor = _AsyncExecutor(gen, promise)
        executor.start()
        return promise.get_future()

    setattr(wrapper, '__is_wg_async__', True)
    return wrapper


def wg_await(future, timeout=None):
    if timeout is not None:
        future.set_timeout(timeout)
    return future


def prepare(func):

    @wraps(func)
    def wrapper(*args, **kwargs):
        gen = func(*args, **kwargs)
        promise = _Promise()
        executor = _AsyncExecutor(gen, promise)
        return (promise.get_future(), executor)

    setattr(wrapper, '__is_wg_async__', True)
    return wrapper


def isWgAsync(func):
    return hasattr(func, '__is_wg_async__')


def post(func):

    @wg_async
    @wraps(func)
    def wrapper(*args, **kwargs):
        yield wg_await(delay(0))
        func(*args, **kwargs)

    return wrapper


def await_callback(func, timeout=None):
    _context = None
    if not isinstance(func, partial):
        _context = '{}.{}'.format(func.__module__, func.__qualname__ if hasattr(func, '__qualname__') else func.__name__)

    def wrapper(*args, **kwargs):
        promise = _Promise(_context)

        def callback(*args):
            if len(args) == 1:
                args = args[0]
            promise.set_value(args)

        kwargs['callback'] = callback
        func(*args, **kwargs)
        return wg_await(promise.get_future(), timeout)

    return wrapper


def await_deferred(d):
    _frame = sys._getframe(1)
    promise = _Promise('wg_async.await_deferred @ {}:{}'.format(_frame.f_code.co_filename, _frame.f_lineno))

    def callback(value):
        if isinstance(value, tuple) and len(value) == 1:
            value = value[0]
        promise.set_value(value)

    def errback(failure):
        try:
            failure.raiseException()
        except:
            promise.set_exception(*sys.exc_info())

    d.addCallbacks(callback, errback)
    return promise.get_future()


def resignTickIfRequired(timeout=0.101):
    return delay(timeout) if BigWorld.isNextTickPending() else _g_alwaysReadyFuture


if IS_CLIENT:
    from shared_utils import safeCancelCallback

    def delay(timeout):
        promise = _Promise('wg_async.delay(timeout={})'.format(timeout))

        def onDelayTimer(*_):
            promise.set_value(None)
            return

        timerID, handler = BigWorld.callback(timeout, onDelayTimer), safeCancelCallback
        promise.set_cancel_handler(partial(handler, timerID))
        return promise.get_future()


else:

    def delay(timeout):
        promise = _Promise('wg_async.delay(timeout={})'.format(timeout))

        def onDelayTimer(*_):
            promise.set_value(None)
            return

        timerID, handler = BigWorld.addTimer(onDelayTimer, timeout), BigWorld.delTimer
        promise.set_cancel_handler(partial(handler, timerID))
        return promise.get_future()


def _logReachedMaxTicksToDelay(logID, maxTicksToDelay):
    LOG_DEBUG('delayWhileTickPending reached maxTicksToDelay', logID, maxTicksToDelay)


if IS_CLIENT:

    @wg_async
    def delayWhileTickPending(maxTicksToDelay=1, timeout=0.105, minTimeout=0.1, logID=None):
        decay = max(0.0, (timeout - minTimeout) / max(maxTicksToDelay - 1, 1)) if minTimeout else 0.0
        for n in xrange(maxTicksToDelay):
            if not BigWorld.isNextTickPending():
                LOG_DEBUG_DEV('delayWhileTickPending', logID, n)
                break
            yield wg_await(delay(timeout - decay * n))
        else:
            _logReachedMaxTicksToDelay(logID, maxTicksToDelay)


else:

    def _onDelayWhileTickPendingTimer(n, args, *_):
        logID, timeout, maxTicksToDelay, decay, addTimer, delTimer, isNextTickPending, bind, promise = args
        if n < maxTicksToDelay:
            if isNextTickPending():
                timerID = addTimer(bind(_onDelayWhileTickPendingTimer, n + 1, args), timeout - decay * n)
                promise.set_cancel_handler(bind(delTimer, timerID))
                return
            LOG_DEBUG_DEV('delayWhileTickPending', logID, n)
        else:
            _logReachedMaxTicksToDelay(logID, maxTicksToDelay)
        promise.set_value(None)
        return


    def delayWhileTickPending(maxTicksToDelay=1, timeout=0.105, minTimeout=0.1, logID=None):
        promise = _Promise('wg_async.delayWhileTickPending(maxTicksToDelay={}, logID={!r})'.format(maxTicksToDelay, logID))
        _onDelayWhileTickPendingTimer(0, (logID,
         timeout,
         maxTicksToDelay,
         max(0.0, (timeout - minTimeout) / max(maxTicksToDelay - 1, 1)) if minTimeout else 0.0,
         BigWorld.addTimer,
         BigWorld.delTimer,
         BigWorld.isNextTickPending,
         partial,
         promise))
        return promise.get_future()


def delayable(maxTicksToDelay=1, timeout=0.105, minTimeout=0.1):

    def decorator(func):

        @wraps(func)
        @wg_async
        def wrapper(*args, **kwargs):
            yield delayWhileTickPending(maxTicksToDelay, timeout, minTimeout, logID=func.__name__)
            func(*args, **kwargs)

        return wrapper

    return decorator


@wg_async
def distributeLoopOverTicks(loopIterator, minPerTick=None, maxPerTick=None, logID=None, tickLength=0.1):
    numStatements = 0
    countInTick = 0
    delayedCount = 0
    for _ in loopIterator:
        countInTick += 1
        numStatements += 1
        reachedMin = minPerTick is None or countInTick >= minPerTick
        reachedMax = maxPerTick is not None and countInTick >= maxPerTick
        if reachedMax or reachedMin and BigWorld.isNextTickPending():
            yield wg_await(delay(tickLength))
            countInTick = 0
            delayedCount += 1

    if logID is not None:
        LOG_DEBUG('distributeLoopOverTicks logID/numStatements/delayedCount', logID, numStatements, delayedCount)
    return


@wg_async
def distributeLoopOverTicks2(loopOperator, maxRuntime=0.01, logID=None, tickLength=0.1):
    delays = 0
    while BigWorld.isNextTickPending():
        delays += 1
        yield wg_await(delay(tickLength))

    time0 = time.time()
    for _ in loopOperator:
        time1 = time.time()
        while time1 - time0 > maxRuntime or BigWorld.isNextTickPending():
            delays += 1
            yield wg_await(delay(tickLength))
            time0 = time.time()

    if logID is not None:
        LOG_DEBUG_DEV_NICE('distributeLoopOverTicks2. logID=', logID, '; delays=', delays)
    return


def forwardAsFuture(value):
    return value if type(value) is _Future else _AlwaysReadyFuture(_FulfilledPromiseResult(value, None))


class TimeoutError(SoftException):
    pass


class BrokenPromiseError(SoftException):

    def __init__(self, context=None):
        msg = 'broken promise: {}'.format(context) if context else 'broken promise'
        super(BrokenPromiseError, self).__init__(msg)


class _AlwaysReadyFuture(object):
    __slots__ = ('__result',)

    def __init__(self, result):
        self.__result = result

    def then(self, callback):
        callback(self.__result)


class _Future(object):
    __slots__ = ('__promise', '__callback', '__callback_set', '__result', '__result_set', '__timerID')

    def __init__(self, promise):
        self.__promise = weakref.proxy(promise)
        self.__callback = None
        self.__callback_set = False
        self.__result = None
        self.__result_set = False
        self.__timerID = None
        return

    def __del__(self):
        self.__cancel_timeout()
        if self.__result_set and self.__result is not None:
            try:
                self.__result.get()
            except:
                LOG_CURRENT_EXCEPTION()

        return

    def set_result(self, result):
        if self.__result_set:
            try:
                result.get()
            except:
                LOG_CURRENT_EXCEPTION()

            return
        else:
            self.__cancel_timeout()
            self.__result_set = True
            if self.__callback is not None:
                callback = self.__callback
                self.__callback = None
                callback(result)
            else:
                self.__result = result
            return

    def then(self, callback):
        self.__callback_set = True
        if self.__result_set:
            result = self.__result
            self.__result = None
            callback(result)
        else:
            self.__callback = callback
        return

    def cancel(self):
        if self.__result_set:
            return
        self.__promise.cancel()

    def _confirm_cancel(self):
        self.__result_set = True
        self.__callback = None
        self.__cancel_timeout()
        return

    def set_timeout(self, timeout):
        if not self.__result_set:
            if IS_CLIENT or IS_BOT:
                self.__timerID = BigWorld.callback(timeout, self.__expire)
            else:
                self.__timerID = BigWorld.addTimer(self.__expire, timeout)

    def __cancel_timeout(self):
        if self.__timerID is not None:
            if IS_CLIENT or IS_BOT:
                from shared_utils import safeCancelCallback
                safeCancelCallback(self.__timerID)
            else:
                BigWorld.delTimer(self.__timerID)
            self.__timerID = None
        return

    def __expire(self, *args):
        try:
            self.set_result(_ExpiredPromiseResult())
        finally:
            try:
                cancel = self.__promise.cancel
            except ReferenceError:
                pass
            else:
                cancel()


class _Promise(object):
    __slots__ = ('__value_set', '__future_set', '__exc_info', '__value', '__future', '__cancelled', '__cancel', '__weakref__', '__context')

    def __init__(self, context=None):
        self.__value_set = self.__future_set = False
        self.__exc_info = self.__value = None
        self.__future = None
        self.__cancelled = False
        self.__cancel = None
        self.__context = context
        return

    def __del__(self):
        if not self.__value_set:
            if self.__future_set:
                if self.__cancelled:
                    self.__future._confirm_cancel()
                else:
                    self.__future.set_result(_BrokenPromiseResult(self.__context))
        elif not self.__future_set and self.__exc_info is not None:
            try:
                raise_(self.__exc_info[0], self.__exc_info[1], self.__exc_info[2])
            except:
                LOG_CURRENT_EXCEPTION()

        return

    def set_value(self, value):
        self.__value_set = True
        self.__cancel = None
        future = self.__future
        if future is not None:
            self.__future = None
            future.set_result(_FulfilledPromiseResult(value, None))
        else:
            self.__value = value
        return

    def set_exception(self, type, value=None, traceback=None):
        self.__value_set = True
        self.__cancel = None
        future = self.__future
        exc_info = (type, value, traceback)
        if future is not None:
            self.__future = None
            future.set_result(_FulfilledPromiseResult(None, exc_info))
        else:
            self.__exc_info = exc_info
        return

    def set_cancel_handler(self, func):
        if not self.__value_set:
            self.__cancel = func
            if self.__cancelled:
                self.cancel()

    def cancel(self):
        if self.__value_set:
            return
        self.__cancelled = True
        cancel = self.__cancel
        if cancel:
            cancel()
        elif IS_DEVELOPMENT:
            LOG_WARNING('Promise is not cancellable', self)

    def get_future(self):
        self.__future_set = True
        future = _Future(self)
        if self.__value_set:
            future.set_result(_FulfilledPromiseResult(self.__value, self.__exc_info))
            self.__value = self.__exc_info = None
            return future
        else:
            self.__future = future
            return future


class _FulfilledPromiseResult(object):
    __slots__ = ('__value', '__exc_info')

    def __init__(self, value, exc_info):
        self.__value = value
        self.__exc_info = exc_info

    def get(self):
        exc_info = self.__exc_info
        if exc_info is not None:
            raise_(exc_info[0], exc_info[1], exc_info[2])
        return self.__value


class _ExpiredPromiseResult(object):
    __slots__ = ()

    def get(self):
        raise TimeoutError()


class _BrokenPromiseResult(object):
    __slots__ = ('__context',)

    def __init__(self, context=None):
        self.__context = context

    def get(self):
        raise BrokenPromiseError(self.__context)


class _AsyncExecutor(object):
    __slots__ = ('__gen', '__promise')

    def __init__(self, gen, promise):
        self.__gen = gen
        self.__promise = promise

    def start(self):
        self.__step(self.__gen.send, None)
        return

    def __step(self, next, *args):
        try:
            future = next(*args)
            handler = getattr(future, 'cancel', None)
            self.__promise.set_cancel_handler(handler)
            future.then(self.__resume)
        except AsyncReturn as r:
            self.__promise.set_value(r.value)
        except StopIteration as e:
            self.__promise.set_value(getattr(e, 'value', None))
        except BaseException:
            self.__promise.set_exception(*sys.exc_info())

        return

    def __resume(self, result):
        gen = self.__gen
        try:
            result = result.get()
            self.__step(gen.send, result)
        except BaseException:
            self.__step(gen.throw, *sys.exc_info())


class AsyncScope(object):

    def __init__(self):
        self.__objects = weakref.WeakSet()

    def __del__(self):
        self.destroy()

    def registerObject(self, obj):
        self.__objects.add(obj)
        return obj

    def destroy(self):
        if self.__objects:
            for lock in self.__objects:
                lock.destroy()

        self.__objects = None
        return


class AsyncObject(object):

    def __init__(self, scope=None):
        if scope:
            scope.registerObject(self)

    def _register_cancel(self, promise):
        cancel = type(self)._cancel
        self_ref = weakref.ref(self)
        promise_ref = weakref.ref(promise)
        promise.set_cancel_handler(lambda : cancel(self_ref(), promise_ref()))

    def _cancel(self, promise):
        pass


class AsyncEvent(AsyncObject):

    def __init__(self, state=False, scope=None):
        super(AsyncEvent, self).__init__(scope)
        self.__state = state
        self.__promises = []

    def is_set(self):
        return self.__state

    def set(self):
        self.__state = True
        promises = self.__promises
        self.__promises = []
        for promise in promises:
            promise.set_value(None)

        return

    def clear(self):
        self.__state = False

    def wait(self):
        _frame = sys._getframe(1)
        promise = _Promise('AsyncEvent.wait @ {}:{}'.format(_frame.f_code.co_filename, _frame.f_lineno))
        if self.__state:
            promise.set_value(None)
        else:
            self.__promises.append(promise)
            self._register_cancel(promise)
        return promise.get_future()

    def _cancel(self, promise):
        self.__promises.remove(promise)

    def destroy(self):
        del self.__promises
        del self.__state


class AsyncSemaphore(AsyncObject):

    def __init__(self, value=1, scope=None):
        super(AsyncSemaphore, self).__init__(scope)
        self.__value = value
        self.__promises = deque()

    def release(self):
        if self.__promises:
            promise = self.__promises.popleft()
            promise.set_value(None)
        else:
            self.__value += 1
        return

    def acquire(self):
        _frame = sys._getframe(1)
        promise = _Promise('AsyncSemaphore.acquire @ {}:{}'.format(_frame.f_code.co_filename, _frame.f_lineno))
        if self.__value != 0:
            promise.set_value(None)
            self.__value -= 1
        else:
            self.__promises.append(promise)
            self._register_cancel(promise)
        return promise.get_future()

    def _cancel(self, promise):
        self.__promises.remove(promise)

    def destroy(self):
        del self.__promises
        del self.__value


class AsyncQueue(AsyncObject):

    def __init__(self, scope=None):
        super(AsyncQueue, self).__init__(scope)
        self.__promises = deque()
        self.__values = deque()

    def dequeue(self):
        _frame = sys._getframe(1)
        promise = _Promise('AsyncQueue.dequeue @ {}:{}'.format(_frame.f_code.co_filename, _frame.f_lineno))
        if self.__values:
            value, exc_info = self.__values.popleft()
            if exc_info is None:
                promise.set_value(value)
            else:
                promise.set_exception(*exc_info)
        else:
            self.__promises.append(promise)
            self._register_cancel(promise)
        return promise.get_future()

    def enqueue(self, value):
        if self.__promises:
            promise = self.__promises.popleft()
            promise.set_value(value)
        else:
            self.__values.append((value, None))
        return

    def throw(self, type, value=None, traceback=None):
        exc_info = (type, value, traceback)
        if self.__promises:
            promise = self.__promises.popleft()
            promise.set_exception(*exc_info)
        else:
            self.__values.append((None, exc_info))
        return

    def _cancel(self, promise):
        self.__promises.remove(promise)

    def destroy(self):
        del self.__promises
        del self.__values


_g_alwaysReadyFuture = _AlwaysReadyFuture(_FulfilledPromiseResult(None, None))
