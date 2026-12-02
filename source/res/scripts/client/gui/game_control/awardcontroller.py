# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/game_control/AwardController.py
from __future__ import absolute_import
import functools
import logging
import typing
import weakref
from builtins import filter, range
from collections import OrderedDict, namedtuple
from copy import deepcopy
from functools import partial
from future.utils import iteritems, itervalues, listvalues, viewitems, viewvalues
from itertools import chain
import BigWorld
from account_helpers.AccountSettings import AccountSettings, RANKED_CURRENT_AWARDS_BUBBLE_YEAR_REACHED, RANKED_YEAR_POSITION, SPEAKERS_DEVICE
from account_helpers.settings_core.settings_constants import SOUND, OnceOnlyHints
from adisp import adisp_process
from gui.impl.dialogs.dialogs import showRenewableSubscriptionRewardDialog
from shared_utils import first, findFirst, safeExecute
import ArenaType
import gui.awards.event_dispatcher as award_events
import personal_missions
import wg_async
from PlayerEvents import g_playerEvents
from achievements20.cache import ALLOWED_ACHIEVEMENT_TYPES as ADVANCED_ACHIEVEMENT_TYPES
from battle_pass_common import BattlePassRewardReason, get3DStyleProgressToken, isPostProgressionChapter
from challenges_common import ChallengeMainRewardTypes, ChallengeTokenType, isChallengeQuest, CHALLENGES_FAIL_QUEST_POSTFIX
from battle_results import ARENA_BONUS_TYPE_TO_SM_TYPE_BATTLE_RESULT
from blueprints.BlueprintTypes import BlueprintTypes
from blueprints.FragmentTypes import getFragmentType
from chat_shared import SYS_MESSAGE_TYPE
from collector_vehicle import CollectorVehicleConsts
from constants import DOSSIER_TYPE, EVENT_TYPE, INVOICE_ASSET, PREMIUM_TYPE, ARENA_BONUS_TYPE, PENALTY_TYPES
from dossiers2.custom.collector20 import COLLECTOR20_MEDAL_ID, COLLECTOR20_BADGE_IDS
from dossiers2.custom.records import DB_ID_TO_RECORD
from dossiers2.ui.achievements import BADGES_BLOCK
from dossiers2.ui.layouts import PERSONAL_MISSIONS_GROUP
from fairplay_violation_types import getPenaltyTypeAndViolationName, getFairplayViolationLocale, FAIRPLAY_EXCLUDED_ARENA_BONUS_TYPES
from goodies.goodie_constants import GOODIE_VARIETY, GOODIE_TARGET_TYPE
from gui import DialogsInterface, SystemMessages
from gui.Scaleform.daapi.settings.views import VIEW_ALIAS
from gui.Scaleform.framework.entities.View import ViewKey
from gui.Scaleform.framework.managers.view_lifecycle_watcher import IViewLifecycleHandler, ViewLifecycleWatcher
from gui.Scaleform.locale.MESSENGER import MESSENGER
from gui.Scaleform.locale.SYSTEM_MESSAGES import SYSTEM_MESSAGES
from gui.awards.event_dispatcher import showDynamicAward
from gui.battle_pass.battle_pass_constants import MIN_LEVEL
from gui.battle_pass.battle_pass_helpers import getStyleInfoForChapter
from gui.battle_pass.state_machine.state_machine_helpers import packStartEvent, packToken, defaultEventMethod, multipleBattlePassPurchasedEventMethod
from gui.customization.shared import checkIsFirstProgressionDecalOnVehicle
from gui.impl import backport
from gui.impl.auxiliary.rewards_helper import getProgressiveRewardBonuses, BlueprintBonusTypes
from gui.impl.gen import R
from gui.impl.gen.view_models.views.loot_box_view.loot_congrats_types import LootCongratsTypes
from gui.impl.lobby.awards.items_collection_provider import MultipleProductAwardRewardsMainPacker
from gui.impl.lobby.challenges.views_helpers import parseChallengeQuestId
from gui.impl.lobby.clan_supply.bonus_packers import extractBonuses
from gui.impl.lobby.clan_supply.clan_supply_helpers import showClanSupplyRewardWindow
from gui.impl.lobby.gf_notifications import pushGFNotification, GFNotificationTemplates
from gui.impl.lobby.mapbox.map_box_awards_view import MapBoxAwardsViewWindow
from gui.impl.lobby.personal_missions_30.personal_mission_constants import REWARDS_VIEW_TYPES
from gui.impl.lobby.seniority_awards.seniority_awards_helper import formatRewardCategoryForUI
from gui.impl.lobby.winback.winback_reward_view import WinbackRewardWindow
from gui.impl.pub.notification_commands import WindowNotificationCommand
from gui.limited_ui.lui_rules_storage import LUI_RULES
from gui.prb_control.entities.listener import IGlobalListener
from gui.prestige.prestige_helpers import hasVehiclePrestige, showPrestigeRewardWindow, needShowPrestigeRewardWindow, openRewardScreens, needShowPrestigeMilestonesRewardWindow
from gui.ranked_battles import ranked_helpers
from gui.ranked_battles.constants import YEAR_AWARD_SELECTABLE_OPT_DEVICE_PREFIX
from gui.server_events import awards, events_dispatcher as quests_events, recruit_helper
from gui.server_events.bonuses import getServiceBonuses, getMergedBonusesFromDicts, GoodiesBonus, VehiclesBonus
from gui.server_events.events_dispatcher import showCurrencyReserveAwardWindow, showBanWindow, showPenaltyWindow, showWarningWindow
from gui.server_events.events_helpers import isACEmailConfirmationQuest, isDailyQuest, getIdxFromQuestID, isPMAdvancedOperationFinishedQuest
from gui.server_events.finders import CHAMPION_BADGES_BY_BRANCH, CHAMPION_BADGE_AT_OPERATION_ID, PM_FINAL_TOKEN_QUEST_IDS_BY_OPERATION_ID, getBranchByOperationId, NO_AWARD_LIST_HONOR_POSTFIX, NO_AWARD_LIST_FINISHED_QUEST, isPMNoAwardListMilestone
from gui.shared import EVENT_BUS_SCOPE, events, g_eventBus
from gui.shared.account_settings_helper import AccountSettingsHelper
from gui.shared.event_dispatcher import showBadgeInvoiceAwardWindow, showBattlePass, showBattlePassAwardsWindow, showBattlePassVehicleAwardWindow, showChallengesAwardsWindow, showDedicationRewardWindow, showEliteWindow, showMultiAwardWindow, showProgressionRequiredStyleUnlockedWindow, showProgressiveItemsRewardWindow, showProgressiveRewardAwardWindow, showRankedSeasonCompleteView, showRankedSelectableReward, showRankedYearAwardWindow, showRankedYearLBAwardWindow, showSeniorityRewardAwardWindow, showSteamEmailConfirmRewardsView, showSeniorityRewardVehiclesWindow, showCustomizationRarityAwardScreen, showCollector20RewardWindow, showPMAdvancedRewardsWindow
from gui.shared.events import CustomizationEvent, PersonalMissionsEvent
from gui.shared.formatters.time_formatters import getTillTimeByResource
from gui.shared.gui_items import GUI_ITEM_TYPE, GUI_ITEM_TYPE_NAMES
from gui.shared.gui_items.dossier.factories import getAchievementFactory
from gui.shared.system_factory import registerAwardControllerHandlers, collectAwardControllerHandlers, collectSeniorityAwardsExtraRewards
from gui.shared.utils import isPopupsWindowsOpenDisabled
from gui.sounds.sound_constants import SPEAKERS_CONFIG
from helpers import dependency, i18n
from items import ITEM_TYPE_INDICES, vehicles as vehicles_core
from items.components.c11n_constants import Rarity
from items.components.crew_books_constants import CREW_BOOK_DISPLAYED_AWARDS_COUNT
from messenger.formatters import TimeFormatter
from messenger.formatters.service_channel import TelecomReceivedInvoiceFormatter, ChallengesAchievesFormatter
from messenger.m_constants import SCH_CLIENT_MSG_TYPE
from messenger.proto.events import g_messengerEvents
from nations import NAMES
from piggy_bank_common.settings_constants import CREDITS_VALUE_KEY, GOLD_VALUE_KEY, FREE_XP_VALUE_KEY
from potapov_quests import isWithoutAwardListBranchQuest
from skeletons.account_helpers.settings_core import ISettingsCore
from skeletons.gui.app_loader import IAppLoader
from skeletons.gui.battle_matters import IBattleMattersController
from skeletons.gui.challenges import IChallengesController
from skeletons.gui.customization import ICustomizationService
from skeletons.gui.game_control import IAwardController, IBattlePassController, ILimitedUIController, IMapboxController, IRankedBattlesController, IWotPlusController, ISeniorityAwardsController, IWinbackController
from skeletons.gui.goodies import IGoodiesCache
from skeletons.gui.impl import IGuiLoader, INotificationWindowController
from skeletons.gui.platform.catalog_service_controller import IPurchaseCache
from skeletons.gui.server_events import IEventsCache
from skeletons.gui.shared import IItemsCache
from skeletons.gui.shared.utils import IHangarSpace
from skeletons.gui.sounds import ISoundsController
from skeletons.gui.system_messages import ISystemMessages
if typing.TYPE_CHECKING:
    from typing import Tuple, Union, Dict, Literal, Optional, Container
    from messenger.proto.bw.wrappers import _ServiceChannelData
    from gui.platform.catalog_service.controller import _PurchaseDescriptor
_logger = logging.getLogger(__name__)

class QUEST_AWARD_POSTFIX(object):
    CREW_BOOKS = 'awardcrewbook'


_POPUP_RECORDS = 'popUpRecords'

class _NonOverlappingStarBehaviorDescr(object):
    __NON_OVERLAPPING_START_BEHAVIOR = ()

    @classmethod
    def hasAnyOverlap(cls):
        overlaps = list((AccountSettingsHelper.isWelcomeScreenShown(behavior) for behavior in cls.__NON_OVERLAPPING_START_BEHAVIOR))
        return any((not overlap for overlap in overlaps))

    def __set__(self, obj, value_):
        obj.wasBehaviorOnStart = value_

    def __get__(self, obj, type=None):
        value = obj.wasBehaviorOnStart and self.hasAnyOverlap()
        obj.wasBehaviorOnStart = value
        return value


class _NonOverlappingViewsLifecycleHandler(IViewLifecycleHandler):
    __NON_OVERLAPPING_VIEWS = (VIEW_ALIAS.LOBBY_CUSTOMIZATION,)

    def __init__(self, postponeAwardsCallback, handlePostponedCallback):
        super(_NonOverlappingViewsLifecycleHandler, self).__init__([ ViewKey(alias) for alias in self.__NON_OVERLAPPING_VIEWS ])
        self.__openedViews = set()
        self.__postponeAwardsCallback = postponeAwardsCallback
        self.__handlePostponedCallback = handlePostponedCallback

    def onViewCreated(self, view):
        self.__postponeAwardsCallback(True)
        self.__openedViews.add(view.key)

    def onViewDestroyed(self, view):
        self.__openedViews.discard(view.key)
        if not self.__openedViews:
            self.__postponeAwardsCallback(False)
            self.__handlePostponedCallback()


def _showDailyQuestEpicRewardScreen(quest, context):
    bonusesFromMissionAward = awards.EpicAward(quest, context, None).getAwards()
    if bonusesFromMissionAward:
        showProgressiveRewardAwardWindow(bonusesFromMissionAward, LootCongratsTypes.INIT_CONGRAT_TYPE_EPIC_REWARDS, 0)
    return


def _getBlueprintActualBonus(data, quest):
    questData = data.get('detailedRewards', {}).get(quest.getID(), {})
    if 'blueprints' in questData:
        blueprintActualBonus = questData.get('blueprints', {})
        actualQuest = deepcopy(quest)
        actualQuest.getData()['bonus'].update({'blueprints': blueprintActualBonus})
        return actualQuest
    return quest


