# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/game_control/friend_service_controller.py
from __future__ import absolute_import
import logging
import typing
from collections import OrderedDict
from copy import copy
from future.utils import itervalues
import Event
import wg_async
from adisp import adisp_process, adisp_async
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundsManager
from gui.prb_control.entities.listener import IGlobalListener
from gui.shared.notifications import NotificationPriorityLevel
from gui.impl import backport
from gui.impl.gen import R
from gui.wgcg.friends_service.contexts import FriendStateCtx, FriendListCtx, PutBestFriendCtx, DeleteBestFriendCtx, GatherFriendsResourcesCtx
from helpers import dependency, time_utils
from holiday_ops.gui.ho_constants import HolidayOpsSysMessages
from holiday_ops.helpers.ho_resource_collecting_helper import getHOResourceCollectingConfig
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from holiday_ops.skeletons.game_control import IFriendServiceController
from messenger.storage import MessengerStorageDescriptor, UsersStorage
from holiday_ops_common.settings import CONFIG_NAME, GeneralConsts
from shared_utils import CONST_CONTAINER
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.web import IWebController
from gui import SystemMessages
if typing.TYPE_CHECKING:
    from typing import Optional
_logger = logging.getLogger(__name__)

class FriendListDataKeys(object):
    BEST_FRIENDS_MAX_COUNT = u'best_friends_max_count'


class BestFriendsDataKeys(object):
    SPA_ID = u'spa_id'
    RESOURCES_COOLDOWN = u'resources_gather_cooldown'
    IS_REMOVED = u'removed'


class FriendsDataKeys(object):
    SPA_ID = u'spa_id'
    NAME = u'name'
    ATM_POINTS = u'atmosphere_points'
    ATM_LEVEL = u'atmosphere_level'
    HANGAR_NAME = u'hangar_id'
    HANGAR_VISITS = u'hangar_visits'
    HANGAR_VISITS_BY_FRIEND = u'hangar_visits_by_friend'
    RESOURCES_GATHERED_BY_FRIEND = u'resources_gathered_by_friend'


class FriendHangarDataKeys(object):
    HANGAR_NAME = u'hangar_id'
    TOY_SLOTS = u'toy_slots'
    CUSTOMIZATION_OBJECTS = u'customization_objects'
    ATM_POINTS = u'atmosphere_points'
    ATM_LEVEL = u'atmosphere_level'
    RESOURCES = u'resources'
    RESOURCES_COOLDOWN = u'resources_cooldown'
    TOKENS = u'tokens'


_STATE_TRANSITION_SYS_MESSAGES = {(True, False): HolidayOpsSysMessages(R.strings.holiday_ops.notification.friendService.disabled(), NotificationPriorityLevel.MEDIUM, SystemMessages.SM_TYPE.ErrorSimple)}

class BestFriendFields(CONST_CONTAINER):
    state = 'state'
    resourceCount = 'resourceCount'
    isExtra = 'isExtra'
    friendName = 'friendName'
    friendID = 'friendID'
    viewType = 'viewType'


class BestFriendStatus(CONST_CONTAINER):
    friend = 'friend'
    noFriends = 'noFriends'
    allCollected = 'allCollected'
    error = 'error'


