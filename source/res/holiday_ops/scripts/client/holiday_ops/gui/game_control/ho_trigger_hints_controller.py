# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/game_control/ho_trigger_hints_controller.py
from __future__ import absolute_import, division
import typing
from enum import IntEnum
from future.utils import viewitems
import Event
from account_helpers.AccountSettings import HolidayOps
from constants import SECONDS_IN_DAY
from frameworks.wulf.view.array import fillStringsArray
from helpers import dependency
from holiday_ops.gui.ho_constants import SyncDataKeys, GuestsQuestsTokens, HOWidgetTopMenu, HOObjects, HOTabBarChallengeView
from holiday_ops.helpers import ho_time_utils
from holiday_ops.helpers.celebrity_quests_helpers import GuestsQuestsConfigHelper
from holiday_ops.helpers.holiday_ops_helper import getHolidayOpsSetting
from holiday_ops.skeletons.game_control import IHolidayOpsTriggerHintsController, ICelebrityController, IHolidayOpsController, ICelebritySceneController, IFriendServiceController
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from holiday_ops_common.configs.objects_config import ObjectsConfig
ZERO_LEVEL = 0

class TriggerHintsStates(IntEnum):
    RESOURCES = 0
    DECORATION_ZONES = 1
    GUESTA = 2
    TOURNAMENT = 3
    MARKETPLACE = 4
    NONE = 5


checkKeys = {SyncDataKeys.COMPLETED_GUEST_QUESTS,
 SyncDataKeys.RESOURCE_COLLECTING,
 SyncDataKeys.OBJECTS_LEVELS,
 SyncDataKeys.LEVEL}

