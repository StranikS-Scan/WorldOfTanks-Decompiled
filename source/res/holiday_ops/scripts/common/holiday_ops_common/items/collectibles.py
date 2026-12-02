# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/items/collectibles.py
from __future__ import absolute_import
from future.utils import viewitems, viewvalues
from constants import IS_CLIENT, IS_WEB
from debug_utils import LOG_CURRENT_EXCEPTION
from holiday_ops_common.ho_constants import YEARS, YEARS_INFO
from holiday_ops_common.items.collectibles_readers import _readCollections
from realm_utils import ResMgr
from wotdecorators import singleton
_CONFIG_FILE = 'holiday_ops/scripts/item_defs/collectibles/collectibles.xml'

@singleton
class g_cache(object):

    def __init__(self):
        self.__cfg = {}

    def __getattr__(self, collectionName):
        try:
            return self.__cfg[collectionName]
        except KeyError:
            raise AttributeError(collectionName)

    def __getitem__(self, collectionName):
        try:
            return self.__cfg[collectionName]
        except KeyError:
            raise KeyError(collectionName)

    def init(self, nofail=True):
        try:
            try:
                section = ResMgr.openSection(_CONFIG_FILE)
                self.__cfg = cfg = {k:CollectionDescriptor(**v) for k, v in viewitems(_readCollections(section['collections']))}
            except Exception:
                self.ffini()
                if nofail:
                    raise
                LOG_CURRENT_EXCEPTION()

        finally:
            ResMgr.purge(_CONFIG_FILE)

    def ffini(self):
        self.__cfg.clear()

    def __iter__(self):
        return (citem for coll in viewvalues(self.__cfg) for citem in viewvalues(coll))

    def __bool__(self):
        return bool(self.__cfg)

    __nonzero__ = __bool__


class CollectionDescriptor(object):
    __slots__ = ('__cfg',)

    def __init__(self, **kwargs):
        cfg = self.__cfg = dict(kwargs)
        cfg['toys'] = {tid:ToyDescriptor(**d) for tid, d in viewitems(kwargs.get('toys', {}))}

    def __int__(self):
        pass

    def __getattr__(self, name):
        try:
            return self.__cfg[name]
        except KeyError:
            raise AttributeError

    def __iter__(self):
        return iter(viewvalues(self.toys))


@singleton
class EmptyCollection(CollectionDescriptor):
    __slots__ = ()

    def __init__(self):
        CollectionDescriptor.__init__(self, **{'toys': {}})


class ToyDescriptor(object):
    __slots__ = ('__cfg',)

    def __init__(self, **kwargs):
        self.__cfg = {k:v for k, v in viewitems(kwargs) if k in ('id', 'type', 'collection', 'dropSource') or IS_CLIENT or IS_WEB}

    def __getattr__(self, name):
        if name in self.__cfg:
            return self.__cfg[name]
        raise AttributeError("'{}' object has no attribute '{}'".format(self.__class__, name))

    def __int__(self):
        pass

    def hasPrefab(self):
        return 'prefab' in self.__cfg


def init(verbose=False, nofail=True):
    if not g_cache:
        g_cache.init(nofail)
