# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/notification/listeners.py
from __future__ import absolute_import
from account_helpers.AccountSettings import HolidayOps
from adisp import adisp_process
from gui import SystemMessages
from gui.ClientUpdateManager import g_clientUpdateManager
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from gui.impl import backport
from gui.impl.gen import R
from gui.shared import g_eventBus, EVENT_BUS_SCOPE
from gui.shared.gui_items.loot_box import NewYearLootBoxes
from gui.shared.notifications import NotificationPriorityLevel
from helpers import dependency, time_utils
from holiday_ops.gui.game_control.friend_service_controller import BestFriendFields, BestFriendStatus
from holiday_ops.gui.ho_constants import HOWidgetTopMenu, MARKETPLACE_UNLOCK
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_resources_reminder_model import reminderType
from holiday_ops.gui.impl.lobby.observers import HolidayOpsObserver
from holiday_ops.gui.shared.events import SackOwnerEvent
from holiday_ops.helpers.celebrity_quests_helpers import isSackOwnerPageVisited
from holiday_ops.helpers.ho_resource_collecting_helper import isCollectingAvailable, getHOResourceCollectingConfig, getAvgResourcesByCollecting, isExtraCollectingAvailable
from holiday_ops.helpers.holiday_ops_helper import getHolidayOpsSetting, setHolidayOpsSetting
from holiday_ops.notification.decorators import HOSackOwnerReminderDecorator, HOResourceReminderDecorator, HOFriendResourceReminderDecorator, HONoFriendsReminderDecorator, HOMarketplaceAvailableDecorator
from holiday_ops.skeletons.game_control import IHolidayOpsController, IFriendServiceController
from holiday_ops_common.ho_constants import EVENT_STATE
from notification.listeners import BaseReminderListener, _NotificationListener
from notification.settings import NOTIFICATION_TYPE
from skeletons.account_helpers.settings_core import ISettingsCore
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.server_events import IEventsCache
from skeletons.gui.shared import IItemsCache

class HOSackOwnerReminderListener(BaseReminderListener):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __eventsCache = dependency.descriptor(IEventsCache)
    MSG_ID = 0

    def __init__(self):
        super(HOSackOwnerReminderListener, self).__init__(NOTIFICATION_TYPE.HO_SACK_OWNER_REMINDER, self.MSG_ID)

    def start(self, model):
        result = super(HOSackOwnerReminderListener, self).start(model)
        if result:
            self.__tryNotify()
            g_eventBus.addListener(SackOwnerEvent.SACK_OWNER_PAGE_VISITED, self.__tryNotify, EVENT_BUS_SCOPE.LOBBY)
        return result

    def stop(self):
        super(HOSackOwnerReminderListener, self).stop()
        g_eventBus.removeListener(SackOwnerEvent.SACK_OWNER_PAGE_VISITED, self.__tryNotify, EVENT_BUS_SCOPE.LOBBY)

    def _createDecorator(self, data):
        return HOSackOwnerReminderDecorator(self._getNotificationId(), self._model())

    def __tryNotify(self, *_):
        state = None
        for action in self.__eventsCache.getActions().values():
            if 'EventState' in action.getModifiersDict():
                state = action.getModifiersDict()['EventState'].getState()

        if state != EVENT_STATE.IN_PROGRESS:
            return
        else:
            needToAddOrUpdate = self.__isSackOwnerAvailable() and not isSackOwnerPageVisited()
            self._notifyOrRemove(needToAddOrUpdate)
            return

    def __isSackOwnerAvailable(self):
        return self.__hoController.isSackOwnerTokenReceived()