class HolidayOpsTriggerHintsController(IHolidayOpsTriggerHintsController):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __celebrityController = dependency.descriptor(ICelebrityController)
    __celebritySceneController = dependency.descriptor(ICelebritySceneController)
    __friendService = dependency.descriptor(IFriendServiceController)
    onStateChanged = Event.Event()

    def __init__(self):
        super(HolidayOpsTriggerHintsController, self).__init__()
        self.__state = None
        self.__isHintSkipped = False
        return

    def onLobbyInited(self, event):
        self.__initialize()

    def onDisconnected(self):
        self.__clear()

    @property
    def triggerHintsState(self):
        return self.__state

    def checkForGuestARequirements(self, withoutResourceCheck=False):
        guestACompletedCount = self.__celebrityController.getCompletedGuestQuestsCount(GuestsQuestsTokens.GUEST_A)
        questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(GuestsQuestsTokens.GUEST_A)
        quests = questsHolder.getQuests()
        currency, price = GuestsQuestsConfigHelper.getQuestPrice(quests[0])
        resourceBalance = self.__hoController.currencies.getResourceBalance(currency)
        return guestACompletedCount == 0 and (withoutResourceCheck or price <= resourceBalance)

    def checkForTournamentRequirements(self, withoutHintSkippedCheck=False):
        return self.__celebritySceneController.completedQuestsCount == 0 and (withoutHintSkippedCheck or not self.__isHintSkipped)

    def checkForMarketplaceRequirements(self, withoutHintSkippedCheck=False):
        return self.__hoController.isMaxAtmosphereLevel() and not getHolidayOpsSetting(HolidayOps.IS_MARKETPLACE_TUTORIAL_VISITED)

    def hide(self):
        self.__isHintSkipped = True
        self.__updateState()

    def setActiveSidebarTabs(self, model, menuName, tabName):
        activeTabs = {HOWidgetTopMenu.GLADE: self.__gladeSidebarTriggerHints,
         HOWidgetTopMenu.CHALLENGE: self.__challengeSidebarTriggerHints}
        tabsList = activeTabs.get(menuName, lambda : [])()
        if tabName in tabsList:
            tabsList = []
        triggerHintTabsArray = model.triggerHintTabs.getActiveTabs()
        fillStringsArray(tabsList, triggerHintTabsArray)

    def getActiveMenuTabs(self, tabName):
        tabsList = []
        if self.triggerHintsState == TriggerHintsStates.DECORATION_ZONES:
            tabsList = [HOWidgetTopMenu.GLADE]
        elif self.triggerHintsState == TriggerHintsStates.GUESTA or self.triggerHintsState == TriggerHintsStates.TOURNAMENT:
            tabsList = [HOWidgetTopMenu.CHALLENGE]
        elif self.triggerHintsState == TriggerHintsStates.MARKETPLACE:
            tabsList = [HOWidgetTopMenu.MARKETPLACE]
        return [] if tabName in tabsList else tabsList

    def __initialize(self):
        if not self.__checkAnyRequirements():
            return
        self.__hoController.onStateChanged += self.__updateState
        self.__hoController.onDataUpdated += self.__onDataUpdated
        self.__hoController.currencies.onBalanceUpdated += self.__updateState
        self.__friendService.onFriendHangarEnter += self.__onFriendHangarEnter
        self.__friendService.onFriendHangarExit += self.__onFriendHangarExit
        self.__updateState()

    def __clear(self, withFriends=True):
        self.__hoController.onStateChanged -= self.__updateState
        self.__hoController.onDataUpdated -= self.__onDataUpdated
        self.__hoController.currencies.onBalanceUpdated -= self.__updateState
        self.__isHintSkipped = False
        self.__state = None
        if withFriends:
            self.__friendService.onFriendHangarEnter -= self.__onFriendHangarEnter
            self.__friendService.onFriendHangarExit -= self.__onFriendHangarExit
        return

    def __onDataUpdated(self, keys, _):
        if checkKeys.intersection(set(keys)):
            self.__updateState()

    def __onFriendHangarEnter(self, *_):
        self.__state = TriggerHintsStates.NONE
        self.onStateChanged()
        self.__clear(False)

    def __onFriendHangarExit(self, *_):
        self.__initialize()

    def __gladeSidebarTriggerHints(self):
        if self.triggerHintsState == TriggerHintsStates.RESOURCES:
            return [HOObjects.RESOURCES]
        return list(HOObjects.UPGRADABLE_GROUP) if self.triggerHintsState == TriggerHintsStates.DECORATION_ZONES else []

    def __challengeSidebarTriggerHints(self):
        if self.triggerHintsState == TriggerHintsStates.GUESTA:
            return [HOTabBarChallengeView.GUEST_A]
        return [HOTabBarChallengeView.TOURNAMENT] if self.triggerHintsState == TriggerHintsStates.TOURNAMENT else []

    def __checkIsEnoughToBuy(self, nextLevelDescr):
        levelPrice = nextLevelDescr.getLevelPrice()
        return all((self.__hoController.currencies.getResourceBalance(currency) >= count for currency, count in viewitems(levelPrice)))

    @dependency.replace_none_kwargs(itemsCache=IItemsCache, hoCtrl=IHolidayOpsController)
    def __checkForResourcesRequirements(self, itemsCache=None, hoCtrl=None):
        lastCollectingDay, _, __ = itemsCache.items.festivity.getResourceCollecting()
        eventStartTime = hoCtrl.serverSettings.getGeneralConfig().getEventStartTime()
        startOfDayOffset = ho_time_utils.getStartOfNewGameDayOffset()
        eventStartDay = (eventStartTime - startOfDayOffset) // SECONDS_IN_DAY - 1
        return lastCollectingDay is None or lastCollectingDay < eventStartDay

    def __checkForDecorationZonesRequirements(self, withoutResourceCheck=False):
        objectsConfig = self.__hoController.customizationObjects.getConfig()
        decorationsCurrentLevels = [ self.__hoController.customizationObjects.getLevel(i) for i in HOObjects.UPGRADABLE_GROUP ]
        firObject = objectsConfig.getObjectByID(HOObjects.TREE).getNextLevel(ZERO_LEVEL)
        fairObject = objectsConfig.getObjectByID(HOObjects.FIELD_KITCHEN).getNextLevel(ZERO_LEVEL)
        installationObject = objectsConfig.getObjectByID(HOObjects.SCULPTURE).getNextLevel(ZERO_LEVEL)
        return max(decorationsCurrentLevels) == ZERO_LEVEL and (withoutResourceCheck or any((self.__checkIsEnoughToBuy(obj) for obj in [firObject, fairObject, installationObject])))

    def __checkAnyRequirements(self):
        return self.__checkForResourcesRequirements() or self.__checkForDecorationZonesRequirements(True) or self.checkForGuestARequirements(True) or self.checkForTournamentRequirements(True) or self.checkForMarketplaceRequirements(True)

    def __updateState(self):
        lastState = self.__state
        if self.__checkForResourcesRequirements():
            self.__state = TriggerHintsStates.RESOURCES
        elif self.__checkForDecorationZonesRequirements():
            self.__state = TriggerHintsStates.DECORATION_ZONES
            if self.__isHintSkipped:
                self.__isHintSkipped = False
        elif self.checkForGuestARequirements():
            self.__state = TriggerHintsStates.GUESTA
            if self.__isHintSkipped:
                self.__isHintSkipped = False
        elif self.checkForTournamentRequirements():
            self.__state = TriggerHintsStates.TOURNAMENT
        elif self.checkForMarketplaceRequirements():
            self.__state = TriggerHintsStates.MARKETPLACE
        else:
            self.__state = TriggerHintsStates.NONE
        if lastState != self.__state:
            self.onStateChanged()
        if not self.__checkAnyRequirements():
            self.__clear()
