# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/game_control/seniority_awards_controller.py
from __future__ import absolute_import
import logging
import re
from enum import Enum
from future.utils import viewitems
from typing import TYPE_CHECKING
import BigWorld
import Event
from constants import Configs
from gui import SystemMessages
from gui.ClientUpdateManager import g_clientUpdateManager
from gui.Scaleform.Waiting import Waiting
from gui.prb_control.entities.listener import IGlobalListener
from gui.prb_control.settings import FUNCTIONAL_FLAG
from gui.shared.gui_items import GUI_ITEM_TYPE
from gui.shared.items_cache import CACHE_SYNC_REASON
from gui.shared.notifications import NotificationPriorityLevel
from helpers import dependency, time_utils
from helpers.server_settings import SeniorityAwardsConfig
from skeletons.gui.customization import ICustomizationService
from skeletons.gui.game_control import ISeniorityAwardsController
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.server_events import IEventsCache
from skeletons.gui.shared import IItemsCache
from skeletons.gui.shared.utils import IHangarSpace
if TYPE_CHECKING:
    from gui.server_events.event_items import Quest
    from typing import Dict, Optional
REG_EXP_QUEST_YEAR_TIER = ':([Y, y]\\d+):'
REG_EXP_QUEST_TEST_GROUP = ':([A,a,B,b][T,t])'
REG_EXP_QUEST_CATEGORY = ':([Cc][Tt][Gg]\\d+)'
WDR_CURRENCY = 'wdrcoin'
CLAIM_REWARD_TIMEOUT = 20
SELECT_REWARD_TIMEOUT = 20
NEWBIE_BULLET_BATTLES_COUNT = 4
TRAINING_FLAGS = FUNCTIONAL_FLAG.TRAINING | FUNCTIONAL_FLAG.EPIC_TRAINING

class VehicleSelectionState(Enum):
    RECEIVED = 0
    SELECTION_FAILED = 1
    HAS_CLIENT_TOKENS = 2


class VehiclesForSelectionState(Enum):
    STATE_CHANGED = 0
    VEHICLES_CHANGED = 1


_logger = logging.getLogger(__name__)