class HOResourceReminderListener(BaseReminderListener):
    __settingsCore = dependency.descriptor(ISettingsCore)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __friendController = dependency.descriptor(IFriendServiceController)
    MSG_ID = 0

    def __init__(self):
        super(HOResourceReminderListener, self).__init__(NOTIFICATION_TYPE.HO_RESOURCE_REMINDER, self.MSG_ID)

    def start(self, model):
        result = super(HOResourceReminderListener, self).start(model)
        self.__tryNotify()
        self.__hoController.resourceCollecting.onSwitchCollectingState += self.__tryNotify
        self.__friendController.onSwitchFriendCollectingState += self.__tryNotify
        return result

    def stop(self):
        super(HOResourceReminderListener, self).stop()
        self.__hoController.resourceCollecting.onSwitchCollectingState -= self.__tryNotify
        self.__friendController.onSwitchFriendCollectingState -= self.__tryNotify

    def _createDecorator(self, data):
        return HOResourceReminderDecorator(self._getNotificationId(), self._model(), data=data)

    def _createNotificationData(self, **ctx):
        return ctx.get('ctx')

    def __tryNotify(self, isDefaultState=True):
        if not self.__hoController.isEnabled():
            return
        canCollect = isCollectingAvailable(forceFriend=False)
        lastSeenCollectingNotifyTime = getHolidayOpsSetting(HolidayOps.HO_LAST_SEEN_COLLECTING_NOTIFY_TIME)
        serverUTCTime = time_utils.getServerUTCTime()
        previousCollectingState = getHolidayOpsSetting(HolidayOps.HO_RESOURCE_COLLECTING_AVAILABLE)
        setHolidayOpsSetting(HolidayOps.HO_RESOURCE_COLLECTING_AVAILABLE, canCollect)
        if not canCollect:
            self._notifyOrRemove(False)
            return
        notifyTimeout = getHOResourceCollectingConfig().getCollectingNotifyTimeout()
        if not isDefaultState or canCollect and canCollect != previousCollectingState:
            notifyTimeout = 0
        if self.__hoController.isEnabled() and serverUTCTime >= lastSeenCollectingNotifyTime + notifyTimeout:
            self._notifyOrRemove(False)
            setHolidayOpsSetting(HolidayOps.HO_LAST_SEEN_COLLECTING_NOTIFY_TIME, serverUTCTime)
            ctx = self.createCtx()
            self._notifyOrRemove(True, isStateChanged=False, ctx=ctx)

    @staticmethod
    def createCtx():
        resourcesCount = getAvgResourcesByCollecting(forceFriend=False)
        isExtra = isExtraCollectingAvailable()
        ctx = {'linkageData': {BestFriendFields.resourceCount: resourcesCount,
                         BestFriendFields.isExtra: isExtra,
                         BestFriendFields.viewType: reminderType.PERSONAL.value}}
        return ctx


class HOFriendResourceReminderListener(BaseReminderListener):
    __settingsCore = dependency.descriptor(ISettingsCore)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __friendController = dependency.descriptor(IFriendServiceController)
    MSG_ID = 0

    def __init__(self):
        super(HOFriendResourceReminderListener, self).__init__(NOTIFICATION_TYPE.HO_FRIEND_RESOURCE_REMINDER, self.MSG_ID)

    def start(self, model):
        result = super(HOFriendResourceReminderListener, self).start(model)
        self.__tryNotify()
        self.__hoController.resourceCollecting.onSwitchCollectingState += self.__tryNotify
        self.__friendController.onSwitchFriendCollectingState += self.__friendStateChanged
        return result

    def stop(self):
        super(HOFriendResourceReminderListener, self).stop()
        self.__hoController.resourceCollecting.onSwitchCollectingState -= self.__tryNotify
        self.__friendController.onSwitchFriendCollectingState -= self.__friendStateChanged

    def _createDecorator(self, data):
        return HOFriendResourceReminderDecorator(self._getNotificationId(), self._model(), data=data)

    def _createNotificationData(self, **ctx):
        return ctx.get('ctx')

    def __friendStateChanged(self, isDefaultState):
        self._notifyOrRemove(False)
        self.__tryNotify(isDefaultState)

    @adisp_process
    def __tryNotify(self, isDefaultState=True):
        if not self.__hoController.isEnabled() or not self.__friendController.isServiceEnabled:
            return
        serverUTCTime = time_utils.getServerUTCTime()
        lastSeenFriendsNotifyTime = getHolidayOpsSetting(HolidayOps.HO_LAST_SEEN_FRIENDS_NOTIFY_TIME)
        canCollect = isCollectingAvailable(forceFriend=False)
        previousCollectingState = getHolidayOpsSetting(HolidayOps.HO_RESOURCE_FRIENDS_COLLECTING_AVAILABLE)
        setHolidayOpsSetting(HolidayOps.HO_RESOURCE_FRIENDS_COLLECTING_AVAILABLE, canCollect)
        if canCollect:
            return
        isSuccess = yield self.__friendController.updateFriendList()
        if not isSuccess:
            return
        res = self.__friendController.getBestFriendsResourceData()
        resState = res.get(BestFriendFields.state, BestFriendStatus.error)
        friendCollectingAvailable = resState == BestFriendStatus.friend
        if not friendCollectingAvailable:
            return
        notifyTimeout = getHOResourceCollectingConfig().getCollectingNotifyTimeout()
        if not isDefaultState or previousCollectingState and previousCollectingState != canCollect:
            notifyTimeout = 0
        if serverUTCTime >= lastSeenFriendsNotifyTime + notifyTimeout:
            setHolidayOpsSetting(HolidayOps.HO_LAST_SEEN_FRIENDS_NOTIFY_TIME, serverUTCTime)
            self._notifyOrRemove(False)
            ctx = self.createCtx(res)
            self._notifyOrRemove(True, isStateChanged=False, ctx=ctx)

    @staticmethod
    def createCtx(res):
        resourcesCount = getAvgResourcesByCollecting(forceFriend=True)
        ctx = {'linkageData': {BestFriendFields.resourceCount: resourcesCount,
                         BestFriendFields.friendName: res[BestFriendFields.friendName],
                         BestFriendFields.friendID: res[BestFriendFields.friendID],
                         BestFriendFields.viewType: reminderType.FRIENDS.value}}
        return ctx


