# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/game_control/ho_controller.py
from __future__ import absolute_import
from future.utils import viewitems, viewvalues
import logging
import typing
from collections import namedtuple
from datetime import datetime
import Math
from adisp import adisp_async, adisp_process
from Event import Event, EventManager
from skeletons.festivity_factory import IFestivityFactory
from skeletons.gui.app_loader import GuiGlobalSpaceID, IAppLoader
from skeletons.gui.game_control import IHeroTankController, IPlatoonController
from skeletons.gui.server_events import IEventsCache
from skeletons.gui.shared import IItemsCache
from skeletons.gui.shared.utils import IHangarSpace
from skeletons.gui.system_messages import ISystemMessages
import SoundGroups
from account_helpers.AccountSettings import AccountSettings, HolidayOps
from CurrentVehicle import g_currentVehicle
from gui import SystemMessages
from gui.game_loading.resources.consts import Milestones
from gui.impl import backport
from gui.impl.gen import R
from gui.prb_control.entities.listener import IGlobalListener
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from gui.shared.notifications import NotificationPriorityLevel
from helpers import dependency, time_utils
from helpers.CallbackDelayer import CallbackDelayer
from holiday_ops.gui.ho_constants import DAY_END_TIME, DAY_START_TIME, DAYS_BETWEEN_FRIEND_TAB_REMINDER, EnvironmentState, GuestsQuestsTokens, HolidayOpsSysMessages, HOWidgetTopMenu, SyncDataKeys
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundStates, HolidayOpsSoundVars
from holiday_ops.gui.impl.lobby.observers import HolidayOpsObserver
from holiday_ops.gui.impl.lobby.surprise_banner import registerSurpriseBanner
from holiday_ops.helpers.ho_currencies_helper import HOCurrenciesHelper
from holiday_ops.helpers.ho_customization_objects_helper import CustomizationObjectsHelper
from holiday_ops.helpers.ho_level_helper import HolidayOpsAtmospherePresenter, LevelInfo, getLevelIndexes
from holiday_ops.helpers.ho_marketplace_helper import isCollectionReceived
from holiday_ops.helpers.ho_navigation_helper import HolidayOpsNavigationHelper
from holiday_ops.helpers.ho_notifications_helpers import LootBoxNotificationHelper
from holiday_ops.helpers.ho_resource_collecting_helper import ResourceCollectingHelper
from holiday_ops.helpers.ho_sacks_helper import HOSacksHelper
from holiday_ops.helpers.ho_surprise_banner_helper import HOSurpriseBannerHelper
from holiday_ops.helpers.holiday_ops_helper import getHolidayOpsSetting, setHolidayOpsSetting
from holiday_ops.helpers.server_settings import HolidayOpsServerSettings
from holiday_ops.processor import HangToyProcessor
from holiday_ops.requester import FriendRequester
from holiday_ops.skeletons.game_control import IFriendServiceController, IHolidayOpsController
from holiday_ops_common.ho_constants import EVENT_STATE, PET_TOKEN, TOY_TYPES_BY_OBJECT, YEARS, YEARS_INFO, CurrentHOConstants, CustomizationObjects
from holiday_ops_common.items import holiday_ops
from holiday_ops_common.items.holiday_ops import getToyMask
from holiday_ops_common.settings import CONFIG_NAME
from PlayerEvents import g_playerEvents
if typing.TYPE_CHECKING:
    from typing import Optional
    from holiday_ops_common.items.components import SlotDescriptor
    from holiday_ops.requester import HORequester
_HangarFlag = namedtuple('_HangarFlag', 'icon, iconDisabled, flagBackground')
_STATE_TRANSITION_SYS_MESSAGES = {(EVENT_STATE.IN_PROGRESS, EVENT_STATE.SUSPENDED): HolidayOpsSysMessages(R.strings.holiday_ops.notification.suspend(), NotificationPriorityLevel.HIGH, SystemMessages.SM_TYPE.Warning),
 (EVENT_STATE.SUSPENDED, EVENT_STATE.IN_PROGRESS): HolidayOpsSysMessages(R.strings.holiday_ops.notification.resume(), NotificationPriorityLevel.HIGH, SystemMessages.SM_TYPE.Warning),
 (EVENT_STATE.FINISHED,): HolidayOpsSysMessages(R.strings.holiday_ops.notification.finish(), NotificationPriorityLevel.MEDIUM, SystemMessages.SM_TYPE.Information),
 (EVENT_STATE.IN_PROGRESS, EVENT_STATE.FINISHED): HolidayOpsSysMessages(R.strings.holiday_ops.notification.finish(), NotificationPriorityLevel.MEDIUM, SystemMessages.SM_TYPE.Information)}