class AwardController(IAwardController, IGlobalListener):
    appLoader = dependency.descriptor(IAppLoader)
    eventsCache = dependency.descriptor(IEventsCache)
    settingsCore = dependency.descriptor(ISettingsCore)
    hasBehaviorOnStart = _NonOverlappingStarBehaviorDescr()

    def __init__(self):
        super(AwardController, self).__init__()
        self.__handlers = []
        self._delayedHandlers = []
        self.__isLobbyLoaded = False
        self.__postpone = False
        self.__viewLifecycleWatcher = ViewLifecycleWatcher()
        self.hasBehaviorOnStart = False

    def init(self):
        handlers = collectAwardControllerHandlers()
        self.__handlers = [ handler(self) for handler in handlers ]
        for handler in self.__handlers:
            handler.init()

    def fini(self):
        for handler in self.__handlers:
            handler.fini()

    def postponeOrCall(self, handler, ctx):
        if self.canShow():
            safeExecute(functools.partial(handler, ctx))
        else:
            _logger.debug('Postponed award call: %s, %s', handler, ctx)
            self._delayedHandlers.insert(0 if isinstance(handler, BattlePassRewardHandler) else len(self._delayedHandlers), (handler, ctx))

    def handlePostponed(self, *_):
        while self.canShow() and self._delayedHandlers:
            handler, ctx = self._delayedHandlers.pop()
            _logger.debug('Calling postponed award handler: %s, %s', handler, ctx)
            safeExecute(functools.partial(handler, ctx))

    def canShow(self):
        if self.__postpone:
            return False
        elif self.__isLobbyLoaded:
            if self.hasBehaviorOnStart:
                return False
            popupsWindowsDisabled = isPopupsWindowsOpenDisabled()
            prbDispatcher = self.prbDispatcher
            if prbDispatcher is None:
                return not popupsWindowsDisabled
            return not popupsWindowsDisabled and not prbDispatcher.getFunctionalState().hasLockedState
        else:
            return self.__isLobbyLoaded

    def onAvatarBecomePlayer(self):
        self.__isLobbyLoaded = False
        if self.hasBehaviorOnStart:
            self.hasBehaviorOnStart = False
            self.settingsCore.onSettingsChanged -= self.onSettingsChanged
        for handler in self.__handlers:
            handler.onAvatarBecomePlayer()

        self.stopGlobalListening()

    def onAccountBecomeNonPlayer(self):
        self.hasBehaviorOnStart = False

    def onConnected(self):
        self.hasBehaviorOnStart = True

    def onDisconnected(self):
        self.__isLobbyLoaded = False
        self.stopGlobalListening()
        if self.hasBehaviorOnStart:
            self.hasBehaviorOnStart = False
            self.settingsCore.onSettingsChanged -= self.onSettingsChanged
        for handler in self.__handlers:
            handler.stop()

        self.__viewLifecycleWatcher.stop()
        self.__postpone = False

    def onLobbyInited(self, *args):
        self.startGlobalListening()
        self.__isLobbyLoaded = True
        if self.hasBehaviorOnStart:
            self.settingsCore.onSettingsChanged += self.onSettingsChanged
        self.handlePostponed()
        for handler in self.__handlers:
            handler.start()

        app = self.appLoader.getApp()
        handler = _NonOverlappingViewsLifecycleHandler(postponeAwardsCallback=self.__postponeAwards, handlePostponedCallback=self.handlePostponed)
        self.__viewLifecycleWatcher.start(app.containerManager, [handler])

    def onPlayerStateChanged(self, entity, roster, accountInfo):
        self.handlePostponed()

    def onUnitFlagsChanged(self, flags, timeLeft):
        self.handlePostponed()

    def onDequeued(self, queueType, *args):
        self.handlePostponed()

    def onSettingsChanged(self, diff):
        if not self.hasBehaviorOnStart:
            self.settingsCore.onSettingsChanged -= self.onSettingsChanged
            self.handlePostponed()

    def __postponeAwards(self, value):
        self.__postpone = value


class AwardHandler(object):
    itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, awardCtrl):
        self._awardCtrl = weakref.proxy(awardCtrl)

    def init(self):
        pass

    def fini(self):
        pass

    def start(self):
        pass

    def stop(self):
        pass

    def handle(self, *args):
        if self._needToShowAward(args):
            self._awardCtrl.postponeOrCall(self._showAward, args)

    def isShowCongrats(self, quest):
        return quest.getData().get('showCongrats', False) if quest else False

    def onAvatarBecomePlayer(self):
        pass

    def _needToShowAward(self, ctx):
        raise NotImplementedError

    def _showAward(self, ctx):
        raise NotImplementedError


class ServiceChannelHandler(AwardHandler):
    eventsCache = dependency.descriptor(IEventsCache)

    def __init__(self, channelType, awardCtrl):
        super(ServiceChannelHandler, self).__init__(awardCtrl)
        self.__type = channelType

    def init(self):
        g_messengerEvents.serviceChannel.onChatMessageReceived += self.handle

    def fini(self):
        g_messengerEvents.serviceChannel.onChatMessageReceived -= self.handle

    def _needToShowAward(self, ctx):
        _, message = ctx
        return message is not None and message.type == self.__type and message.data is not None and message.data


class MultiTypeServiceChannelHandler(ServiceChannelHandler):

    def __init__(self, handledTypes, awardCtrl):
        super(MultiTypeServiceChannelHandler, self).__init__(None, awardCtrl)
        self.__types = handledTypes
        return

    def _needToShowAward(self, ctx):
        _, message = ctx
        return message is not None and message.data is not None and message.type in self.__types

    def _showAward(self, ctx):
        pass


class EliteWindowHandler(AwardHandler):
    __gui = dependency.descriptor(IGuiLoader)

    def init(self):
        g_playerEvents.onVehicleBecomeElite += self.handle

    def fini(self):
        g_playerEvents.onVehicleBecomeElite -= self.handle

    def _needToShowAward(self, ctx):
        return self.__gui.windowsManager.getViewByLayoutID(R.views.lobby.blueprints.blueprint_screen.blueprint_screen.BlueprintScreen()) is None

    def _showAward(self, ctx):
        if BigWorld.checkUnattended():
            return
        vehTypeCompDescrs = ctx
        for vehTypeCompDescr in vehTypeCompDescrs:
            showEliteWindow(vehTypeCompDescr)


class PunishWindowHandler(ServiceChannelHandler):
    __notificationMgr = dependency.descriptor(INotificationWindowController)

    def __init__(self, awardCtrl):
        super(PunishWindowHandler, self).__init__(self.channelType, awardCtrl)

    @property
    def channelType(self):
        return SYS_MESSAGE_TYPE.battleResults.index()

    def _showAward(self, ctx):
        _, message = ctx
        arenaTypeID = message.data.get('arenaTypeID', 0)
        if arenaTypeID > 0 and arenaTypeID in ArenaType.g_cache:
            arenaType = ArenaType.g_cache[arenaTypeID]
        else:
            arenaType = None
        arenaCreateTime = message.data.get('arenaCreateTime', None)
        fairplayViolations = message.data.get('fairplayViolations', None)
        bonusType = message.data.get('bonusType')
        if bonusType == ARENA_BONUS_TYPE.COMP7:
            return
        else:
            if arenaCreateTime and arenaType and bonusType not in FAIRPLAY_EXCLUDED_ARENA_BONUS_TYPES and fairplayViolations is not None and fairplayViolations[:2] != (0, 0):
                restriction = message.data.get('restriction', None)
                banDuration = restriction[1] if restriction else 0
                arenaTimeStr = TimeFormatter.getActualMsgTimeStr(arenaCreateTime)
                penaltyType, violationName, isAFKPenalty = getPenaltyTypeAndViolationName(fairplayViolations, banDuration)
                punishmentReason = backport.text(getFairplayViolationLocale(violationName))
                banDurationStr = getTillTimeByResource(banDuration, R.strings.dialogs.punishmentWindow.time, removeLeadingZeros=True)
                if penaltyType == PENALTY_TYPES.BAN:
                    self._showBanWindow(arenaTypeID, arenaTimeStr, banDurationStr)
                elif penaltyType == PENALTY_TYPES.PENALTY:
                    self._showPenaltyWindow(arenaTypeID, arenaTimeStr, punishmentReason, isAFKPenalty)
                else:
                    self._showWarningWindow(arenaTypeID, arenaTimeStr, punishmentReason, isAFKPenalty)
            return

    def _showBanWindow(self, arenaTypeID, arenaTimeStr, banDurationStr):
        showBanWindow(arenaTypeID, arenaTimeStr, banDurationStr)

    def _showPenaltyWindow(self, arenaTypeID, arenaTimeStr, punishmentReason, isAFKPenalty):
        showPenaltyWindow(arenaTypeID, arenaTimeStr, punishmentReason, isAFKPenalty)

    def _showWarningWindow(self, arenaTypeID, arenaTimeStr, punishmentReason, isAFKPenalty):
        showWarningWindow(arenaTypeID, arenaTimeStr, punishmentReason, isAFKPenalty)


class PersonalMissionBonusHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(PersonalMissionBonusHandler, self).__init__(SYS_MESSAGE_TYPE.potapovQuestBonus.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        if not super(PersonalMissionBonusHandler, self)._needToShowAward(ctx):
            return False
        else:
            _, msg = ctx
            if msg is None or not isinstance(msg.data, dict):
                return False
            potapovQuestID = msg.data.get('potapovQuestID', 0)
            if potapovQuestID:
                branch = personal_missions.g_cache.branchByMissionID(potapovQuestID)
                if branch in personal_missions.PM_BRANCH.MUTUAL_EXCLUSION_BRANCHES[personal_missions.PM_BRANCH.QUEST_GROUPS.GROUP_2]:
                    return False
            return True

    def _showAward(self, ctx):
        _logger.debug('Show personal mission bonus award! %s', ctx)
        data = ctx[1].data
        achievements = []
        for recordIdx, value in data.get(_POPUP_RECORDS, []):
            factory = getAchievementFactory(DB_ID_TO_RECORD[recordIdx])
            if factory is not None:
                a = factory.create(value=int(value))
                if a is not None:
                    achievements.append(a)

        if achievements:
            quests_events.showAchievementsAward(achievements)
        return


class PersonalMissionWindowAfterBattleHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(PersonalMissionWindowAfterBattleHandler, self).__init__(SYS_MESSAGE_TYPE.battleResults.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        if not super(PersonalMissionWindowAfterBattleHandler, self)._needToShowAward(ctx):
            return False
        else:
            _, msg = ctx
            if msg is None or not isinstance(msg.data, dict):
                return False
            potapovQuestID = msg.data.get('potapovQuestID', 0)
            if potapovQuestID:
                branch = personal_missions.g_cache.branchByMissionID(potapovQuestID)
                if branch in personal_missions.PM_BRANCH.MUTUAL_EXCLUSION_BRANCHES[personal_missions.PM_BRANCH.QUEST_GROUPS.GROUP_2]:
                    return False
            return True

    def _showAward(self, ctx):
        achievements = []
        popUpRecords = ctx[1].data.get(_POPUP_RECORDS, [])
        for recordIdx, value in popUpRecords:
            recordName = DB_ID_TO_RECORD[recordIdx]
            if recordName in PERSONAL_MISSIONS_GROUP:
                factory = getAchievementFactory(recordName)
                if factory is not None:
                    a = factory.create(value=int(value))
                    if a is not None:
                        achievements.append(a)

        if achievements:
            quests_events.showAchievementsAward(achievements)
        return


class TokenQuestsWindowHandler(ServiceChannelHandler):
    seniorityAwardCtrl = dependency.descriptor(ISeniorityAwardsController)

    def __init__(self, awardCtrl):
        super(TokenQuestsWindowHandler, self).__init__(SYS_MESSAGE_TYPE.tokenQuests.index(), awardCtrl)

    def _showAward(self, ctx):
        data = ctx[1].data
        completedQuests = {}
        allQuests = self.eventsCache.getAllQuests(includePersonalMissions=True)
        seniorityQuestPrefix = self.seniorityAwardCtrl.config.rewardQuestsPrefix
        for qID in data.get('completedQuestIDs', set()):
            if qID in allQuests:
                if self.isShowCongrats(allQuests[qID]):
                    vehiclesList = data.get('detailedRewards', {}).get(qID, {}).get('vehicles', [])
                    vehiclesDict = vehiclesList[0] if vehiclesList else {}
                    windowCtx = {'eventsCache': self.eventsCache,
                     'bonusVehicles': vehiclesDict}
                    currentQuest = allQuests[qID]
                    blueprintDict = data.get('detailedRewards', {}).get(qID, {}).get('blueprints', {})
                    currentQuest = _getBlueprintActualBonus(blueprintDict, currentQuest)
                    if not seniorityQuestPrefix or seniorityQuestPrefix not in qID:
                        completedQuests[qID] = (currentQuest, windowCtx)

        for quest, context in viewvalues(completedQuests):
            if not isDailyQuest(str(quest.getID())):
                self._showWindow(quest, context)

    @staticmethod
    def _showWindow(quest, context):
        quests_events.showMissionAward(quest, context)


class SeniorityAwardsWindowHandler(ServiceChannelHandler):
    eventsCache = dependency.descriptor(IEventsCache)
    seniorityAwardCtrl = dependency.descriptor(ISeniorityAwardsController)

    def __init__(self, awardCtrl):
        super(SeniorityAwardsWindowHandler, self).__init__(SYS_MESSAGE_TYPE.tokenQuests.index(), awardCtrl)
        self.__completedQuests = None
        self.__mergedRewards = None
        self.__questsData = None
        self.__category = None
        self.__callback = None
        return

    def fini(self):
        self.__completedQuests = None
        self.seniorityAwardCtrl.onQuestsReceived -= self.__onQuestsReceived
        self.seniorityAwardCtrl.onUpdated -= self.__onSAConfigReady
        super(SeniorityAwardsWindowHandler, self).fini()
        return

    def _needToShowAward(self, ctx):
        if ctx == (None,):
            return self.__update()
        _, message = ctx
        if not super(SeniorityAwardsWindowHandler, self)._needToShowAward(ctx):
            return False
        data = message.data
        seniorityQuestPrefix = self.seniorityAwardCtrl.config.rewardQuestsPrefix
        if not seniorityQuestPrefix:
            self.seniorityAwardCtrl.onUpdated += self.__onSAConfigReady
            return False
        completedQuests = tuple((qID for qID in data.get('completedQuestIDs', set()) if qID.startswith(seniorityQuestPrefix)))
        if completedQuests:
            self.__completedQuests = completedQuests
            self.__questsData = data
            return self.__update()
        else:
            return False

    def _showAward(self, ctx=None):
        if self.__mergedRewards:
            vehicles = self.__mergedRewards.get('vehicles', [])
            if vehicles or self.seniorityAwardCtrl.isVehicleSelectionAvailable:
                showSeniorityRewardVehiclesWindow(vehicles, category=self.__category, isInitialFlow=True)
            self.seniorityAwardCtrl.markRewardReceived()
            showSeniorityRewardAwardWindow(self.__mergedRewards, category=self.__category)
            for issueExtraRewards in collectSeniorityAwardsExtraRewards():
                issueExtraRewards()

            self.__mergedRewards = None
            self.__questsData = None
            self.__completedQuests = None
            self.__category = None
        return

    def __update(self):
        if self.__questsData:
            allQuests = self.seniorityAwardCtrl.completedSeniorityAwardsQuests
            detailedRewards = self.__questsData.get('detailedRewards', {})
            rewards = list((detailedRewards.get(qID, {}) for qID in self.__completedQuests if self.isShowCongrats(allQuests.get(qID))))
            if rewards:
                self.__mergedRewards = getMergedBonusesFromDicts(rewards)
                self.__category = self.__getCategory()
                return True
            self.seniorityAwardCtrl.onQuestsReceived += self.__onQuestsReceived
        return False

    def __getCategory(self):
        rewardCategory = self.seniorityAwardCtrl.getCategoryForQuests(self.__completedQuests)
        testGroup = self.seniorityAwardCtrl.getTestGroupForQuests(self.__completedQuests)
        return formatRewardCategoryForUI(rewardCategory, testGroup)

    def __onSAConfigReady(self):
        self.seniorityAwardCtrl.onUpdated -= self.__onSAConfigReady
        if self.seniorityAwardCtrl.config.rewardQuestsPrefix:
            self.handle(None)
        return

    def __onQuestsReceived(self):
        self.seniorityAwardCtrl.onQuestsReceived -= self.__onQuestsReceived
        allQuests = self.seniorityAwardCtrl.completedSeniorityAwardsQuests
        if self.__completedQuests and all((qID in allQuests for qID in self.__completedQuests)):
            self.handle(None)
        return


class PiggyBankOpenHandler(ServiceChannelHandler):
    itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, awardCtrl):
        super(PiggyBankOpenHandler, self).__init__(SYS_MESSAGE_TYPE.piggyBankSmashed.index(), awardCtrl)

    def _showAward(self, ctx):
        if ctx[1].data:
            data = ctx[1].data
            creditsEarned = data.get(CREDITS_VALUE_KEY, 0)
            goldEarned = data.get(GOLD_VALUE_KEY, 0)
            freeXPEarned = data.get(FREE_XP_VALUE_KEY, 0)
            if creditsEarned or goldEarned or freeXPEarned:
                showCurrencyReserveAwardWindow(ctx[1].data)

    def __isPremiumEnable(self):
        return self.itemsCache.items.stats.isActivePremium(PREMIUM_TYPE.PLUS)


class RenewableSubscriptionHandler(ServiceChannelHandler):
    wotPlusCtrl = dependency.descriptor(IWotPlusController)

    def __init__(self, awardCtrl):
        super(RenewableSubscriptionHandler, self).__init__(None, awardCtrl)
        self.__types = (SYS_MESSAGE_TYPE.wotPlusUnlocked.index(), SYS_MESSAGE_TYPE.wotPlusUpgrade.index())
        return

    def _needToShowAward(self, ctx):
        _, message = ctx
        return message is not None and message.type in self.__types and message.data is not None and self.wotPlusCtrl.isWotPlusVisible()

    def _showAward(self, ctx):
        _, message = ctx
        unlockedTier = message.data.get('unlockedTier', 1)
        expirationTime = message.data.get('expiryTime', 0)
        billingDays = message.data.get('billingDays', 0)
        messageType = message.type
        showRenewableSubscriptionRewardDialog(unlockedTier, expirationTime, billingDays, messageType)


class MarkByInvoiceHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(MarkByInvoiceHandler, self).__init__(SYS_MESSAGE_TYPE.invoiceReceived.index(), awardCtrl)

    def _showAward(self, ctx):
        invoiceData = ctx[1].data
        totalCount = 0
        if invoiceData.get('assetType') == INVOICE_ASSET.DATA:
            if 'data' in invoiceData:
                data = invoiceData['data']
                if 'tokens' in data:
                    tokensDict = data['tokens']
                    for tokenName, tokenData in viewitems(tokensDict):
                        if tokenName.startswith('img:'):
                            totalCount += tokenData.get('count', 0)

        if totalCount:
            self._showMessage(totalCount)

    @staticmethod
    def _showMessage(tokenCount):
        SystemMessages.pushI18nMessage(SYSTEM_MESSAGES.TOKENS_NOTIFICATION_MARK_ACQUIRED, count=tokenCount, type=SystemMessages.SM_TYPE.tokenWithMarkAcquired)


class MarkByQuestHandler(MultiTypeServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(MarkByQuestHandler, self).__init__((SYS_MESSAGE_TYPE.battleResults.index(), SYS_MESSAGE_TYPE.tokenQuests.index()), awardCtrl)

    def _showAward(self, ctx):
        _, message = ctx
        tokenCount = self.__extractCount(message)
        if tokenCount > 0:
            self.__showMessage(tokenCount)

    def __showMessage(self, tokenCount):
        SystemMessages.pushI18nMessage(SYSTEM_MESSAGES.TOKENS_NOTIFICATION_MARK_ACQUIRED, count=tokenCount, type=SystemMessages.SM_TYPE.tokenWithMarkAcquired)

    @staticmethod
    def __extractCount(message):
        totalCounts = 0
        tokensDict = message.data.get('tokens', {})
        for tokenName, tokenData in viewitems(tokensDict):
            if tokenName.startswith('img:'):
                totalCounts += tokenData.get('count', 0)

        return totalCounts


class CrewBooksQuestHandler(MultiTypeServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(CrewBooksQuestHandler, self).__init__((SYS_MESSAGE_TYPE.battleResults.index(), SYS_MESSAGE_TYPE.tokenQuests.index()), awardCtrl)
        self._qId = None
        return

    def _needToShowAward(self, ctx):

        def isCrewBook(intCD):
            itemTypeID, _, _ = vehicles_core.parseIntCompactDescr(intCD)
            return itemTypeID == ITEM_TYPE_INDICES['crewBook']

        _, message = ctx
        res = super(CrewBooksQuestHandler, self)._needToShowAward(ctx)
        if res:
            questIDs = message.data.get('completedQuestIDs', set())
            res = res and 'items' in message.data
            res = res and any((isCrewBook(intCD) for intCD in message.data['items']))
            self._qId = next(filter(lambda x: x.endswith(QUEST_AWARD_POSTFIX.CREW_BOOKS), questIDs), None)
            res = res and self._qId is not None
        return res

    def _showAward(self, ctx):
        _, message = ctx
        questData = message.data.get('detailedRewards', {}).get(self._qId, {})
        bonuses, _ = getProgressiveRewardBonuses(questData, maxAwardCount=CREW_BOOK_DISPLAYED_AWARDS_COUNT)
        if bonuses:
            showProgressiveRewardAwardWindow(bonuses, LootCongratsTypes.INIT_CONGRAT_TYPE_CREW_BOOKS, 0)
        else:
            _logger.error("Can't show empty or invalid reward!")


class CustomizationRewardHandler(MultiTypeServiceChannelHandler):
    __service = dependency.descriptor(ICustomizationService)
    __settingsCore = dependency.descriptor(ISettingsCore)
    _hangarSpace = dependency.descriptor(IHangarSpace)
    _SYS_MESSAGE_TYPES = (SYS_MESSAGE_TYPE.battleResults.index(), SYS_MESSAGE_TYPE.tokenQuests.index(), SYS_MESSAGE_TYPE.invoiceReceived.index())
    ElementInfo = namedtuple('ElementInfo', 'elemData element')

    def __init__(self, awardCtrl):
        super(CustomizationRewardHandler, self).__init__(self._SYS_MESSAGE_TYPES, awardCtrl)
        self._delayedElements = []
        self._rewardScreenInProgress = False

    def init(self):
        super(CustomizationRewardHandler, self).init()
        g_eventBus.addListener(CustomizationEvent.ON_RARITY_REWARD_SCREEN_CLOSED, self._onInterruptClosed, EVENT_BUS_SCOPE.LOBBY)

    def fini(self):
        super(CustomizationRewardHandler, self).fini()
        g_eventBus.removeListener(CustomizationEvent.ON_RARITY_REWARD_SCREEN_CLOSED, self._onInterruptClosed, EVENT_BUS_SCOPE.LOBBY)
        self._delayedElements = None
        self._hangarSpace.onSpaceCreate -= self._onSpaceCreate
        self._rewardScreenInProgress = False
        return

    @staticmethod
    def sortedMethod(elemInfo):
        _, element = elemInfo
        return (Rarity.ALL.index(element.rarity), element.userName)

    def _showAward(self, ctx):
        for elemInfo in self._getAttachments(ctx):
            if elemInfo.element.rarity in Rarity.UI_EFFECT:
                for _ in range(elemInfo.elemData['value']):
                    self._delayedElements.append(elemInfo)

        self._delayedElements.sort(key=self.sortedMethod)
        if self._hangarSpace.spaceInited:
            self._onSpaceCreate()
        else:
            self._hangarSpace.onSpaceCreate += self._onSpaceCreate

    def _onSpaceCreate(self):
        self._hangarSpace.onSpaceCreate -= self._onSpaceCreate
        self._showReward()

    @staticmethod
    def _isAllowedByQuest(questID):
        return not (isWithoutAwardListBranchQuest(questID) or isPMAdvancedOperationFinishedQuest(questID) or isChallengeQuest(questID))

    def _needToShowAward(self, ctx):
        if not super(CustomizationRewardHandler, self)._needToShowAward(ctx):
            return False
        attachments = self._getAttachments(ctx)
        return len(attachments) > 0

    def _getAttachments(self, ctx):
        messageData = ctx[1].data
        items = messageData['data'].get('customizations', []) if 'data' in messageData else []
        detailedRewards = messageData.get('detailedRewards', {})
        for questID in messageData.get('completedQuestIDs', set()):
            if questID in detailedRewards and self._isAllowedByQuest(questID):
                questDetailedRewards = detailedRewards[questID]
                if 'customizations' in questDetailedRewards:
                    items.extend(questDetailedRewards['customizations'])

        res = []
        for item in items:
            if item.get('custType', '') == 'attachment' and item.get('value', 0) > 0:
                attachment = self.__service.getItemByID(GUI_ITEM_TYPE.ATTACHMENT, item.get('id'))
                res.append(self.ElementInfo(item.copy(), attachment))

        return res

    def _showReward(self):
        if self._rewardScreenInProgress or not self._delayedElements:
            return
        isFirstEntry = not self.__settingsCore.serverSettings.getOnceOnlyHintsSetting(OnceOnlyHints.NEW_C11N_SECTION_HINT)
        if self._delayedElements:
            _, element = self._delayedElements.pop(0)
            if element.rarity in Rarity.UI_EFFECT:
                self._show(element, isFirstEntry)
                self._rewardScreenInProgress = True

    def _show(self, element, isFirstEntry):
        showCustomizationRarityAwardScreen(element, isFirstEntry)

    def _onInterruptClosed(self, *_):
        self._rewardScreenInProgress = False
        if self._delayedElements:
            self._showReward()


class RecruitHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(RecruitHandler, self).__init__(SYS_MESSAGE_TYPE.tokenQuests.index(), awardCtrl)
        self.__questTypes = [SYS_MESSAGE_TYPE.battleResults.index(),
         SYS_MESSAGE_TYPE.tokenQuests.index(),
         SYS_MESSAGE_TYPE.invoiceReceived.index(),
         SYS_MESSAGE_TYPE.converter.index()]

    def _needToShowAward(self, ctx):
        _, message = ctx
        return message is not None and message.type in self.__questTypes and message.data is not None

    def _showAward(self, ctx):
        messageData = ctx[1].data
        if 'data' in messageData:
            data = messageData['data']
        else:
            data = messageData
        tokensDict = data.get('tokens', {})
        for tokenName in tokensDict:
            recruitInfo = recruit_helper.getRecruitInfo(tokenName)
            if recruitInfo is not None:
                self._showWindow(recruitInfo.getEventName())
                return

        return

    @staticmethod
    def _showWindow(eventKey):
        event = i18n.makeString(eventKey)
        SystemMessages.pushMessage(i18n.makeString(MESSENGER.SERVICECHANNELMESSAGES_RECRUITGIFT_TEXT, event=event), SystemMessages.SM_TYPE.RecruitGift, messageData={'header': i18n.makeString(MESSENGER.SERVICECHANNELMESSAGES_RECRUITGIFT_HEADER)})


class MotiveQuestsWindowHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(MotiveQuestsWindowHandler, self).__init__(SYS_MESSAGE_TYPE.battleResults.index(), awardCtrl)

    def _showAward(self, ctx):
        data = ctx[1].data
        motiveQuests = self.eventsCache.getMotiveQuests()
        for qID in data.get('completedQuestIDs', set()):
            if qID in motiveQuests and self.isShowCongrats(motiveQuests[qID]):
                quests_events.showMotiveAward(motiveQuests[qID])


class PrestigeAwardWindowHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(PrestigeAwardWindowHandler, self).__init__(SYS_MESSAGE_TYPE.prestigeLevelChanged.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        _, message = ctx
        res = super(PrestigeAwardWindowHandler, self)._needToShowAward(ctx)
        if res:
            data = first(message.data.items())
            if not data:
                return False
            vehCD, (oldLvl, newLvl) = data
            hasPrestige = hasVehiclePrestige(vehCD)
            if not hasPrestige:
                return False
            return needShowPrestigeRewardWindow(vehCD, oldLvl, newLvl)
        return False

    def _showAward(self, ctx):
        _, message = ctx
        data = first(message.data.items())
        vehCD, (_, newLvl) = data
        showPrestigeRewardWindow(vehIntCD=vehCD, level=newLvl)


class PrestigeMilestonesAwardWindowHandler(ServiceChannelHandler):
    __service = dependency.descriptor(ICustomizationService)
    __settingsCore = dependency.descriptor(ISettingsCore)

    def __init__(self, awardCtrl):
        super(PrestigeMilestonesAwardWindowHandler, self).__init__(SYS_MESSAGE_TYPE.prestigeMilestoneReward.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        _, message = ctx
        res = super(PrestigeMilestonesAwardWindowHandler, self)._needToShowAward(ctx)
        if res:
            parsed = self.__parseMessage(message)
            if not parsed:
                return False
            vehCD, level = parsed
            return needShowPrestigeMilestonesRewardWindow(vehCD, level)
        return False

    def _showAward(self, ctx):
        _, message = ctx
        messageParsed = self.__parseMessage(message)
        rewardParsed = self.__parseReward(message)
        attachment = None
        showRarityAnimation = False
        if not messageParsed or not rewardParsed:
            return
        else:
            vehCD, level = messageParsed
            styleID, custType = rewardParsed
            if custType == GUI_ITEM_TYPE_NAMES[GUI_ITEM_TYPE.ATTACHMENT]:
                attachment = self.__service.getItemByID(GUI_ITEM_TYPE.ATTACHMENT, styleID)
                if attachment and attachment.rarity in Rarity.UI_EFFECT:
                    showRarityAnimation = True
            openRewardScreens(vehCD, level, showRarityAnimation, attachment)
            return

    @staticmethod
    def __parseMessage(message):
        reward = message.data.get('reward')
        if not reward:
            return None
        else:
            vehCD = reward.get('vehTypeCompDescr')
            level = message.data.get('level')
            return None if vehCD is None or level is None else (vehCD, level)

    @staticmethod
    def __parseReward(message):
        reward = message.data.get('reward')
        if not reward:
            return None
        else:
            styleID = reward.get('id')
            custType = reward.get('custType')
            return None if styleID is None or custType is None else (styleID, custType)


class BattleQuestsAutoWindowHandler(MultiTypeServiceChannelHandler):
    _BRANCHES_SHOW_ORDER = {personal_missions.PM_BRANCH.PERSONAL_MISSION_2: 1,
     personal_missions.PM_BRANCH.REGULAR: 2}

    def __init__(self, awardCtrl):
        super(BattleQuestsAutoWindowHandler, self).__init__(self._getSysMsgTypes(), awardCtrl)

    def _getSysMsgTypes(self):
        return (SYS_MESSAGE_TYPE.battleResults.index(), SYS_MESSAGE_TYPE.personalMissionRebalance.index())

    def _showAward(self, ctx):
        _, message = ctx
        completedQuests = {}
        allQuests = self.eventsCache.getAllQuests(includePersonalMissions=True, filterFunc=self._isAppropriate)
        completedQuestUniqueIDs = message.data.get('completedQuestIDs', set())
        for uniqueQuestID in completedQuestUniqueIDs:
            questID, ctx = self._getContext(uniqueQuestID, completedQuests, completedQuestUniqueIDs)
            if questID in allQuests:
                quest = allQuests[questID]
                if self.isShowCongrats(quest):
                    vehiclesList = message.data.get('detailedRewards', {}).get(questID, {}).get('vehicles', [])
                    vehiclesDict = vehiclesList[0] if vehiclesList else {}
                    ctx.update({'eventsCache': self.eventsCache,
                     'bonusVehicles': vehiclesDict})
                    blueprintDict = message.data.get('detailedRewards', {}).get(questID, {}).get('blueprints', {})
                    quest = _getBlueprintActualBonus(blueprintDict, quest)
                    completedQuests[questID] = (quest, ctx)

        values = sorted(completedQuests.values(), key=self.__questShowOrderKey)
        for quest, context in values:
            if not isDailyQuest(str(quest.getID())):
                self._showWindow(quest, context)

    @staticmethod
    def _showWindow(quest, context):
        quests_events.showMissionAward(quest, context)

    @staticmethod
    def _isAppropriate(quest):
        return quest.getType() in (EVENT_TYPE.BATTLE_QUEST,
         EVENT_TYPE.TOKEN_QUEST,
         EVENT_TYPE.PERSONAL_QUEST,
         EVENT_TYPE.RANKED_QUEST)

    @staticmethod
    def _getContext(uniqueQuestID, completedQuests, completedQuestUniqueIDs):
        return (uniqueQuestID, {})

    def __questShowOrderKey(self, completedQuest):
        quest, _ = completedQuest
        questId = quest.getID()
        missionsCache = personal_missions.g_cache
        if missionsCache.hasMission(questId):
            branchType = missionsCache.questByPotapovQuestID(questId).branch
            return self._BRANCHES_SHOW_ORDER.get(branchType, questId)
        return questId


class PersonalMissionAutoWindowHandler(BattleQuestsAutoWindowHandler):

    @staticmethod
    def _showWindow(quest, context):
        quests_events.showPersonalMissionAward(quest, context)

    def _needToShowAward(self, ctx):
        if not super(PersonalMissionAutoWindowHandler, self)._needToShowAward(ctx):
            return False
        else:
            _, msg = ctx
            if msg is None or not isinstance(msg.data, dict):
                return False
            potapovQuestID = msg.data.get('potapovQuestID', 0)
            if potapovQuestID:
                branch = personal_missions.g_cache.branchByMissionID(potapovQuestID)
                if branch in personal_missions.PM_BRANCH.WITHOUT_AWARD_LIST_BRANCHES:
                    return False
            return True

    @staticmethod
    def _isAppropriate(quest):
        return quest.getType() == EVENT_TYPE.PERSONAL_MISSION

    @staticmethod
    def _getContext(uniqueQuestID, completedQuests, completedQuestUniqueIDs):
        if personal_missions.g_cache.isPersonalMission(uniqueQuestID):
            pqType = personal_missions.g_cache.questByUniqueQuestID(uniqueQuestID)
            if pqType.id not in completedQuests:
                ctx = {'isMainReward': pqType.mainQuestID in completedQuestUniqueIDs,
                 'isAddReward': pqType.addQuestID in completedQuestUniqueIDs,
                 'awardListReturned': uniqueQuestID.endswith('_add_award_list')}
                return (pqType.id, ctx)
            if uniqueQuestID.endswith('_add_award_list'):
                _, ctx = completedQuests[pqType.id]
                ctx.update(awardListReturned=True)
        return (None, {})


class PersonalMissionByAwardListHandler(PersonalMissionAutoWindowHandler):

    def _getSysMsgTypes(self):
        return (SYS_MESSAGE_TYPE.potapovQuestBonus.index(),)

    def _needToShowAward(self, ctx):
        if not super(PersonalMissionByAwardListHandler, self)._needToShowAward(ctx):
            return False
        _, msg = ctx
        completedQuestUniqueIDs = msg.data.get('completedQuestIDs', set())
        for uniqueQuestID in completedQuestUniqueIDs:
            if personal_missions.g_cache.isPersonalMission(uniqueQuestID) and uniqueQuestID.endswith('_main_award_list'):
                return True

        return False

    @staticmethod
    def _getContext(uniqueQuestID, completedQuests, completedQuestUniqueIDs):
        if personal_missions.g_cache.isPersonalMission(uniqueQuestID):
            pqType = personal_missions.g_cache.questByUniqueQuestID(uniqueQuestID)
            if pqType.id not in completedQuests:
                ctx = {'isMainReward': True,
                 'isAddReward': False,
                 'isAwardListUsed': True}
                return (pqType.id, ctx)
        return (None, {})


class PersonalMissionOperationAwardHandler(BattleQuestsAutoWindowHandler):
    __CHAMPION_BADGES_IDS = CHAMPION_BADGES_BY_BRANCH.values()
    __IGNORED_OPERATIONS = list(chain.from_iterable((personal_missions.PM_BRANCH.BRANCH_TO_OPERATION_IDS[branch] for branch in personal_missions.PM_BRANCH.convertNameToType(personal_missions.PM_BRANCH.WITHOUT_AWARD_LIST_BRANCHES))))

    def __init__(self, awardCtrl):
        super(PersonalMissionOperationAwardHandler, self).__init__(awardCtrl)
        self.__postponedAwards = []
        self.__openedOperationsAwards = set()
        self.__delayedWindows = {}

    def init(self):
        super(PersonalMissionOperationAwardHandler, self).init()
        g_eventBus.addListener(PersonalMissionsEvent.ON_AWARD_SCEEN_CLOSE, self.__onAwardScreenClose, EVENT_BUS_SCOPE.LOBBY)

    def fini(self):
        super(PersonalMissionOperationAwardHandler, self).fini()
        g_eventBus.removeListener(PersonalMissionsEvent.ON_AWARD_SCEEN_CLOSE, self.__onAwardScreenClose, EVENT_BUS_SCOPE.LOBBY)
        self.__delayedWindows.clear()
        self.__postponedAwards = []
        self.__openedOperationsAwards.clear()

    def _getSysMsgTypes(self):
        return (SYS_MESSAGE_TYPE.battleResults.index(), SYS_MESSAGE_TYPE.tokenQuests.index(), SYS_MESSAGE_TYPE.personalMissionRebalance.index())

    def _needToShowAward(self, ctx):
        _, msg = ctx
        if not super(PersonalMissionOperationAwardHandler, self)._needToShowAward(ctx):
            return False
        else:
            if msg is not None and isinstance(msg.data, dict):
                completedQuestUniqueIDs = msg.data.get('completedQuestIDs', set())
                potapovQuestID = msg.data.get('potapovQuestID', 0)
                if potapovQuestID:
                    branch = personal_missions.g_cache.branchByMissionID(potapovQuestID)
                    if branch in personal_missions.PM_BRANCH.WITHOUT_AWARD_LIST_BRANCHES:
                        return False
                for uniqueQuestID in completedQuestUniqueIDs:
                    if personal_missions.g_cache.isPersonalMission(uniqueQuestID):
                        pqType = personal_missions.g_cache.questByUniqueQuestID(uniqueQuestID)
                        if pqType.isFinal:
                            self.__openedOperationsAwards.add((pqType.id, pqType.tileID))
                    for operationID, prefix in self.__getFinalTokenQuestIdsByOperationId():
                        if uniqueQuestID in self.__CHAMPION_BADGES_IDS:
                            return True
                        if uniqueQuestID.startswith(prefix):
                            isIgnoredOperation = any((uniqueQuestID.endswith(str(operationID)) for operationID in self.__IGNORED_OPERATIONS))
                            if isIgnoredOperation or uniqueQuestID.endswith(NO_AWARD_LIST_HONOR_POSTFIX):
                                return False
                            if operationID in CHAMPION_BADGE_AT_OPERATION_ID:
                                pmCache = self.eventsCache.getPersonalMissions()
                                operation = pmCache.getAllOperations()[operationID]
                                operations = pmCache.getOperationsForBranch(operation.getBranch())
                                if all((op.isFullCompleted() for op in itervalues(operations))):
                                    self.__postponedAwards.append(uniqueQuestID)
                                else:
                                    return True
                            else:
                                return True

            return False

    def _showAward(self, ctx):
        _, message = ctx
        completedQuestIDs = message.data.get('completedQuestIDs', set())
        allQuests = self.eventsCache.getHiddenQuests()
        for operationId, prefix in self.__getFinalTokenQuestIdsByOperationId():
            quests = []
            for uniqueQuestID in completedQuestIDs:
                if (uniqueQuestID.startswith(prefix) or self.__isChampionBadgeQuest(uniqueQuestID, operationId)) and uniqueQuestID in allQuests:
                    quests.append(uniqueQuestID)

            if quests:
                ctx = {'operationID': operationId,
                 'branch': getBranchByOperationId(operationId),
                 'questIds': quests + self.__postponedAwards}
                self._showWindow(None, ctx)
                self.__postponedAwards = []

        return

    def _showWindow(self, quest, context):
        opId = context['operationID']
        operations = [ data[1] for data in self.__openedOperationsAwards ]
        if opId not in operations:
            quests_events.showPersonalMissionsOperationAwardsScreen(context)
        else:
            self.__delayedWindows[opId] = context

    @staticmethod
    def __isChampionBadgeQuest(qID, operationID):
        return False if operationID not in CHAMPION_BADGE_AT_OPERATION_ID else qID == CHAMPION_BADGE_AT_OPERATION_ID[operationID]

    def __onAwardScreenClose(self, event):
        opID = event.ctx['operationID']
        eventID = event.ctx['eventID']
        if (eventID, opID) in self.__openedOperationsAwards:
            self.__openedOperationsAwards.discard((eventID, opID))
        operations = [ data[1] for data in self.__openedOperationsAwards ]
        if opID not in operations and opID in self.__delayedWindows:
            quests_events.showPersonalMissionsOperationAwardsScreen(self.__delayedWindows.pop(opID))

    def __getFinalTokenQuestIdsByOperationId(self):
        return sorted(PM_FINAL_TOKEN_QUEST_IDS_BY_OPERATION_ID.items(), key=lambda v: self._BRANCHES_SHOW_ORDER.get(getBranchByOperationId(v[0])))


class PersonalMissionOperationUnlockedHandler(BattleQuestsAutoWindowHandler):
    OPERATION_COMPLETION_IDS = {'pt_final_s1_t1': 1,
     'pt_final_s1_t2': 2,
     'pt_final_s1_t3': 3,
     'pt_final_s1_t4': 4,
     'pt_final_s2_t5': 5,
     'pt_final_s2_t6': 6,
     'pt_final_s2_t7': 7}

    def _getSysMsgTypes(self):
        return (SYS_MESSAGE_TYPE.battleResults.index(), SYS_MESSAGE_TYPE.tokenQuests.index())

    def _needToShowAward(self, ctx):
        _, msg = ctx
        if not super(PersonalMissionOperationUnlockedHandler, self)._needToShowAward(ctx):
            return False
        else:
            if msg is not None and isinstance(msg.data, dict):
                completedQuestUniqueIDs = msg.data.get('completedQuestIDs', set())
                for uniqueQuestID in completedQuestUniqueIDs:
                    if uniqueQuestID in self.OPERATION_COMPLETION_IDS:
                        return True

            return False

    def _showAward(self, ctx):
        _, message = ctx
        allQuests = self.eventsCache.getHiddenQuests()
        operations = self.eventsCache.getPersonalMissions().getAllOperations()
        context = {'eventsCache': self.eventsCache}
        completedQuestUniqueIDs = message.data.get('completedQuestIDs', set())
        for uniqueQuestID in (qID for qID in completedQuestUniqueIDs if qID in allQuests):
            for oCompletionID, oID in viewitems(self.OPERATION_COMPLETION_IDS):
                if uniqueQuestID == oCompletionID:
                    quest = allQuests[uniqueQuestID]
                    operation = operations[oID]
                    nextOperationIDs = operation.getNextOperationIDs()
                    for nextOperationID in nextOperationIDs:
                        ctx = {'nextOperationID': nextOperationID}
                        ctx.update(context)
                        self._showWindow(quest, ctx)

    @staticmethod
    def _showWindow(quest, context):
        quests_events.showOperationUnlockedAward(quest, context)


class TelecomHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(TelecomHandler, self).__init__(SYS_MESSAGE_TYPE.telecomOrderCreated.index(), awardCtrl)

    @staticmethod
    def __getVehileDesrs(data):
        return [ vehicles_core.getVehicleType(vehDesr).compactDescr for vehDesr in data['data']['vehicles'] ]

    def _showAward(self, ctx):
        data = ctx[1].data
        hasCrew = TelecomReceivedInvoiceFormatter.invoiceHasCrew(data)
        hasBrotherhood = TelecomReceivedInvoiceFormatter.invoiceHasBrotherhood(data)
        vehicleDesrs = self.__getVehileDesrs(data)
        if vehicleDesrs:
            award_events.showTelecomAward(vehicleDesrs, data['bundleID'], hasCrew, hasBrotherhood)
        else:
            _logger.error("Can't show telecom award window!")


class RankedQuestsHandler(ServiceChannelHandler):
    __rankedController = dependency.descriptor(IRankedBattlesController)

    def __init__(self, awardCtrl):
        super(RankedQuestsHandler, self).__init__(SYS_MESSAGE_TYPE.tokenQuests.index(), awardCtrl)

    def _showAward(self, ctx):
        _, message = ctx
        data = message.data.copy()
        seasonQuestIDs = []
        finalRewardsQuestIDs = []
        finalLeaderQuestIDs = []
        for questID in (h for h in data.get('completedQuestIDs', set()) if ranked_helpers.isRankedQuestID(h)):
            if ranked_helpers.isSeasonTokenQuest(questID):
                seasonQuestIDs.append(questID)
            if ranked_helpers.isFinalTokenQuest(questID):
                finalRewardsQuestIDs.append(questID)
            if ranked_helpers.isLeaderTokenQuest(questID):
                finalLeaderQuestIDs.append(questID)

        if seasonQuestIDs:
            self.__processQuests(seasonQuestIDs, data, self.__showSeasonAward)
        if finalRewardsQuestIDs:
            self.__showFinalAward(finalRewardsQuestIDs, data)
        if finalLeaderQuestIDs:
            self.__processQuests(finalLeaderQuestIDs, data, self.__showFinalLeaderAward)

    def __showSeasonAward(self, quest, data):
        seasonID, league, _ = ranked_helpers.getDataFromSeasonTokenQuestID(quest.getID())
        season = self.__rankedController.getSeason(seasonID)
        if season is not None:
            showRankedSeasonCompleteView({'quest': quest,
             'awards': data}, True)
        else:
            _logger.error('Try to show RankedBattlesSeasonCompleteView, but season is None. Params: %s %s', seasonID, league)
        return

    def __showFinalAward(self, questIDs, data):
        points = ranked_helpers.getDataFromFinalTokenQuestID(first(questIDs))
        awardType = self.__rankedController.getAwardTypeByPoints(points)
        if awardType is not None:
            if any((token.startswith(YEAR_AWARD_SELECTABLE_OPT_DEVICE_PREFIX) for token in data.get('tokens', {}).keys())):
                AccountSettings.setSettings(RANKED_CURRENT_AWARDS_BUBBLE_YEAR_REACHED, False)
                showRankedSelectableReward(data)
            else:
                showRankedYearAwardWindow(data, self.__rankedController.getYearRewardPoints(), True)
        return

    def __showFinalLeaderAward(self, _, data):
        yearPosition = AccountSettings.getSettings(RANKED_YEAR_POSITION)
        if yearPosition is not None and data:
            showRankedYearLBAwardWindow(yearPosition, data, True)
        return

    def __processQuests(self, questIDs, data, handler):
        questID = questIDs[0]
        quest = self.eventsCache.getHiddenQuests().get(questID)
        if quest:
            questData = data.get('detailedRewards', {}).get(questID, {})
            handler(quest, questData)
        if len(questIDs) > 1:
            _logger.error('There can not be 2 or more quests with the same meaning at the same time')


class SoundDeviceHandler(AwardHandler):
    soundsCtrl = dependency.descriptor(ISoundsController)
    settingsCore = dependency.descriptor(ISettingsCore)

    def start(self):
        self.handle()

    def _needToShowAward(self, ctx):
        deviceSetting = self.settingsCore.options.getSetting(SOUND.SOUND_DEVICE)
        isValid, currentDeviceID = deviceSetting.getSystemState()
        if isValid:
            return False
        lastDeviceID = AccountSettings.getFilter(SPEAKERS_DEVICE)
        return False if currentDeviceID == lastDeviceID else True

    def _showAward(self, ctx):
        DialogsInterface.showI18nConfirmDialog('soundSpeakersPresetReset', callback=self.__callback)

    def __callback(self, result):
        deviceSetting = self.settingsCore.options.getSetting(SOUND.SOUND_DEVICE)
        if result:
            deviceSetting.apply(deviceSetting.SYSTEMS.SPEAKERS)
            self.soundsCtrl.system.setUserSpeakersPresetID(SPEAKERS_CONFIG.AUTO_DETECTION)
        else:
            _, currentDeviceID = deviceSetting.getSystemState()
            AccountSettings.setFilter(SPEAKERS_DEVICE, currentDeviceID)


class ProgressiveRewardHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(ProgressiveRewardHandler, self).__init__(SYS_MESSAGE_TYPE.progressiveReward.index(), awardCtrl)

    def _showAward(self, ctx):
        _, message = ctx
        bonuses, specialRewardType = getProgressiveRewardBonuses(message.data['rewards'])
        if bonuses:
            showProgressiveRewardAwardWindow(bonuses, specialRewardType, message.data['level'])
        else:
            _logger.error("Can't show empty or invalid reward!")


class ProgressiveItemsRewardHandler(ServiceChannelHandler):
    _gui = dependency.descriptor(IGuiLoader)
    _hangarSpace = dependency.descriptor(IHangarSpace)
    _itemsCache = dependency.descriptor(IItemsCache)
    __limitedUIController = dependency.descriptor(ILimitedUIController)

    def __init__(self, awardCtrl):
        super(ProgressiveItemsRewardHandler, self).__init__(SYS_MESSAGE_TYPE.customizationProgress.index(), awardCtrl)
        self.__message = None
        return

    def fini(self):
        self._hangarSpace.onSpaceCreate -= self.__show
        super(ProgressiveItemsRewardHandler, self).fini()

    def _showAward(self, ctx):
        if BigWorld.checkUnattended():
            return
        _, self.__message = ctx
        if self._hangarSpace.spaceInited:
            self.__show()
        else:
            self._hangarSpace.onSpaceCreate += self.__show

    def __show(self):
        self._hangarSpace.onSpaceCreate -= self.__show
        if not self.__limitedUIController.isRuleCompleted(LUI_RULES.ProgressiveItemsReward):
            return
        for vehicleCD, items in iteritems(self.__message.data):
            newItemsCDs = list(items)
            isFirst = checkIsFirstProgressionDecalOnVehicle(vehicleCD, newItemsCDs)
            for itemCD, level in iteritems(items):
                showProgressiveItemsRewardWindow(itemCD, vehicleCD, level, itemCD == newItemsCDs[-1] and not isFirst)

            if isFirst:
                showProgressionRequiredStyleUnlockedWindow(vehicleCD)


class VehicleCollectorAchievementHandler(ServiceChannelHandler):
    _PATTERN = CollectorVehicleConsts.COLLECTOR_MEDAL_PREFIX

    def __init__(self, awardCtrl):
        super(VehicleCollectorAchievementHandler, self).__init__(SYS_MESSAGE_TYPE.achievementReceived.index(), awardCtrl)
        self.__nationAwards = []
        self.__isCollectionAssembled = False

    def fini(self):
        self.__clear()
        super(VehicleCollectorAchievementHandler, self).fini()

    def _needToShowAward(self, ctx):
        isNeedToShow = super(VehicleCollectorAchievementHandler, self)._needToShowAward(ctx)
        if isNeedToShow:
            self.__setAwards(ctx)
            return self.__isAwardsReceived()
        return False

    def __setAwards(self, ctx):
        _, message = ctx
        achievements = message.data.get(_POPUP_RECORDS, {})
        if not achievements:
            return
        excludedAchievementTypes = ADVANCED_ACHIEVEMENT_TYPES | {'playerBadges'}
        for achievementType, medalName in achievements:
            if achievementType in excludedAchievementTypes or not medalName.startswith(self._PATTERN):
                continue
            if len(medalName) == len(self._PATTERN):
                self.__isCollectionAssembled = True
            nation = int(medalName[len(self._PATTERN):])
            if self.__isNationCorrect(nation):
                self.__nationAwards.append(nation)

    def __isAwardsReceived(self):
        return len(self.__nationAwards) > 0 or self.__isCollectionAssembled

    def _showAward(self, ctx):
        self.__showNationalCollectorAward()
        self.__showVehicleCollectorOfEverythingAward()
        self.__clear()

    def __showNationalCollectorAward(self):
        if self.__nationAwards is None:
            return
        else:
            for nationID in self.__nationAwards:
                award_events.showVehicleCollectorAward(nationID)

            return

    def __showVehicleCollectorOfEverythingAward(self):
        if self.__isCollectionAssembled:
            award_events.showVehicleCollectorOfEverythingAward()

    def __clear(self):
        self.__nationAwards = []
        self.__isCollectionAssembled = False

    def __isNationCorrect(self, nationID):
        if nationID is None or nationID >= len(NAMES) or nationID < 0:
            _logger.error('Incorrect nationID=%s for the award window of the vehicle collector', nationID)
            return False
        else:
            return True


class BattlePassRewardHandler(ServiceChannelHandler):
    __battlePass = dependency.descriptor(IBattlePassController)
    __notificationMgr = dependency.descriptor(INotificationWindowController)

    def __init__(self, awardCtrl):
        super(BattlePassRewardHandler, self).__init__(SYS_MESSAGE_TYPE.battlePassReward.index(), awardCtrl)

    def _showAward(self, ctx):
        _, message = ctx
        rewards = message.data.get('reward') or {}
        data = message.data.get('ctx') or {}
        packageRewards = message.data.get('packageReward')
        starterPack = message.data.get('starterPack') or {}
        eventMethod = defaultEventMethod
        if 'reason' not in data:
            _logger.error('Invalid Battle Pass Reward data received! "reward" key missing!')
            return
        else:
            if data.get('reason') == BattlePassRewardReason.PURCHASE_BATTLE_PASS_MULTIPLE:
                if not rewards:
                    return
                eventMethod = multipleBattlePassPurchasedEventMethod
            for key in ('newLevel', 'prevLevel', 'chapter'):
                if key not in data:
                    _logger.error('Invalid Battle Pass Reward data received! "%s" key missing!', key)
                    return

            packageRewards = packageRewards or {}
            event = packStartEvent(rewards, data, packageRewards, starterPack, eventMethod, battlePass=self.__battlePass)
            if event is not None:
                self.__notificationMgr.append(event)
            return


class BattlePassStyleReceivedHandler(ServiceChannelHandler):
    __battlePassController = dependency.descriptor(IBattlePassController)
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, awardCtrl):
        super(BattlePassStyleReceivedHandler, self).__init__(SYS_MESSAGE_TYPE.battlePassStyleRecieved.index(), awardCtrl)
        self.__chapter = None
        return

    def fini(self):
        self.__itemsCache.onSyncCompleted -= self.__showAward
        super(BattlePassStyleReceivedHandler, self).fini()

    def _showAward(self, ctx):
        _, message = ctx
        self.__chapter = message.data.get('chapter', 0)
        _, level = getStyleInfoForChapter(self.__chapter)
        if level < 1:
            self.__itemsCache.onSyncCompleted += self.__showAward
        else:
            self.__showAward()

    def __showAward(self, *_):
        self.__itemsCache.onSyncCompleted -= self.__showAward
        _, level = getStyleInfoForChapter(self.__chapter)
        if level > 1:
            return
        data = {'chapter': self.__chapter,
         'reason': BattlePassRewardReason.STYLE_UPGRADE}
        styleToken = get3DStyleProgressToken(self.__battlePassController.getSeasonID(), self.__chapter, level)
        rewards = packToken(styleToken)
        showBattlePassAwardsWindow([rewards], data, useQueue=True)


class BattlePassBuyEmptyHandler(ServiceChannelHandler):
    __battlePass = dependency.descriptor(IBattlePassController)
    __gui = dependency.descriptor(IGuiLoader)
    __MULTIPLE_CHAPTER = 0

    def __init__(self, awardCtrl):
        super(BattlePassBuyEmptyHandler, self).__init__(SYS_MESSAGE_TYPE.battlePassBought.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        needToShow = super(BattlePassBuyEmptyHandler, self)._needToShowAward(ctx)
        if needToShow:
            _, message = ctx
            chapterID = message.data.get('chapter')
            if chapterID is None:
                return False
            if chapterID:
                minLevel, _ = self.__battlePass.getChapterLevelInterval(chapterID)
                chapterIDs = (chapterID,)
            else:
                minLevel = MIN_LEVEL
                chapterIDs = self.__battlePass.getChapterIDs()
            return all((self.__battlePass.getLevelInChapter(chapterID) < minLevel for chapterID in chapterIDs))
        else:
            return False

    def _showAward(self, ctx):
        _, message = ctx
        packageRewards = message.data.get('packageReward')
        chapterID = message.data.get('chapter')
        starterPack = message.data.get('starterPack') or {}
        if chapterID is None:
            _logger.error('chapter can not be None!')
            return
        else:
            if chapterID:
                reason = BattlePassRewardReason.PURCHASE_BATTLE_PASS
            else:
                reason = BattlePassRewardReason.PURCHASE_BATTLE_PASS_MULTIPLE
            prevLevel, _ = self.__battlePass.getChapterLevelInterval(chapterID)
            callback = partial(self.__onAwardShown, chapterID)
            data = {'prevLevel': prevLevel,
             'chapter': chapterID,
             'reason': reason,
             'callback': callback}
            showBattlePassAwardsWindow([], data, useQueue=True, packageRewards=packageRewards, starterPack=starterPack)
            return

    def __onAwardShown(self, chapterID):
        if self.__battlePass.isDisabled():
            return
        else:
            if chapterID is None:
                if self.__isBattlePassOpen() and not isPostProgressionChapter(self.__battlePass.getCurrentChapterID()):
                    chapterID = self.__battlePass.getCurrentChapterID()
                else:
                    return
            if self.__battlePass.isChapterExists(chapterID):
                showBattlePass(R.aliases.battle_pass.Progression(), chapterID)
            else:
                showBattlePass()
            return

    def __isBattlePassOpen(self):
        return self.__gui.windowsManager.getViewByLayoutID(R.views.lobby.battle_pass.MainView()) is not None


class BattlePassCapHandler(ServiceChannelHandler):
    __battlePassController = dependency.descriptor(IBattlePassController)

    def __init__(self, awardCtrl):
        super(BattlePassCapHandler, self).__init__(SYS_MESSAGE_TYPE.battlePassReachedCap.index(), awardCtrl)

    def _showAward(self, ctx):
        _, message = ctx
        for key in ('vehTypeCompDescr', 'vehiclePoints', 'bonusPoints'):
            if key not in message.data:
                _logger.error('Invalid Reached Cap data!')
                return

        showBattlePassVehicleAwardWindow(message.data)


class DynamicBonusHandler(ServiceChannelHandler):
    AVAILABLE_TAGS = ['wgcq.clan_reward', 'wgcq.player_reward']

    def __init__(self, awardCtrl):
        super(DynamicBonusHandler, self).__init__(SYS_MESSAGE_TYPE.invoiceReceived.index(), awardCtrl)

    def _showAward(self, ctx):
        invoiceData = ctx[1].data
        if invoiceData.get('assetType') in (INVOICE_ASSET.DATA, INVOICE_ASSET.PURCHASE) and 'tags' in invoiceData:
            if 'data' not in invoiceData:
                _logger.error('Invalid Reached Cap data!')
            for tag in invoiceData['tags']:
                if tag in self.AVAILABLE_TAGS:
                    showDynamicAward(tag.replace('.', '_'), invoiceData['data'])


class DedicationReward(ServiceChannelHandler):
    itemsCache = dependency.descriptor(IItemsCache)
    _hangarSpace = dependency.descriptor(IHangarSpace)

    def __init__(self, awardCtrl):
        super(DedicationReward, self).__init__(SYS_MESSAGE_TYPE.dedicationReward.index(), awardCtrl)
        self.__pending = []
        self.__locked = False

    def fini(self):
        self._hangarSpace.onSpaceCreate -= self.__onSpaceCreated
        super(DedicationReward, self).fini()

    def _showAward(self, ctx):
        _, message = ctx
        rewards = message.data.get('rewards', {})
        data = message.data.get('ctx', {})
        self.__processOrHold(([rewards], data))

    def __onSpaceCreated(self):
        self.__unlock()

    def _showDedicationReward(self, rewards, data):
        showDedicationRewardWindow(rewards, data, closeCallback=self.__unlock)

    def __processOrHold(self, args):
        if self.__locked or not self._hangarSpace.spaceInited:
            self._hangarSpace.onSpaceCreate += self.__onSpaceCreated
            self.__pending.append(args)
        else:
            self.__locked = True
            self._showDedicationReward(*args)

    def __unlock(self):
        self.__locked = False
        if self.__pending:
            self.__processOrHold(self.__pending.pop(0))


class BadgesInvoiceHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(BadgesInvoiceHandler, self).__init__(channelType=SYS_MESSAGE_TYPE.invoiceReceived.index(), awardCtrl=awardCtrl)

    def _showAward(self, ctx):
        _, message = ctx
        invoiceData = message.data.get('data', {})
        changes = invoiceData.get('dossier', {}).get(DOSSIER_TYPE.ACCOUNT, {})
        it = iteritems(changes) if isinstance(changes, dict) else changes
        for (blockName, recordName), paramsDict in it:
            if blockName == BADGES_BLOCK:
                if paramsDict['value'] > 0:
                    badgeId = int(recordName)
                    badge = self.itemsCache.items.getBadgeByID(badgeId)
                    if badge is None:
                        _logger.error('Unknown Badge. id=%s', badgeId)
                    elif badge.showCongratsView:
                        self._showWindow(badge)

        return

    @staticmethod
    def _showWindow(badge):
        showBadgeInvoiceAwardWindow(badge)


class MapboxProgressionRewardHandler(AwardHandler):
    __notificationMgr = dependency.descriptor(INotificationWindowController)
    __eventsCache = dependency.descriptor(IEventsCache)
    __mapboxCtrl = dependency.descriptor(IMapboxController)

    def init(self):
        g_messengerEvents.serviceChannel.onClientMessageReceived += self.handle

    def fini(self):
        g_messengerEvents.serviceChannel.onClientMessageReceived -= self.handle

    def _needToShowAward(self, ctx):
        _, __, settings = ctx
        return settings.messageSubtype == SCH_CLIENT_MSG_TYPE.MAPBOX_PROGRESSION_REWARD

    @wg_async.wg_async
    def _showAward(self, ctx):
        _, message, __ = ctx
        bonuses = chain.from_iterable((getServiceBonuses(name, value) for name, value in iteritems(message['savedData'].get('rewards', {}))))
        window = MapBoxAwardsViewWindow(message['savedData']['battles'], list(bonuses))
        self.__notificationMgr.append(WindowNotificationCommand(window))
        self.__eventsCache.onEventsVisited()
        yield wg_async.wg_await(self.__mapboxCtrl.forceUpdateProgressData())


class PurchaseHandler(ServiceChannelHandler):
    __purchaseCache = dependency.descriptor(IPurchaseCache)

    def __init__(self, awardCtrl):
        super(PurchaseHandler, self).__init__(SYS_MESSAGE_TYPE.invoiceReceived.index(), awardCtrl)

    def _showAward(self, ctx):
        _, message = ctx
        invoiceData = message.data
        if invoiceData.get('assetType', 0) == INVOICE_ASSET.PURCHASE:
            if self.__purchaseCache.canBeRequestedFromProduct(invoiceData):
                if 'data' not in invoiceData:
                    _logger.error('Invalid purchase invoice data!')
                    return
                self.__tryToShowAwards(invoiceData)
            else:
                _logger.debug('Data can not be requested from the product! Award window will not be shown!')

    @adisp_process
    def __tryToShowAwards(self, invoiceData):
        yield lambda callback: callback(True)
        metaData = invoiceData.get('meta', {})
        if metaData.get('type') == 'normal':
            productCode = self.__purchaseCache.getProductCode(metaData)
            if productCode:
                pD = yield self.__purchaseCache.requestPurchaseByID(productCode)
                if pD.getDisplayWays().showAwardScreen:
                    rewards, tTips = yield MultipleProductAwardRewardsMainPacker().getWholeBonusesData(invoiceData, productCode)
                    if rewards:
                        showMultiAwardWindow(rewards, tTips, productCode)
                    else:
                        _logger.info('Reward list is empty, multiple awards window will not be shown for purchase %s', productCode)
            else:
                _logger.debug('Product code is empty! Awards Window will not be shown!')


class ClanSupplyPurchaseHandler(ServiceChannelHandler):
    __purchaseCache = dependency.descriptor(IPurchaseCache)
    REGULAR_TAG = 'clansupply.map_product'
    ELITE_TAG = 'clansupply.map_product_elite'
    CLAN_SUPPLY_TAGS = (REGULAR_TAG, ELITE_TAG)

    def __init__(self, awardCtrl):
        super(ClanSupplyPurchaseHandler, self).__init__(SYS_MESSAGE_TYPE.invoiceReceived.index(), awardCtrl)

    def _showAward(self, ctx):
        _, message = ctx
        invoiceData = message.data
        for tag in invoiceData.get('tags', []):
            if tag in self.CLAN_SUPPLY_TAGS:
                self.__tryToShowAwards(invoiceData, tag == self.ELITE_TAG)

    def _needToShowAward(self, ctx):
        if not super(ClanSupplyPurchaseHandler, self)._needToShowAward(ctx):
            return False
        _, message = ctx
        invoiceData = message.data
        metaData = invoiceData.get('meta', {})
        return invoiceData.get('assetType', 0) == INVOICE_ASSET.PURCHASE and 'data' in invoiceData and 'tags' in invoiceData and metaData.get('type') == 'normal'

    @wg_async.wg_async
    def __tryToShowAwards(self, invoiceData, isElite):
        metaData = invoiceData.get('meta', {})
        productCode = self.__purchaseCache.getProductCode(metaData)
        if not productCode:
            _logger.debug('Product code is empty! Awards Window will not be shown!')
            return
        rewards = yield wg_async.await_callback(extractBonuses)(invoiceData, productCode)
        if not rewards:
            _logger.info('Reward list is empty, clan supply awards window will not be shown for purchase %s', productCode)
            return
        showClanSupplyRewardWindow(isElite, rewards)


class BattleMattersQuestsHandler(MultiTypeServiceChannelHandler):
    __battleMattersCtrl = dependency.descriptor(IBattleMattersController)
    __systemMessages = dependency.descriptor(ISystemMessages)

    def __init__(self, awardCtrl):
        super(BattleMattersQuestsHandler, self).__init__((SYS_MESSAGE_TYPE.hangarQuests.index(), SYS_MESSAGE_TYPE.tokenQuests.index(), SYS_MESSAGE_TYPE.battleResults.index()), awardCtrl)

    def _showAward(self, ctx, clientCtx=None):
        _, message = ctx
        if message.type == SYS_MESSAGE_TYPE.battleResults.index():
            self.__systemMessages.proto.serviceChannel.pushClientMessage(message, SCH_CLIENT_MSG_TYPE.BATTLE_MATTERS_BATTLE_AWARD)
        self.__battleMattersCtrl.showAwardView(message.data)

    def _needToShowAward(self, ctx):
        _, message = ctx
        if not super(BattleMattersQuestsHandler, self)._needToShowAward(ctx):
            return False
        data = message.data
        return [ qID for qID in data.get('completedQuestIDs', set()) if self.__battleMattersCtrl.isBattleMattersQuestID(qID) ]


class DailyQuestHandlerBase(MultiTypeServiceChannelHandler):
    notificationMgr = dependency.descriptor(INotificationWindowController)
    winbackController = dependency.descriptor(IWinbackController)

    def __init__(self, awardCtrl):
        handledTypes = listvalues(ARENA_BONUS_TYPE_TO_SM_TYPE_BATTLE_RESULT)
        handledTypes.append(SYS_MESSAGE_TYPE.tokenQuests.index())
        super(DailyQuestHandlerBase, self).__init__(handledTypes, awardCtrl)
        self.quests = OrderedDict()
        self.messages = []

    def fini(self):
        self.clear()
        self.eventsCache.onSyncCompleted -= self.__onEventCacheSyncCompleted
        super(DailyQuestHandlerBase, self).fini()

    def clear(self):
        self.quests.clear()
        self.messages = []

    def _needToShowAward(self, ctx):
        if ctx == (None,):
            return self.__checkQuestsData()
        else:
            _, message = ctx
            return False if not super(DailyQuestHandlerBase, self)._needToShowAward(ctx) else self.__fillCompletedQuests(message)

    def _filterQuests(self):
        raise NotImplementedError

    def _filterDailyQuests(self):
        allQuests = self.eventsCache.getAllQuests()
        unnecessaryQIDs = [ qID for qID in self.quests if isDailyQuest(qID) and not self.isShowCongrats(allQuests.get(qID)) ]
        for qID in unnecessaryQIDs:
            self.quests.pop(qID)

    def __fillCompletedQuests(self, message):
        data = message.data
        completedQuestIDs = data.get('completedQuestIDs', ())
        qIDs = [ qID for qID in completedQuestIDs if isDailyQuest(qID) or self.winbackController.isWinbackQuest(qID) ]
        if qIDs:
            self.quests.update(sorted([ (qID, data.get('detailedRewards', {}).get(qID)) for qID in qIDs ], key=lambda item: getIdxFromQuestID(item[0])))
            if message.type == SYS_MESSAGE_TYPE.battleResults.index():
                self.messages.append(message)
            return self.__checkQuestsData()
        return False

    def __checkQuestsData(self):
        allQuests = self.eventsCache.getAllQuests()
        if self.quests and all((allQuests.get(qID) for qID in self.quests)):
            self._filterQuests()
            return bool(self.quests)
        self.eventsCache.onSyncCompleted += self.__onEventCacheSyncCompleted
        return False

    def __onEventCacheSyncCompleted(self, *_):
        if not self.quests:
            self.eventsCache.onSyncCompleted -= self.__onEventCacheSyncCompleted
            return
        else:
            allQuests = self.eventsCache.getAllQuests()
            if all((qID in allQuests for qID in self.quests)):
                self.eventsCache.onSyncCompleted -= self.__onEventCacheSyncCompleted
                self.handle(None)
            return


class DailyQuestHandler(DailyQuestHandlerBase):

    def _filterQuests(self):
        if any((self.winbackController.isWinbackQuest(qID) for qID in self.quests)):
            self.clear()
        else:
            self._filterDailyQuests()

    def _showAward(self, ctx):
        for quest, questBonuses in self.quests.items():
            window = WinbackRewardWindow(ctx={'quests': [quest],
             'bonuses': questBonuses,
             'isOnlyDaily': True})
            self.notificationMgr.append(WindowNotificationCommand(window))

        self.clear()


class WinbackQuestHandler(DailyQuestHandlerBase):
    __goodiesCache = dependency.descriptor(IGoodiesCache)
    __systemMessages = dependency.descriptor(ISystemMessages)
    _MAX_COUNT_BONUSES = 4

    def _filterQuests(self):
        if any((self.winbackController.isWinbackQuest(qID) for qID in self.quests)):
            self._filterDailyQuests()
        else:
            self.clear()

    def _showAward(self, ctx):
        for message in self.messages:
            self.__systemMessages.proto.serviceChannel.pushClientMessage(message, SCH_CLIENT_MSG_TYPE.WINBACK_BATTLERESULTS_REWARD)

        quests = self.quests
        splittedBonuses = self._splitBonuses()
        splittedBonusesLength = len(splittedBonuses)
        for bonusesIndex, bonuses in enumerate(splittedBonuses):
            fromIdx, toIdx = bonusesIndex * self._MAX_COUNT_BONUSES, (bonusesIndex + 1) * self._MAX_COUNT_BONUSES
            window = WinbackRewardWindow(ctx={'quests': list(quests)[fromIdx:toIdx],
             'bonuses': bonuses,
             'isOnlyDaily': False,
             'isLastWindow': bonusesIndex == splittedBonusesLength - 1})
            self.notificationMgr.append(WindowNotificationCommand(window))

        self.clear()

    def _splitBonuses(self):
        splittedBonuses = []
        quests = self.quests
        questIDs = list(quests)
        allBonusesList = []
        dailyBonuses = {}
        for questID in questIDs:
            if isDailyQuest(questID):
                dailyBonuses = quests[questID]
            allBonusesList.extend(self._getMainBonusesList(quests[questID]))

        bonusIndex = 0
        currentBlock = {}
        countTilMax = self._MAX_COUNT_BONUSES
        while bonusIndex < len(allBonusesList):
            if countTilMax == 0:
                splittedBonuses.append(currentBlock)
                currentBlock = {}
                countTilMax = self._MAX_COUNT_BONUSES
            currentBlock = getMergedBonusesFromDicts([currentBlock] + allBonusesList[bonusIndex:bonusIndex + countTilMax])
            bonusIndex += countTilMax
            countTilMax = self._MAX_COUNT_BONUSES - self._calculateMainBonuses(currentBlock)

        if currentBlock:
            splittedBonuses.append(currentBlock)
        if dailyBonuses:
            if splittedBonuses:
                splittedBonuses[-1] = getMergedBonusesFromDicts([splittedBonuses[-1], dailyBonuses])
            else:
                splittedBonuses.append(dailyBonuses)
        return splittedBonuses

    def _getMainBonusesList(self, bonuses):
        result = []
        for bonusName, bonusData in bonuses.items():
            if bonusName == 'premium_plus':
                result.append({'premium_plus': bonuses.get('premium_plus')})
            if bonusName == 'tokens':
                result += [ {'tokens': {tokenName: bonusData.get(tokenName)}} for tokenName in bonusData.keys() if self.winbackController.isWinbackOfferToken(tokenName) ]
            if bonusName == VehiclesBonus.VEHICLES_BONUS:
                result += [ {VehiclesBonus.VEHICLES_BONUS: {vehicleCD: vehicleData}} for vehicleBlock in bonusData for vehicleCD, vehicleData in iteritems(vehicleBlock) if vehicleData.get('compensatedNumber', 0) <= 0 ]
            if bonusName == BlueprintBonusTypes.BLUEPRINTS:
                result += self._getDiscounts(bonuses)
            if bonusName == 'slots':
                result.append({bonusName: bonusData})

        return result

    def _getDiscounts(self, bonuses):
        result = []
        vehicleToResultIndex = {}
        blueprints = bonuses.get(BlueprintBonusTypes.BLUEPRINTS, {})
        for blueprintId in blueprints.keys():
            result.append({BlueprintBonusTypes.BLUEPRINTS: {blueprintId: blueprints.get(blueprintId)}})
            if getFragmentType(blueprintId) == BlueprintTypes.VEHICLE:
                vehicleToResultIndex[blueprintId] = len(result) - 1

        goodies = bonuses.get(GoodiesBonus.GOODIES, {})
        for goodyId in goodies.keys():
            goody = self.__goodiesCache.getGoodieByID(goodyId)
            if goody.variety == GOODIE_VARIETY.DISCOUNT and goody.target and goody.target.targetType == GOODIE_TARGET_TYPE.ON_BUY_VEHICLE:
                targetValue = goody.target.targetValue
                if targetValue in vehicleToResultIndex:
                    result[vehicleToResultIndex[targetValue]][GoodiesBonus.GOODIES] = {goodyId: goodies.get(goodyId)}

        return result

    def _calculateMainBonuses(self, bonuses):
        result = 0
        for bonusName, bonusData in bonuses.items():
            if bonusName == 'premium_plus':
                result += 1
            if bonusName == 'tokens':
                offerTokens = [ token for token in bonusData.keys() if self.winbackController.isWinbackOfferToken(token) ]
                result += len(offerTokens)
            if bonusName == VehiclesBonus.VEHICLES_BONUS:
                for vehicleBlock in bonusData:
                    result += len(vehicleBlock)

            if bonusName == BlueprintBonusTypes.BLUEPRINTS:
                result += len(bonusData)

        return result


class EmailConfirmationQuestHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(EmailConfirmationQuestHandler, self).__init__(SYS_MESSAGE_TYPE.tokenQuests.index(), awardCtrl)
        self.__completedQuest = None
        return

    def fini(self):
        self.__completedQuest = None
        super(EmailConfirmationQuestHandler, self).fini()
        return

    def _needToShowAward(self, ctx):
        _, message = ctx
        if not super(EmailConfirmationQuestHandler, self)._needToShowAward(ctx):
            return False
        else:
            completedQuests = message.data.get('completedQuestIDs', set())
            self.__completedQuest = next(filter(isACEmailConfirmationQuest, completedQuests), None)
            return self.__completedQuest

    def _showAward(self, ctx=None):
        _, message = ctx
        rewards = message.data.get('detailedRewards', {}).get(self.__completedQuest, {})
        showSteamEmailConfirmRewardsView(rewards)
        self.__completedQuest = None
        return


class PMAdvancedOperationAwardHandler(MultiTypeServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(PMAdvancedOperationAwardHandler, self).__init__((SYS_MESSAGE_TYPE.battleResults.index(), SYS_MESSAGE_TYPE.tokenQuests.index()), awardCtrl)

    def _showAward(self, ctx, clientCtx=None):
        _, message = ctx
        context = {'questID': None,
         'rewards': {},
         'type': REWARDS_VIEW_TYPES['operationWithHonor']}
        completedQuests = message.data.get('completedQuestIDs', set())
        context['questID'] = next(filter(isPMAdvancedOperationFinishedQuest, completedQuests), None)
        for branchName in personal_missions.PM_BRANCH.WITHOUT_AWARD_LIST_BRANCHES:
            finishedQuestID = NO_AWARD_LIST_FINISHED_QUEST % personal_missions.PM_BRANCH.PM_CAMPAIGNS_IDS[personal_missions.PM_BRANCH.NAME_TO_TYPE[branchName]]
            if finishedQuestID in completedQuests:
                context['type'] = REWARDS_VIEW_TYPES['campaignWithHonor']
                context['rewards'][finishedQuestID] = message.data.get('detailedRewards', {}).get(finishedQuestID, {})

        context['rewards'][context['questID']] = message.data.get('detailedRewards', {}).get(context['questID'], {})
        showPMAdvancedRewardsWindow(context)
        return

    def _needToShowAward(self, ctx):
        _, message = ctx
        if not super(PMAdvancedOperationAwardHandler, self)._needToShowAward(ctx):
            return False
        else:
            completedQuests = message.data.get('completedQuestIDs', set())
            quest = next(filter(isPMAdvancedOperationFinishedQuest, completedQuests), None)
            return quest


class PMAdvancedVehicleDetailHandler(MultiTypeServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(PMAdvancedVehicleDetailHandler, self).__init__((SYS_MESSAGE_TYPE.battleResults.index(), SYS_MESSAGE_TYPE.tokenQuests.index()), awardCtrl)

    def _showAward(self, ctx, clientCtx=None):
        _, message = ctx
        context = {'questID': None,
         'rewards': {},
         'type': REWARDS_VIEW_TYPES['vehicleDetail']}
        completedQuests = message.data.get('completedQuestIDs', set())
        context['questID'] = next(filter(isPMNoAwardListMilestone, completedQuests), None)
        context['rewards'][context['questID']] = message.data.get('detailedRewards', {}).get(context['questID'])
        showPMAdvancedRewardsWindow(context)
        return

    def _needToShowAward(self, ctx):
        _, message = ctx
        if not super(PMAdvancedVehicleDetailHandler, self)._needToShowAward(ctx):
            return False
        else:
            completedQuests = message.data.get('completedQuestIDs', set())
            quest = next(filter(isPMNoAwardListMilestone, completedQuests), None)
            return quest


class Collector20RewardHandler(ServiceChannelHandler):
    __guiLoader = dependency.descriptor(IGuiLoader)
    __limitedUIController = dependency.descriptor(ILimitedUIController)
    __systemMessages = dependency.descriptor(ISystemMessages)
    __ALLOWED_RECORDS = (('singleAchievements', COLLECTOR20_MEDAL_ID),) + tuple((('playerBadges', badgeId) for badgeId in COLLECTOR20_BADGE_IDS))

    def __init__(self, awardCtrl):
        super(Collector20RewardHandler, self).__init__(SYS_MESSAGE_TYPE.achievementReceived.index(), awardCtrl)
        self.__awards = {}

    def fini(self):
        self.__clear()
        super(Collector20RewardHandler, self).fini()

    def _needToShowAward(self, ctx):
        isNeedToShow = super(Collector20RewardHandler, self)._needToShowAward(ctx)
        if isNeedToShow:
            self.__setAwards(ctx)
            return bool(self.__awards)
        return False

    def _showAward(self, ctx):
        self.__systemMessages.proto.serviceChannel.pushClientMessage('', SCH_CLIENT_MSG_TYPE.COLLECTOR20_REWARD_RECEIVED, auxData=self.__awards)
        if self.__limitedUIController.isRuleCompleted(LUI_RULES.AdvancedAchievements):
            if self.__isBuyVehicleViewLoaded():
                g_eventBus.addListener(events.CloseWindowEvent.BUY_VEHICLE_VIEW_CLOSED, self.__showCollector20RewardWindow)
            else:
                self.__showCollector20RewardWindow()
        else:
            self.__clear()

    def __clear(self):
        self.__awards = {}
        g_eventBus.removeListener(events.CloseWindowEvent.BUY_VEHICLE_VIEW_CLOSED, self.__showCollector20RewardWindow)

    def __isBuyVehicleViewLoaded(self):
        return self.__guiLoader.windowsManager.getViewByLayoutID(R.views.lobby.hangar.BuyVehicleView()) is not None

    def __setAwards(self, ctx):
        _, message = ctx
        achievements = message.data.get(_POPUP_RECORDS, {})
        for key, value in iteritems(achievements):
            if key in self.__ALLOWED_RECORDS:
                self.__awards[key] = {'value': value}

    def __showCollector20RewardWindow(self, *_):
        showCollector20RewardWindow(self.__awards)
        self.__clear()


class ChallengesFailHandler(ServiceChannelHandler):
    __challenges = dependency.descriptor(IChallengesController)

    def __init__(self, awardCtrl):
        super(ChallengesFailHandler, self).__init__(SYS_MESSAGE_TYPE.challengeMissionFail.index(), awardCtrl)

    def _showAward(self, ctx):
        _, message = ctx
        completedQuest = message.data.get('completedQuestID')
        challengeID, missionID = parseChallengeQuestId(completedQuest)
        challenge = self.__challenges.getChallenge(challengeID)
        if challenge is None:
            return
        else:
            attempts = message.data.get('attemptsLeft') or 0
            if attempts == 0:
                gfTemplate = GFNotificationTemplates.CHALLENGES_FAIL_NOTIFICATION
                messageData = {'challengeName': challenge.name,
                 'challengeID': challengeID}
            else:
                messageData = {'missionID': str(missionID),
                 'attempts': attempts,
                 'challengeID': challengeID}
                gfTemplate = GFNotificationTemplates.CHALLENGES_SHIELD_USED_NOTIFICATION
            pushGFNotification(gfTemplate, data=messageData)
            return


class ChallengesWinHandler(ServiceChannelHandler):
    __challenges = dependency.descriptor(IChallengesController)

    def __init__(self, awardCtrl):
        super(ChallengesWinHandler, self).__init__(SYS_MESSAGE_TYPE.battleResults.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        _, message = ctx
        if not super(ChallengesWinHandler, self)._needToShowAward(ctx):
            return False
        completedQuests = message.data.get('completedQuestIDs', set())
        return bool(findFirst(lambda q: isChallengeQuest(q) and not q.endswith(CHALLENGES_FAIL_QUEST_POSTFIX), completedQuests))

    def _showAward(self, ctx):
        _, message = ctx
        quests = message.data.get('completedQuestIDs', set())
        completedQuest = findFirst(lambda q: isChallengeQuest(q) and not q.endswith(CHALLENGES_FAIL_QUEST_POSTFIX), quests)
        challengeID, missionIndex = parseChallengeQuestId(completedQuest)
        challenge = self.__challenges.getChallenge(challengeID)
        rewards = message.data.get('detailedRewards', {}).get(completedQuest) or {}
        if challenge is None:
            return
        else:
            if len(challenge.questsIDs) == missionIndex and challenge.getTokenID(ChallengeTokenType.WIN) in rewards.get('tokens', {}):
                if challenge.mainRewardType != ChallengeMainRewardTypes.EMPTY:
                    showChallengesAwardsWindow(challenge, rewards)
                    formatted = ChallengesAchievesFormatter.formatQuestAchieves(rewards or {}, False)
                    header = backport.text(R.strings.system_messages.challenges.challengeMissionComplete.text(), challengeName=challenge.name)
                    SystemMessages.pushMessage(text=formatted, type=SystemMessages.SM_TYPE.ChallengesKingReward, messageData={'header': header})
                else:
                    messageData = {'challenge': challenge,
                     'rewards': rewards}
                    gfTemplate = GFNotificationTemplates.CHALLENGES_CHALLENGE_COMPLETED_NOTIFICATION
                    pushGFNotification(gfTemplate, data=messageData)
            else:
                messageData = {'missionID': str(missionIndex),
                 'rewards': rewards,
                 'challenge': challenge}
                gfTemplate = GFNotificationTemplates.CHALLENGES_MISSION_COMPLETED_NOTIFICATION
                pushGFNotification(gfTemplate, data=messageData)
            return


registerAwardControllerHandlers((BattleQuestsAutoWindowHandler,
 PunishWindowHandler,
 TokenQuestsWindowHandler,
 MotiveQuestsWindowHandler,
 PersonalMissionBonusHandler,
 PersonalMissionWindowAfterBattleHandler,
 PersonalMissionAutoWindowHandler,
 PersonalMissionByAwardListHandler,
 PersonalMissionOperationAwardHandler,
 PMAdvancedOperationAwardHandler,
 PersonalMissionOperationUnlockedHandler,
 PMAdvancedVehicleDetailHandler,
 TelecomHandler,
 MarkByInvoiceHandler,
 MarkByQuestHandler,
 CrewBooksQuestHandler,
 RecruitHandler,
 SoundDeviceHandler,
 EliteWindowHandler,
 ProgressiveRewardHandler,
 PiggyBankOpenHandler,
 SeniorityAwardsWindowHandler,
 RankedQuestsHandler,
 BattlePassRewardHandler,
 BattlePassStyleReceivedHandler,
 BattlePassBuyEmptyHandler,
 BattlePassCapHandler,
 VehicleCollectorAchievementHandler,
 DynamicBonusHandler,
 ProgressiveItemsRewardHandler,
 DedicationReward,
 BadgesInvoiceHandler,
 MapboxProgressionRewardHandler,
 PurchaseHandler,
 RenewableSubscriptionHandler,
 BattleMattersQuestsHandler,
 DailyQuestHandler,
 WinbackQuestHandler,
 PrestigeAwardWindowHandler,
 PrestigeMilestonesAwardWindowHandler,
 EmailConfirmationQuestHandler,
 ClanSupplyPurchaseHandler,
 CustomizationRewardHandler,
 Collector20RewardHandler,
 ChallengesFailHandler,
 ChallengesWinHandler))