class HONoFriendResourceReminderListener(BaseReminderListener):
    __settingsCore = dependency.descriptor(ISettingsCore)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __friendController = dependency.descriptor(IFriendServiceController)
    MSG_ID = 0

    def __init__(self):
        super(HONoFriendResourceReminderListener, self).__init__(NOTIFICATION_TYPE.HO_NO_FRIENDS_REMINDER, self.MSG_ID)
        self.__lsmObserver = HolidayOpsObserver()

    def start(self, model):
        result = super(HONoFriendResourceReminderListener, self).start(model)
        self.__tryNotify()
        self.__hoController.resourceCollecting.onSwitchCollectingState += self.__tryNotify
        self.__friendController.onSwitchFriendCollectingState += self.__tryNotify
        lsm = getLobbyStateMachine()
        lsm.connect(self.__lsmObserver)
        self.__lsmObserver.onNavigationChanged += self.__onSwitchView
        return result

    def stop(self):
        super(HONoFriendResourceReminderListener, self).stop()
        self.__hoController.resourceCollecting.onSwitchCollectingState -= self.__tryNotify
        self.__friendController.onSwitchFriendCollectingState -= self.__tryNotify
        self.__lsmObserver.onNavigationChanged -= self.__onSwitchView
        lsm = getLobbyStateMachine()
        lsm.disconnect(self.__lsmObserver)
        self.__lsmObserver = None
        return

    def _createDecorator(self, data):
        return HONoFriendsReminderDecorator(self._getNotificationId(), self._model(), data=data)

    def _createNotificationData(self, **ctx):
        return ctx.get('ctx')

    def __onSwitchView(self, menuName):
        if menuName == HOWidgetTopMenu.FRIENDS:
            self._notifyOrRemove(False)

    @adisp_process
    def __tryNotify(self, _=None):
        if not self.__hoController.isEnabled() or not self.__friendController.isServiceEnabled:
            return
        if isCollectingAvailable(forceFriend=False):
            return
        serverUTCTime = time_utils.getServerUTCTime()
        lastSeenNoFriendsNotifyTime = getHolidayOpsSetting(HolidayOps.HO_LAST_SEEN_NO_FRIENDS_NOTIFY_TIME)
        notifyNoFriendsTimeout = getHOResourceCollectingConfig().getNoFriendsNotifyTimeout()
        if serverUTCTime >= lastSeenNoFriendsNotifyTime + notifyNoFriendsTimeout:
            isSuccess = yield self.__friendController.updateFriendList()
            if not isSuccess:
                if not isSuccess:
                    return
            res = self.__friendController.getBestFriendsResourceData()
            resState = res.get(BestFriendFields.state, BestFriendStatus.error)
            needForFriends = resState == BestFriendStatus.noFriends
            if not needForFriends:
                return
            setHolidayOpsSetting(HolidayOps.HO_LAST_SEEN_NO_FRIENDS_NOTIFY_TIME, serverUTCTime)
            ctx = self.createCtx()
            self._removeNotification()
            self._notifyOrRemove(True, isStateChanged=False, ctx=ctx)

    def createCtx(self):
        resourcesCount = getAvgResourcesByCollecting(forceFriend=True) * (self.__friendController.maxBestFriendsCount - len(self.__friendController.bestFriendList))
        ctx = {'linkageData': {BestFriendFields.resourceCount: resourcesCount,
                         BestFriendFields.viewType: reminderType.FINDFRIENDS.value}}
        return ctx