_STATE_SYS_MESSAGES = {EVENT_STATE.SUSPENDED: _STATE_TRANSITION_SYS_MESSAGES[EVENT_STATE.IN_PROGRESS, EVENT_STATE.SUSPENDED],
 EVENT_STATE.FINISHED: _STATE_TRANSITION_SYS_MESSAGES[EVENT_STATE.IN_PROGRESS, EVENT_STATE.FINISHED]}
_logger = logging.getLogger(__name__)

def _getState(state):
    return EVENT_STATE.FINISHED if state not in EVENT_STATE.ALL else state


class HolidayOpsController(IHolidayOpsController, IGlobalListener):
    _itemsCache = dependency.descriptor(IItemsCache)
    _eventsCache = dependency.descriptor(IEventsCache)
    _systemMessages = dependency.descriptor(ISystemMessages)
    _friendService = dependency.descriptor(IFriendServiceController)
    __heroTankController = dependency.descriptor(IHeroTankController)
    __platoonController = dependency.descriptor(IPlatoonController)
    __hangarSpace = dependency.descriptor(IHangarSpace)

    def __init__(self):
        super(HolidayOpsController, self).__init__()
        self.__commandProcessor = None
        self.__state = None
        self.__notLoggedIn = True
        self.__serverSettings = None
        self.__levelsInfo = None
        self.__em = EventManager()
        self.onDataUpdated = Event(self.__em)
        self.onStateInitialized = Event(self.__em)
        self.onStateChanged = Event(self.__em)
        self.onWidgetLevelUpAnimationEnd = Event(self.__em)
        self.onUpdateSlots = Event(self.__em)
        self.onBoughtToy = Event(self.__em)
        self.onCustomizationObjectLevelUp = Event(self.__em)
        self.onSacksMarkerShow = Event(self.__em)
        self.onEnvironmentStateUpdated = Event(self.__em)
        self.onServerSettingsChanged = Event(self.__em)
        self.onLevelsUpdated = Event(self.__em)
        self.__notificationHelper = LootBoxNotificationHelper()
        self.__navigationHelper = HolidayOpsNavigationHelper()
        self.__currenciesHelper = HOCurrenciesHelper()
        self.__resourceCollectingHelper = ResourceCollectingHelper()
        self.__customizationObjectsHelper = CustomizationObjectsHelper()
        self.__callbackDelayer = CallbackDelayer()
        self.__friendRequester = FriendRequester()
        self.__sacksHelper = HOSacksHelper()
        self.__surpriseBannerHelper = HOSurpriseBannerHelper()
        self.__storedUserVehicle = None
        self.__isSacksMarkerShown = True
        self.__resourceTypeFrom = u''
        self.__resourceTypeTo = u''
        self.__isResourcesFinishVisited = False
        self.__friendsResourcesFinishVisited = {}
        self.__hangToyEffectEnabled = False
        self.__isRestoringSlots = False
        self.__piggyTokensCount = 0
        self.__isPiggyOpenAnimationTriggered = False
        self.__marketPlaceCollection = []
        self.__hoLsmObserver = HolidayOpsObserver()
        self.__lastViewedTab = {}
        self.__environmentState = None
        return

    def init(self):
        self.__commandProcessor = dependency.instance(IFestivityFactory).getProcessor()

    def fini(self):
        if self.__serverSettings is not None:
            self.__serverSettings.onServerSettingsChanged -= self.__onServerSettingsChanged
            self.__serverSettings.fini()
        self.__serverSettings = None
        self.__commandProcessor = None
        self.__notificationHelper = None
        self.__navigationHelper = None
        self.__currenciesHelper = None
        self.__resourceCollectingHelper = None
        self.__customizationObjectsHelper = None
        self.__callbackDelayer = None
        self.__friendRequester = None
        self.__sacksHelper = None
        self.__surpriseBannerHelper = None
        self.__hoLsmObserver = None
        self.__em.clear()
        return

    @property
    def serverSettings(self):
        return self.__serverSettings

    def onAccountBecomePlayer(self):
        if self.__serverSettings is None:
            self.__serverSettings = HolidayOpsServerSettings()
            self.__serverSettings.onServerSettingsChanged += self.__onServerSettingsChanged
        return

    def onLobbyStarted(self, ctx):
        self.__hangarSpace.setEnvironment(self.getEnvironmentState())
        g_playerEvents.onLoadingMilestoneReached += self._onLoadingMilestoneReached

    def onLobbyInited(self, event):
        self.__notificationHelper.onLobbyInited()
        self.__navigationHelper.onLobbyInited()
        self.__currenciesHelper.onLobbyInited()
        self.__resourceCollectingHelper.onLobbyInited()
        self.__customizationObjectsHelper.onLobbyInited()
        self.__sacksHelper.onLobbyInited()
        self.__surpriseBannerHelper.onLobbyInited()
        g_playerEvents.onClientUpdated += self.__onClientUpdated
        self._eventsCache.onSyncCompleted += self.__onEventsDataChanged
        self._friendService.onFriendHangarEnter += self.__onFriendHangarEnter
        self._friendService.onFriendHangarExit += self.__onFriendHangarExit
        lsm = getLobbyStateMachine()
        lsm.connect(self.__hoLsmObserver)
        self.__hoLsmObserver.onNavigationChanged += self.__onSwitchView
        self.__hangarSpace.onSpaceRefresh += self.__onSpaceRefresh
        self.__eventsDataUpdate()
        self.startGlobalListening()
        if self.isSuspended() and self.__notLoggedIn:
            self.showStateMessage()
        self.__notLoggedIn = False
        self.__marketPlaceCollection = [ (i, YEARS.getYearStrFromYearNum(year)) for i, year in enumerate(YEARS_INFO.archiveYearsDecreasingIter()) ]
        self.onStateInitialized()
        registerSurpriseBanner()

    def onAvatarBecomePlayer(self):
        if self.__serverSettings is None:
            self.__serverSettings = HolidayOpsServerSettings()
            self.__serverSettings.onServerSettingsChanged += self.__onServerSettingsChanged
        self.__notificationHelper.onAvatarBecomePlayer()
        self.__clear()
        return

    def onDisconnected(self):
        self.__notificationHelper.onDisconnected()
        self.__clear()
        if self.__serverSettings is not None:
            self.__serverSettings.onServerSettingsChanged -= self.__onServerSettingsChanged
            self.__serverSettings.fini()
        self.__serverSettings = None
        self.__notLoggedIn = True
        self.__isSacksMarkerShown = True
        self.__state = None
        self.__resourceTypeFrom = u''
        self.__piggyTokensCount = 0
        self.__isPiggyOpenAnimationTriggered = False
        self.__resourceTypeTo = u''
        self.__isResourcesFinishVisited = False
        self.__friendsResourcesFinishVisited = {}
        self.__lastViewedTab = {}
        return

    def isEnabled(self):
        return self.__state == EVENT_STATE.IN_PROGRESS

    def isFinished(self):
        return self.__state == EVENT_STATE.FINISHED

    def isSuspended(self):
        return self.__state == EVENT_STATE.SUSPENDED

    def isMaxAtmosphereLevel(self):
        return self.requester.getMaxLevel() == holiday_ops.MAX_ATMOSPHERE_LVL

    def isSacksMarkerShown(self):
        return self.__isSacksMarkerShown

    def setIsSacksMarker(self, state):
        self.__isSacksMarkerShown = state
        self.onSacksMarkerShow(state)

    def getHangarEdgeColor(self):
        return Math.Vector4(0.212, 0.843, 1, 1)

    @staticmethod
    def getToyDescr(toyID):
        return holiday_ops.g_cache.toys.get(toyID)

    @staticmethod
    def getAllToysDescrsByType(toyType):
        return [ toy for toy in viewvalues(holiday_ops.g_cache.toys) if toy.type == toyType ]

    def getToysBySlot(self, slotID):
        toys = self.__getCurrentToys()
        return toys.get(slotID, {})

    def getAllCollectedToysId(self):
        collectedToys = set()
        toyCollection = self._itemsCache.items.festivity.getToyCollection()
        for toyID, toyDescr in viewitems(holiday_ops.g_cache.toys):
            bytePos, mask = getToyMask(toyID, toyDescr.collection)
            if toyCollection[bytePos] & mask:
                collectedToys.add(toyID)

        return collectedToys

    @adisp_async
    @adisp_process
    def hangToy(self, toyID, slotID, callback=None):
        result = yield HangToyProcessor(toyID, slotID).request()
        self.__hangToyEffectEnabled = True
        if not result.success:
            SystemMessages.pushI18nMessage(result.userMsg, type=result.sysMsgType)
        if callback is not None:
            callback(result)
        return

    def getLevel(self, level):
        if self.__levelsInfo is None:
            self.__createLevels()
        return self.__levelsInfo[level]

    def checkForNewToys(self):
        for objType in CustomizationObjects.ALL:
            if self.checkForNewToysByType(objType):
                return True

        return False

    def checkForNewToysInSlot(self, slot):
        toyInSlots = self.getToysBySlot(slot)
        for toyID in toyInSlots:
            if toyInSlots[toyID].getUnseenCount() > 0:
                return True

        return False

    def checkForNewToysByType(self, objectType):
        toysType = TOY_TYPES_BY_OBJECT.get(objectType)
        slots = [ slot for slot in self.getSlotDescrs() if slot.type in toysType ]
        for slot in slots:
            if self.checkForNewToysInSlot(slot.id) and slot.unlockLevelID <= self.customizationObjects.getLevel(objectType):
                return True

        return False

    def showStateMessage(self):
        msg = _STATE_SYS_MESSAGES.get(self.__state)
        if msg is not None:
            SystemMessages.pushMessage(backport.text(msg.keyText), type=msg.type, priority=msg.priority, messageData={'header': backport.text(R.strings.lootboxes.restrictedMessage.header())})
        return

    def sendSeenToys(self, slotID):
        self.__commandProcessor.sendSeen(slotID)

    def chooseXPBonus(self, choiceID):
        self.__commandProcessor.chooseXPBonus(choiceID)

    def convertResources(self, initialResourceID, receivedResourceID, initialValue, callback=None):
        self.__commandProcessor.convertResources(initialResourceID, receivedResourceID, initialValue, callback)

    def prepareNotifications(self, tokens):
        self.__notificationHelper.prepareNotifications(tokens)

    def getNumberOfSlotsByType(self, slotType):
        return len([ slot for slot in self.getSlotDescrs() if slot.type == slotType ])

    def setWidgetLevelUpAnimationEnd(self):
        self.onWidgetLevelUpAnimationEnd()

    def setCustomizationObjectLevelUp(self):
        self.onCustomizationObjectLevelUp()

    def setSomethingVisited(self):
        eventStartTime = self.__serverSettings.getGeneralConfig().getEventStartTime()
        settings = AccountSettings.getSettings(HolidayOps.SETTINGS)
        savedTime = settings.get(HolidayOps.HO_SOMETHING_VISITED_TIMESTAMP)
        if savedTime < eventStartTime:
            settings[HolidayOps.HO_SOMETHING_VISITED_TIMESTAMP] = eventStartTime
            AccountSettings.setSettings(HolidayOps.SETTINGS, settings)

    @staticmethod
    def getSlotDescrs():
        return tuple(holiday_ops.g_cache.slots)

    @property
    def currencies(self):
        return self.__currenciesHelper

    @property
    def customizationObjects(self):
        return self.__customizationObjectsHelper

    @property
    def resourceCollecting(self):
        return self.__resourceCollectingHelper

    @property
    def requester(self):
        return self.__friendRequester if self._friendService.isInFriendHangar else self._itemsCache.items.festivity

    @property
    def sacksHelper(self):
        return self.__sacksHelper

    @property
    def surpriseBannerHelper(self):
        return self.__surpriseBannerHelper

    def getHangToyEffectEnabled(self):
        return self.__hangToyEffectEnabled

    def setHangToyEffectEnabled(self, value):
        self.__hangToyEffectEnabled = value

    def isRestoringSlots(self):
        return self.__isRestoringSlots

    def getHangarNameMask(self):
        return self.requester.getHangarNameMask()

    def addToys(self, toysDict=None):
        self.__commandProcessor.addToys(toysDict)

    def addResource(self, type_, count=1000):
        self.__commandProcessor.addResource(count, type_)

    def isTokenReceived(self, token):
        return self.requester.isTokenReceived(token)

    def isDogObtainTokenReceived(self):
        return self.isTokenReceived(PET_TOKEN)

    def isSackOwnerTokenReceived(self):
        return self.isTokenReceived(GuestsQuestsTokens.TOKEN_SACK_OWNER)

    def getTokenCount(self, token):
        return self.requester.getTokenCount(token)

    def getFirstNonReceivedMarketPlaceCollectionData(self):
        collection = self.__marketPlaceCollection
        res = [ (i, year) for i, year in collection if not isCollectionReceived(year) ]
        return (res if res else collection)[0]

    def setLastViewedTab(self, menuName='', tabName='', isReset=False):
        if isReset:
            self.__lastViewedTab = {}
        if not menuName or not tabName:
            return
        self.__lastViewedTab[menuName] = tabName

    def getLastViewedTab(self, menuName):
        return self.__lastViewedTab.get(menuName, '')

    def getInstalledToyInSlot(self, slotID):
        slotsData = self.requester.getSlotsData()
        return slotsData[slotID]

    def setResourceTypeFrom(self, resource):
        self.__resourceTypeFrom = resource

    def getResourceTypeFrom(self):
        return self.__resourceTypeFrom

    def setResourceTypeTo(self, resource):
        self.__resourceTypeTo = resource

    def getResourceTypeTo(self):
        return self.__resourceTypeTo

    def getPiggyTokensCount(self):
        return int(self.__piggyTokensCount)

    def setPiggyTokensCount(self, amount):
        self.__piggyTokensCount = amount

    def getIsPiggyOpenAnimationTriggered(self):
        return bool(self.__isPiggyOpenAnimationTriggered)

    def setIsPiggyOpenAnimationTriggered(self, isTriggered):
        self.__isPiggyOpenAnimationTriggered = isTriggered

    def setIsResourcesFinishVisited(self, isVisited):
        self.__isResourcesFinishVisited = isVisited

    def getIsResourcesFinishVisited(self):
        return self.__isResourcesFinishVisited

    def setFriendsResourcesFinishVisited(self, spaId):
        self.__friendsResourcesFinishVisited[spaId] = True

    def getFriendsResourcesFinishVisited(self, spaId):
        return self.__friendsResourcesFinishVisited.get(spaId, False)

    def switchEnvironmentState(self):
        currentIndex = EnvironmentState.ALL.index(self.getEnvironmentState())
        self.__environmentState = EnvironmentState.ALL[(currentIndex + 1) % len(EnvironmentState.ALL)]
        self.__hangarSpace.space.getSpace().setDefaultEnvironment(self.getEnvironmentState())
        self.__hangarSpace.space.getSpace().setEnvironment(self.getEnvironmentState())
        self.onEnvironmentStateUpdated()

    def getEnvironmentState(self):
        return self.__environmentState or self.__getDefaultEnvironmentState()

    @staticmethod
    def __getDefaultEnvironmentState():
        currentTime = datetime.now().hour
        return EnvironmentState.DAY if DAY_START_TIME <= currentTime < DAY_END_TIME else EnvironmentState.NIGHT

    @staticmethod
    def _onLoadingMilestoneReached(milestoneName):
        if milestoneName == Milestones.HANGAR_UI_READY:
            SoundGroups.g_instance.setState(HolidayOpsSoundVars.STATE_NEWYEAR_PLACE, HolidayOpsSoundStates.HANGAR)

    def __onSpaceRefresh(self):
        self.__hangarSpace.setEnvironment(self.getEnvironmentState())

    def __onClientUpdated(self, diff, _):
        festivityKey = self._itemsCache.items.festivity.dataKey
        if festivityKey in diff:
            if SyncDataKeys.POINTS in diff.get(CurrentHOConstants.PDATA_KEY, {}):
                if HolidayOpsAtmospherePresenter.getLevel() == holiday_ops.MAX_ATMOSPHERE_LVL:
                    setHolidayOpsSetting(HolidayOps.HO_MARKET_PLACE_PAGE_VISITED, False)
            if SyncDataKeys.SLOTS in diff.get(CurrentHOConstants.PDATA_KEY, {}):
                self.onUpdateSlots(list(enumerate(self.requester.getSlotsData())))
            keys = list(diff[festivityKey])
            self.onDataUpdated(keys, diff)

    def __onEventsDataChanged(self):
        self.__eventsDataUpdate()
        self.onStateChanged()
        if self.__levelsInfo is not None:
            for levelInfo in viewvalues(self.__levelsInfo):
                levelInfo.updateBonuses()

        self.onLevelsUpdated()
        return

    def __eventsDataUpdate(self):
        state = self.__getEventState()
        self.__setState(state)

    def __getEventState(self):
        state = None
        for action in viewvalues(self._eventsCache.getActions()):
            if 'EventState' in action.getModifiersDict():
                state = action.getModifiersDict()['EventState'].getState()

        return state

    def __setState(self, state):
        state = _getState(state)
        if self.__state != state:
            self.__showSystemMessage(state)
            self.__state = state

    def __showSystemMessage(self, newState):
        msg = _STATE_TRANSITION_SYS_MESSAGES.get((self.__state, newState))
        if msg is not None:
            SystemMessages.pushMessage(backport.text(msg.keyText), priority=msg.priority, type=msg.type)
        return

    def hangToys(self):
        self.__isRestoringSlots = True
        try:
            self.onUpdateSlots(list(enumerate(self.requester.getSlotsData())))
        finally:
            self.__isRestoringSlots = False

    def __createLevels(self):
        self.__levelsInfo = {}
        levelRewardsByID = holiday_ops.g_cache.levelRewardsByID
        quests = self._eventsCache.getQuestsByIDs(viewvalues(levelRewardsByID))
        for level in getLevelIndexes():
            self.__levelsInfo[level] = LevelInfo(level, quests[levelRewardsByID[level]])

    def __clear(self):
        self.__levelsInfo = None
        self.__resourceCollectingHelper.clear()
        self.__navigationHelper.clear()
        self.stopGlobalListening()
        self.__storedUserVehicle = None
        self.__marketPlaceCollection = []
        self.__currenciesHelper.clear()
        self.__customizationObjectsHelper.clear()
        self.__callbackDelayer.clearCallbacks()
        self.__sacksHelper.clear()
        self.__surpriseBannerHelper.clear()
        g_playerEvents.onClientUpdated -= self.__onClientUpdated
        g_playerEvents.onLoadingMilestoneReached -= self._onLoadingMilestoneReached
        self._eventsCache.onSyncCompleted -= self.__onEventsDataChanged
        self._friendService.onFriendHangarEnter -= self.__onFriendHangarEnter
        self._friendService.onFriendHangarExit -= self.__onFriendHangarExit
        self.__hoLsmObserver.onNavigationChanged -= self.__onSwitchView
        self.__hangarSpace.onSpaceRefresh -= self.__onSpaceRefresh
        self.__disconnectLSM()
        return

    def __disconnectLSM(self):
        appLoader = dependency.instance(IAppLoader)
        if appLoader.getSpaceID() != GuiGlobalSpaceID.LOBBY:
            return
        else:
            lsm = getLobbyStateMachine()
            if lsm is not None:
                lsm.disconnect(self.__hoLsmObserver)
            return

    def __getCurrentToys(self):
        return self.requester.getToys()

    def __onFriendHangarEnter(self, *args):
        self.__updateFriendHangar(True)
        self.__storePlayerState()
        self.__platoonController.onPlatoonTankVisualizationChanged(False)
        self.__heroTankController.setEnabled(False)

    def __onFriendHangarExit(self, *args):
        self.__updateFriendHangar(False)
        self.__restorePlayerState()
        self.__platoonController.onPlatoonTankVisualizationChanged(True)
        self.__heroTankController.setEnabled(True)
        self.__storedUserVehicle = None
        return

    def __storePlayerState(self):
        self.__storedUserVehicle = g_currentVehicle.invID
        g_currentVehicle.selectNoVehicle()

    def __restorePlayerState(self):
        if self.__storedUserVehicle:
            g_currentVehicle.selectVehicle(self.__storedUserVehicle)

    def __updateFriendHangar(self, isInFriend):
        self.__hangToyEffectEnabled = False
        self.hangToys()

    @staticmethod
    def __onSwitchView(menuName):
        if menuName == HOWidgetTopMenu.FRIENDS:
            lastSeenTime = getHolidayOpsSetting(HolidayOps.HO_NO_FRIENDS_PAGE_RESET_TIME)
            currentTime = time_utils.getServerUTCTime()
            resetTimeDelta = DAYS_BETWEEN_FRIEND_TAB_REMINDER * time_utils.ONE_DAY
            if currentTime >= lastSeenTime + resetTimeDelta:
                setHolidayOpsSetting(HolidayOps.HO_NO_FRIENDS_PAGE_RESET_TIME, currentTime)

    def __onServerSettingsChanged(self, diff):
        if CONFIG_NAME in diff:
            self.onServerSettingsChanged()