class FriendServiceController(IFriendServiceController, IGlobalListener):
    __webController = dependency.descriptor(IWebController)
    __lobbyContext = dependency.descriptor(ILobbyContext)
    usersStorage = MessengerStorageDescriptor(UsersStorage)

    def __init__(self):
        super(FriendServiceController, self).__init__()
        self.__em = Event.EventManager()
        self.__friendHangarState = None
        self.__friendHangarSpaId = None
        self.__lastFriendHangarSpaId = None
        self.__maxBestFriends = 0
        self.__friendList = {}
        self.__bestFriendList = OrderedDict()
        self.__isServiceEnabled = None
        self.onFriendHangarEnter = Event.Event(self.__em)
        self.onFriendHangarExit = Event.Event(self.__em)
        self.onFriendServiceStateChanged = Event.Event(self.__em)
        self.onBestFriendsUpdated = Event.Event(self.__em)
        self.onSwitchFriendCollectingState = Event.Event(self.__em)
        self.__hasBeenUpdated = False
        self.__pendings = {}
        return

    def fini(self):
        self.__em.clear()

    def onLobbyInited(self, event):
        self.__lobbyContext.getServerSettings().onServerSettingsChange += self.__onServerSettingsChange
        self.startGlobalListening()
        self.__updateState()

    def onAvatarBecomePlayer(self):
        self.__clear()

    def onDisconnected(self):
        self.__clear()

    @property
    def isInFriendHangar(self):
        return self.__friendHangarSpaId is not None

    @property
    def friendHangarSpaId(self):
        return self.__friendHangarSpaId

    @property
    def isServiceEnabled(self):
        return self.__isServiceEnabled

    @property
    def maxBestFriendsCount(self):
        return self.__maxBestFriends

    @property
    def friendList(self):
        return self.__friendList

    @property
    def bestFriendList(self):
        return self.__bestFriendList

    @adisp_async
    @adisp_process
    def enterFriendHangar(self, spaId, callback=None):
        if spaId is None and self.__lastFriendHangarSpaId:
            spaId = self.__lastFriendHangarSpaId
        self.__friendHangarSpaId = None
        self.__lastFriendHangarSpaId = None
        isSuccess = yield self.__updateFriendHangarState(spaId)
        if isSuccess and self.__friendHangarState:
            self.onFriendHangarEnter(self.__friendHangarState)
            HolidayOpsSoundsManager.setFriendHangarState(True)
        else:
            _logger.error("Entering friend's hangar fail. No hangar state info from service")
        callback(self.__friendHangarState)
        return

    def leaveFriendHangar(self):
        self.__doLeaveFriendHangar()
        self.onFriendHangarExit()

    def preLeaveFriendHangar(self):
        self.__doLeaveFriendHangar()

    def __doLeaveFriendHangar(self):
        if not self.__friendHangarSpaId:
            return
        else:
            self.__friendHangarState = None
            self.__updateSpaID(None)
            HolidayOpsSoundsManager.setFriendHangarState(False)
            return

    def getFriendState(self):
        return None if not self.__friendHangarSpaId else copy(self.__friendHangarState)

    def getFriendCollectingCooldownTime(self):
        if not self.__friendHangarSpaId:
            return 0
        cooldown = self.__friendHangarState.get(FriendHangarDataKeys.RESOURCES_COOLDOWN) or 0
        cd = cooldown - time_utils.getServerUTCTime()
        return 0 if cd <= 0 else cd + time_utils.ONE_MINUTE

    def getFriendTokens(self):
        return {} if not self.__friendHangarSpaId else self.__friendHangarState.get(FriendHangarDataKeys.TOKENS, {})

    @property
    def hasBeenUpdatedOnce(self):
        return self.__hasBeenUpdated

    @adisp_async
    @adisp_process
    def updateFriendList(self, callback=None):
        response = yield self.__webController.sendRequest(FriendListCtx(), callback=None)
        if response.isSuccess():
            data = response.getData() or {}
            _logger.debug('updateFriendList data %s', response)
            if not data:
                _logger.warning('Empty data in response %s', response.getCode())
            self.__clearFriendList()
            self.__maxBestFriends = data.get(FriendListDataKeys.BEST_FRIENDS_MAX_COUNT, 0)
            self.__updateFriends(data)
            self.__updateBestFriends(data)
        else:
            self.__showFriendsUnavailableSystemMessage()
            _logger.error('Failed to update friend list from the service. Response: %s.', response)
        if not self.__hasBeenUpdated:
            self.__hasBeenUpdated = True
        callback(response.isSuccess())
        return

    @adisp_async
    @adisp_process
    def addBestFriend(self, spaId, callback=None):
        addBestFriendPendings = self.__pendings.setdefault('addBestFriend', set())
        if spaId in addBestFriendPendings:
            return
        addBestFriendPendings.add(spaId)
        response = yield wg_async.wg_await(self.__webController.sendRequest(ctx=PutBestFriendCtx(spaId)))
        addBestFriendPendings.discard(spaId)
        if response.isSuccess():
            self.__updateBestFriends(response.getData())
        else:
            self.__showErrorSystemMessage()
            _logger.error("Can't add best friend = %s, %s", spaId, response)
        callback(response.isSuccess())

    @adisp_async
    @adisp_process
    def deleteBestFriend(self, spaId, callback=None):
        deleteBestFriendPendings = self.__pendings.setdefault('deleteBestFriend', set())
        if spaId in deleteBestFriendPendings:
            return
        deleteBestFriendPendings.add(spaId)
        response = yield wg_async.wg_await(self.__webController.sendRequest(ctx=DeleteBestFriendCtx(spaId)))
        deleteBestFriendPendings.discard(spaId)
        if response.isSuccess():
            self.__updateBestFriends(response.getData())
        else:
            self.__showErrorSystemMessage()
            _logger.error("Can't remove best friend = %s, %s", spaId, response)
        callback(response.isSuccess())

    @adisp_async
    @adisp_process
    def collectFriendResources(self, callback=None):
        if not self.isInFriendHangar:
            _logger.error("Must be in friend's hangar to collect it's resources")
            return
        response = yield self.__webController.sendRequest(ctx=GatherFriendsResourcesCtx(self.__friendHangarSpaId))
        if response.isSuccess():
            self.__friendHangarState = response.getData()
            friendName = self.getFriendName(self.__friendHangarSpaId)
            header = backport.text(R.strings.holiday_ops.notification.friendService.collectFriendResources.header(), friendName=friendName)
            body = []
            collectedResources = getHOResourceCollectingConfig().getFriendResources()
            for resource in ('ny_crystal', 'ny_emerald', 'ny_amber', 'ny_iron'):
                if resource in collectedResources:
                    body.append(backport.text(R.strings.system_messages.holidayOps.resources.dyn(resource)(), count=collectedResources[resource]))

            SystemMessages.pushMessage('\n'.join(body), type=SystemMessages.SM_TYPE.InformationHeader, priority=NotificationPriorityLevel.MEDIUM, messageData={'header': header})
            self.onSwitchFriendCollectingState(False)
        else:
            SystemMessages.pushMessage(backport.text(R.strings.holiday_ops.notification.friendService.collectFriendResources.requestError()), type=SystemMessages.SM_TYPE.ErrorSimple, priority=NotificationPriorityLevel.MEDIUM)
            _logger.error("Can't collect resources for friend %s, %s", self.__friendHangarSpaId, response)
        callback(response.isSuccess())

    def getFriendName(self, spaId):
        contact = self.usersStorage.getUser(spaId)
        if not contact:
            _logger.error('No contact info in user storage')
            return ''
        return contact.getFullName()

    def isFriendOnline(self, spaId):
        contact = self.usersStorage.getUser(spaId)
        return contact.isOnline() if contact is not None else False

    def getBestFriendsResourceData(self):
        friendNames = []
        spaIdList = []
        result = {}
        if self.__bestFriendList:
            for friendData in itervalues(self.__bestFriendList):
                isRemoved = friendData[BestFriendsDataKeys.IS_REMOVED]
                cooldown = max(friendData[BestFriendsDataKeys.RESOURCES_COOLDOWN] - time_utils.getServerUTCTime(), 0)
                if not isRemoved and cooldown <= 0:
                    spaId = int(friendData[BestFriendsDataKeys.SPA_ID])
                    spaIdList.append(spaId)
                    friendNames.append(self.__friendList[spaId][FriendsDataKeys.NAME])

            if friendNames:
                result[BestFriendFields.friendName] = friendNames[0]
                result[BestFriendFields.friendID] = spaIdList[0]
                result[BestFriendFields.state] = BestFriendStatus.friend
            elif len(self.__bestFriendList) < self.maxBestFriendsCount:
                result[BestFriendFields.state] = BestFriendStatus.noFriends
            else:
                result[BestFriendFields.state] = BestFriendStatus.allCollected
        else:
            result[BestFriendFields.state] = BestFriendStatus.noFriends
        return result

    def __clearFriendList(self):
        self.__friendList.clear()
        self.__bestFriendList.clear()
        self.__maxBestFriends = 0

    def __clear(self):
        self.stopGlobalListening()
        self.__lobbyContext.getServerSettings().onServerSettingsChange -= self.__onServerSettingsChange
        self.__friendHangarSpaId = None
        self.__friendHangarState = None
        self.__lastFriendHangarSpaId = None
        self.__maxBestFriends = 0
        self.__pendings.clear()
        self.__clearFriendList()
        return

    def __updateFriends(self, data):
        for v in data.get('friends', []):
            self.__friendList[int(v[FriendsDataKeys.SPA_ID])] = v

    def __updateBestFriends(self, data):
        self.__bestFriendList.clear()
        for v in data.get('best_friends', []):
            self.__bestFriendList[int(v[BestFriendsDataKeys.SPA_ID])] = v

        self.onBestFriendsUpdated()

    def __onServerSettingsChange(self, diff):
        if diff.get(CONFIG_NAME, {}).get(GeneralConsts.CONFIG_NAME) is None:
            return
        else:
            self.__updateState()
            return

    def __updateState(self):
        generalConfig = getHOGeneralConfig()
        state = generalConfig.getFriendServiceEnabled()
        if state != self.__isServiceEnabled:
            self.__showSwitchOffSystemMessage(state)
            self.__isServiceEnabled = state
            self.onFriendServiceStateChanged()

    def __showSwitchOffSystemMessage(self, newState):
        msg = _STATE_TRANSITION_SYS_MESSAGES.get((self.__isServiceEnabled, newState))
        if msg is not None:
            SystemMessages.pushMessage(backport.text(msg.keyText), type=msg.type, priority=msg.priority)
        return

    @staticmethod
    def __showErrorSystemMessage():
        SystemMessages.pushMessage(backport.text(R.strings.holiday_ops.notification.friendService.requestError()), type=SystemMessages.SM_TYPE.ErrorSimple, priority=NotificationPriorityLevel.HIGH)

    @staticmethod
    def __showFriendsUnavailableSystemMessage():
        SystemMessages.pushMessage(backport.text(R.strings.holiday_ops.notification.friendService.disabled()), type=SystemMessages.SM_TYPE.ErrorSimple, priority=NotificationPriorityLevel.HIGH)

    def __updateSpaID(self, spaId):
        self.__lastFriendHangarSpaId = self.__friendHangarSpaId
        self.__friendHangarSpaId = int(spaId) if spaId is not None else spaId
        return

    @adisp_async
    @adisp_process
    def __updateFriendHangarState(self, spaId, callback=None):
        response = yield self.__webController.sendRequest(ctx=FriendStateCtx(spaId))
        if response.isSuccess():
            self.__friendHangarState = response.getData()
            self.__updateSpaID(int(spaId))
        else:
            self.__showErrorSystemMessage()
            _logger.error("Can't get info about player's hangar spaId = %s", spaId)
        callback(response.isSuccess())