class HOMarketplaceAvailableListener(BaseReminderListener):
    __hoController = dependency.descriptor(IHolidayOpsController)
    MSG_ID = 0

    def __init__(self):
        super(HOMarketplaceAvailableListener, self).__init__(NOTIFICATION_TYPE.HO_MARKETPLACE_AVAILABLE, self.MSG_ID)

    def start(self, model):
        result = super(HOMarketplaceAvailableListener, self).start(model)
        if result:
            g_clientUpdateManager.addCallbacks({'tokens': self.__onTokensUpdated})
        return result

    def stop(self):
        super(HOMarketplaceAvailableListener, self).stop()
        g_clientUpdateManager.removeObjectCallbacks(self)

    def _createDecorator(self, data):
        return HOMarketplaceAvailableDecorator(self._getNotificationId(), self._model())

    def __tryNotify(self, *_):
        needToAddOrUpdate = self.__isMarketplaceAvailable()
        self._notifyOrRemove(needToAddOrUpdate)

    def __onTokensUpdated(self, diff):
        if MARKETPLACE_UNLOCK in diff:
            self.__tryNotify()

    def __isMarketplaceAvailable(self):
        return self.__hoController.isTokenReceived(MARKETPLACE_UNLOCK)


class LootBoxConfigListener(_NotificationListener):
    __itemsCache = dependency.descriptor(IItemsCache)
    __lobbyContext = dependency.descriptor(ILobbyContext)

    def __init__(self):
        super(LootBoxConfigListener, self).__init__()
        self.__isLootboxesDisabled = False

    def start(self, model):
        result = super(LootBoxConfigListener, self).start(model)
        self.__processSettings()
        self.__lobbyContext.getServerSettings().onServerSettingsChange += self.__onServerSettingsChange
        return result

    def stop(self):
        self.__lobbyContext.getServerSettings().onServerSettingsChange += self.__onServerSettingsChange
        super(LootBoxConfigListener, self).stop()

    def __onServerSettingsChange(self, _):
        self.__processSettings(True)

    def __processSettings(self, isNeedNotification=False):
        isLootboxesDisabled = not self.__lobbyContext.getServerSettings().isLootBoxesEnabled()
        hasAny = False
        for lootBox in self.__itemsCache.items.tokens.getLootBoxes().values():
            if lootBox.getType() in NewYearLootBoxes.ALL():
                hasAny = True
                if not self.__lobbyContext.getServerSettings().isLootBoxEnabled(lootBox.getID()):
                    isLootboxesDisabled = True
                    break

        isLootboxesDisabled = isLootboxesDisabled or not hasAny
        if isLootboxesDisabled != self.__isLootboxesDisabled and isNeedNotification:
            if isLootboxesDisabled:
                rKey = R.strings.holiday_ops.notification.lootBox.suspend
                SystemMessages.pushMessage(priority=NotificationPriorityLevel.MEDIUM, text=backport.text(rKey.body()), type=SystemMessages.SM_TYPE.ErrorHeader, messageData={'header': backport.text(rKey.header())})
        self.__isLootboxesDisabled = isLootboxesDisabled