class SeniorityAwardsController(ISeniorityAwardsController, IGlobalListener):
    __lobbyContext = dependency.descriptor(ILobbyContext)
    __itemsCache = dependency.descriptor(IItemsCache)
    __hangarSpace = dependency.descriptor(IHangarSpace)
    __eventsCache = dependency.descriptor(IEventsCache)
    __c11nService = dependency.descriptor(ICustomizationService)

    def __init__(self):
        super(SeniorityAwardsController, self).__init__()
        self.__em = Event.EventManager()
        self.onUpdated = Event.Event(self.__em)
        self.onVehicleSelectionChanged = Event.Event(self.__em)
        self.onQuestsReceived = Event.Event(self.__em)
        self.onBalanceUpdated = Event.Event(self.__em)
        self.onEntryPointUpdated = Event.Event(self.__em)
        self.__claimTimeoutId = None
        self.__isInCustomization = False
        self.__years = -1
        self.__yearTier = None
        self.__rewardCategory = None
        self.__testGroup = None
        self.__seniorityAwardsCompletedQuests = None
        self.__vehiclesForSelection = {}
        return

    @property
    def config(self):
        return self.__lobbyContext.getServerSettings().getSeniorityAwardsConfig() if self.__lobbyContext else SeniorityAwardsConfig()

    @property
    def isAvailable(self):
        return self.config.enabled and self.config.active

    @property
    def timeLeft(self):
        return self.config.endTime - time_utils.getServerUTCTime() if self.config.enabled else -1

    @property
    def isNotificationClockOn(self):
        return time_utils.getServerUTCTime() > self.config.clockOnNotification

    @property
    def isVehicleSelectionAvailable(self):
        return bool(self.isAvailable and not self.__hasClientTokens() and self.__itemsCache.items.tokens.isTokenAvailable(self.vehicleSelectionToken) and self.vehiclesForSelection)

    @property
    def yearsInGame(self):
        if self.__years < 0 and self.yearTier:
            self.__years = int(self.yearTier[1:])
        return self.__years

    @property
    def getVehiclesForSelectionCount(self):

        def __vehicleSelectionFilterFunc(q):
            return q.getID().startswith(self.vehicleSelectionQuestPrefix)

        vehCanSelectAmm = 0
        for quest in self.__eventsCache.getHiddenQuests(__vehicleSelectionFilterFunc).values():
            vehicleBonuses = quest.getBonuses('vehicles')
            if vehicleBonuses:
                questsBonusVehAmm = len(vehicleBonuses[0].getValue())
                vehCanSelectAmm = max(vehCanSelectAmm, questsBonusVehAmm)

        return vehCanSelectAmm

    @property
    def isRewardReceived(self):
        return self.__itemsCache.items.tokens.isTokenAvailable(self.config.receivedRewardsToken)

    @property
    def vehicleSelectionQuestPattern(self):
        return self.config.vehicleSelectionQuestPattern.format(category=self.rewardCategory or self.testGroup)

    @property
    def vehicleSelectionQuestPrefix(self):
        return self.vehicleSelectionQuestPattern.format(id='')

    @property
    def vehicleSelectionToken(self):
        return self.config.vehicleSelectionTokenPattern.format(category=self.rewardCategory or self.testGroup)

    @property
    def maxCategory(self):
        return 'ctg{}'.format(len(self.config.categories))

    @property
    def showRewardHangarNotification(self):
        return False

    @property
    def isEligibleToReward(self):
        return self.config.enabled and self.__itemsCache.items.tokens.isTokenAvailable(self.config.rewardEligibilityToken)

    @property
    def isNeedToShowRewardNotification(self):
        return self.isAvailable and self.__hangarSpace.spaceInited and self.isEligibleToReward and not self.isRewardReceived and self.config.showRewardNotification

    @property
    def isNeedToShowNotificationBullet(self):
        battlesCount = self.__itemsCache.items.getAccountDossier().getTotalStats().getBattlesCount()
        return battlesCount > NEWBIE_BULLET_BATTLES_COUNT

    @property
    def isNotificationBlocked(self):
        return time_utils.getServerUTCTime() < self.config.notificationStart

    @property
    def isEntryPointEnabled(self):
        return not self.isRewardReceived or self.isVehicleSelectionAvailable or self.getSACoin() > 0

    @property
    def isEntryPointActive(self):
        if self.prbEntity and (self.prbEntity.isInQueue() or self.prbEntity.getModeFlags() & TRAINING_FLAGS):
            return False
        if self.prbDispatcher and self.prbDispatcher.getFunctionalState().isInUnit():
            if self.prbEntity and self.prbEntity.getPlayerInfo().isReady:
                return False
        return not self.__isInCustomization

    def getSACoin(self):
        return self.__itemsCache.items.stats.dynamicCurrencies.get(WDR_CURRENCY, 0)

    @property
    def claimVehicleRewardTokenPattern(self):
        return self.config.claimVehicleRewardTokenPattern.format(category=self.rewardCategory or self.testGroup)

    @property
    def pendingReminderTimestamp(self):
        if not self.isAvailable:
            return None
        else:
            timestamp = time_utils.getServerUTCTime()
            reminders = self.config.reminders
            pendingNotifications = [ reminderTS for reminderTS in reminders if reminderTS < timestamp ]
            return max(pendingNotifications) if pendingNotifications else None

    @property
    def completedSeniorityAwardsQuests(self):
        if self.__seniorityAwardsCompletedQuests is None:

            def __questCompletedFilterFunc(q):
                return self.__filterFunc(q) and q.isCompleted()

            self.__seniorityAwardsCompletedQuests = self.__eventsCache.getHiddenQuests(__questCompletedFilterFunc)
        return self.__seniorityAwardsCompletedQuests

    @property
    def vehiclesForSelection(self):
        if not self.__vehiclesForSelection:
            self.__vehiclesForSelection = self.getAvailableVehicleSelectionRewards()
        return self.__vehiclesForSelection

    @property
    def rewardCategory(self):
        if self.__rewardCategory is None:
            self.__rewardCategory = ''
            for idx, years in self.config.categories.items():
                if self.yearsInGame in years:
                    self.__rewardCategory = idx
                    break

        return self.__rewardCategory

    @property
    def testGroup(self):
        if self.__testGroup is None:
            self.__testGroup = self.getTestGroupForQuests(list(self.completedSeniorityAwardsQuests))
        return self.__testGroup

    @property
    def yearTier(self):
        if self.__yearTier is None:
            completedQuests = list(self.completedSeniorityAwardsQuests)
            self.__yearTier = self.getSeniorityLevel(completedQuests, REG_EXP_QUEST_YEAR_TIER)
        return self.__yearTier

    def getTestGroupForQuests(self, completedQuests):
        return self.getSeniorityLevel(completedQuests, REG_EXP_QUEST_TEST_GROUP)

    def getCategoryForQuests(self, completedQuests):
        return self.getSeniorityLevel(completedQuests, REG_EXP_QUEST_CATEGORY)

    def isVehicleSelectionQuestCompleted(self, vehicleRewardId):
        return self.vehicleSelectionQuestPattern.format(id=vehicleRewardId) in self.completedSeniorityAwardsQuests

    def getVehicleSelectionRewards(self):

        def __vehicleSelectionFilterFunc(q):
            qId = q.getID()
            return qId.startswith(pattern)

        pattern = self.vehicleSelectionQuestPrefix
        bonusVehicles = {}
        for quest in self.__eventsCache.getHiddenQuests(__vehicleSelectionFilterFunc).values():
            rewardId = quest.getID().split(':')[-1]
            for vehBonus in quest.getBonuses('vehicles'):
                vehicles = vehBonus.getValue()
                for intCD in vehicles:
                    bonusVehicles[rewardId] = self.__itemsCache.items.getItemByCD(intCD)

        return bonusVehicles

    def getAvailableVehicleSelectionRewards(self):
        return {key:value for key, value in viewitems(self.getVehicleSelectionRewards()) if self.__itemsCache.items.inventory.getItemData(value.intCD) is None}

    def getVehicleSelectionQuestReward(self, vehicleRewardId):
        return self.getVehicleSelectionRewards()[vehicleRewardId] if self.isVehicleSelectionQuestCompleted(vehicleRewardId) else None

    def claimReward(self):
        self.__showWaiting()
        self.__scheduleClaimTimeout()
        BigWorld.player().requestSingleToken(self.config.claimRewardToken)

    def markRewardReceived(self):
        self.__hideWaiting()
        self.__cancelClaimTimeout()

    @staticmethod
    def getSeniorityLevel(completedQuests, regexp):
        seniorityLvl = ''
        if regexp:
            for questID in completedQuests:
                seniorityLvlSearch = re.search(regexp, questID)
                if seniorityLvlSearch is not None:
                    seniorityLvl = seniorityLvl or seniorityLvlSearch.groups(default='')[0]

        return seniorityLvl

    def onAccountBecomePlayer(self):
        super(SeniorityAwardsController, self).onAccountBecomePlayer()
        self.__lobbyContext.getServerSettings().onServerSettingsChange += self.__onSettingsChanged
        self.__itemsCache.onSyncCompleted += self.__onItemsCacheUpdated
        self.__eventsCache.onSyncCompleted += self.__onEventsCacheSynced
        g_clientUpdateManager.addCallbacks({'tokens': self.__onTokensUpdate,
         'cache.dynamicCurrencies.{}'.format(WDR_CURRENCY): self.__updateWDRCurrency})
        if self.__hangarSpace.spaceInited:
            self.__update()
        else:
            self.__hangarSpace.onSpaceCreate += self.__onHangarLoaded

    def onLobbyInited(self, event):
        super(SeniorityAwardsController, self).onLobbyInited(event)
        self.__isInCustomization = self.__isCustomizationState()
        self.__c11nService.onVisibilityChanged += self.__onC11nVisibilityChanged
        self.startGlobalListening()

    def onAccountBecomeNonPlayer(self):
        super(SeniorityAwardsController, self).onAccountBecomeNonPlayer()
        self.__clear()

    def onPrbEntitySwitched(self):
        self.onEntryPointUpdated()

    def onUnitPlayerRemoved(self, pInfo):
        self.onEntryPointUpdated()

    def onUnitPlayerStateChanged(self, pInfo):
        self.onEntryPointUpdated()

    def fini(self):
        self.__em.clear()
        self.__clear()
        super(SeniorityAwardsController, self).fini()

    def onDisconnected(self):
        self.__clear()
        super(SeniorityAwardsController, self).onDisconnected()

    def onAvatarBecomePlayer(self):
        self.__removeListeners()
        super(SeniorityAwardsController, self).onAvatarBecomePlayer()

    def __onHangarLoaded(self):
        self.__update()

    def __clear(self):
        self.__removeListeners()
        self.__cancelClaimTimeout()
        self.__clearCachedValues()

    def __clearCachedValues(self):
        self.__rewardCategory = None
        self.__testGroup = None
        self.__seniorityAwardsCompletedQuests = None
        self.__vehiclesForSelection.clear()
        self.__years = -1
        self.__yearTier = None
        return

    def __removeListeners(self):
        self.__lobbyContext.getServerSettings().onServerSettingsChange -= self.__onSettingsChanged
        self.__itemsCache.onSyncCompleted -= self.__onItemsCacheUpdated
        self.__eventsCache.onSyncCompleted -= self.__onEventsCacheSynced
        self.__hangarSpace.onSpaceCreate -= self.__onHangarLoaded
        self.__c11nService.onVisibilityChanged -= self.__onC11nVisibilityChanged
        self.stopGlobalListening()
        self.__isInCustomization = False
        g_clientUpdateManager.removeObjectCallbacks(self)

    @staticmethod
    def __isCustomizationState():
        from gui.Scaleform.daapi.view.lobby.customization.states import CustomizationState
        from gui.Scaleform.lobby_entry import getLobbyStateMachine
        lsm = getLobbyStateMachine()
        if lsm is None:
            return False
        else:
            state = lsm.getStateByCls(CustomizationState)
            return bool(state and state.isEntered())

    def __onC11nVisibilityChanged(self, isInCustomization):
        self.__isInCustomization = isInCustomization
        self.onEntryPointUpdated()

    def __onTokensUpdate(self, diff):
        eligibilityToken = self.config.rewardEligibilityToken
        if eligibilityToken and eligibilityToken in diff:
            self.__update()
        if self.vehicleSelectionToken in diff:
            self.__onVehicleSelectionStateChanged()

    def __updateWDRCurrency(self, *_):
        self.onBalanceUpdated()

    def __onSettingsChanged(self, diff):
        if Configs.SENIORITY_AWARDS_CONFIG.value in diff:
            self.__update()

    def __scheduleClaimTimeout(self):
        self.__cancelClaimTimeout()
        self.__claimTimeoutId = BigWorld.callback(CLAIM_REWARD_TIMEOUT, self.__onClaimRewardFailed)

    def __cancelClaimTimeout(self):
        if self.__claimTimeoutId:
            BigWorld.cancelCallback(self.__claimTimeoutId)
            self.__claimTimeoutId = None
        return

    def __onClaimRewardFailed(self):
        self.__cancelClaimTimeout()
        self.__hideWaiting()
        SystemMessages.pushI18nMessage('#system_messages:seniority_awards/claim_reward_failed', type=SystemMessages.SM_TYPE.Error, priority=NotificationPriorityLevel.HIGH)

    @staticmethod
    def __showWaiting():
        Waiting.show('claimSeniorityAwards')

    @staticmethod
    def __hideWaiting():
        Waiting.hide('claimSeniorityAwards')

    def __update(self):
        self.onUpdated()

    def __filterFunc(self, quest):
        qId = quest.getID()
        return qId.startswith(self.config.eventPrefix)

    def __onEventsCacheSynced(self, *_, **__):
        self.__clearCachedValues()
        self.onQuestsReceived()

    def __hasClientTokens(self):
        pattern = self.claimVehicleRewardTokenPattern.format(id='')
        return bool([ token for token in self.__itemsCache.items.tokens.getTokens() if token.startswith(pattern) ])

    def __onItemsCacheUpdated(self, reason, diff):
        if reason != CACHE_SYNC_REASON.CLIENT_UPDATE or diff is None or GUI_ITEM_TYPE.VEHICLE not in diff:
            return
        elif not self.isVehicleSelectionAvailable:
            return
        else:
            vehDiff = diff[GUI_ITEM_TYPE.VEHICLE]
            receivedVehicles = [ key for key, vehicle in self.vehiclesForSelection.items() if vehicle.intCD in vehDiff ]
            if receivedVehicles:
                for key in receivedVehicles:
                    self.vehiclesForSelection.pop(key, None)

                self.onVehicleSelectionChanged(VehiclesForSelectionState.VEHICLES_CHANGED)
            if not self.vehiclesForSelection:
                self.__onVehicleSelectionStateChanged()
            return

    def __onVehicleSelectionStateChanged(self):
        self.onVehicleSelectionChanged(VehiclesForSelectionState.STATE_CHANGED)
