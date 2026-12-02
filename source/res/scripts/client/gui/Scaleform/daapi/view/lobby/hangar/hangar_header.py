# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/hangar/hangar_header.py
import logging
import typing
import BigWorld
import inspect
import constants
import nations
from ExtensionsManager import g_extensionsManager
from CurrentVehicle import g_currentVehicle
from armory_yard.gui.impl.gen.view_models.views.lobby.feature.armory_yard_main_view_model import TabId
from armory_yard.skeletons.armory_yard_reroll_controller import IArmoryYardRerollController
from armory_yard_constants import State
from gui import g_guiResetters
from gui.ClientUpdateManager import g_clientUpdateManager
from gui.Scaleform.daapi.view.meta.HangarHeaderMeta import HangarHeaderMeta
from gui.Scaleform.genConsts.FUNRANDOM_ALIASES import FUNRANDOM_ALIASES
from gui.Scaleform.genConsts.HANGAR_ALIASES import HANGAR_ALIASES
from gui.Scaleform.genConsts.HANGAR_HEADER_QUESTS import HANGAR_HEADER_QUESTS
from gui.Scaleform.genConsts.TOOLTIPS_CONSTANTS import TOOLTIPS_CONSTANTS
from gui.Scaleform.locale.MENU import MENU
from gui.Scaleform.locale.RES_ICONS import RES_ICONS
from gui.Scaleform.locale.TOOLTIPS import TOOLTIPS
from gui.Scaleform.daapi.view.lobby.hangar.entry_points.gf_header_widget import GFWidgetAliases
from gui.battle_pass.battle_pass_helpers import getSupportedArenaBonusTypeFor
from gui.event_boards.listener import IEventBoardsListener
from gui.impl import backport
from gui.impl.gen import R
from gui.impl.lobby.early_access.early_access_hangar_header_helper import getFlagData
from gui.impl.lobby.early_access.early_access_window_events import showEarlyAccessQuestsView
from gui.impl.lobby.stronghold.stronghold_helpers import isStrongholdEntity
from gui.limited_ui.lui_rules_storage import LuiRules
from gui.prb_control import prb_getters
from gui.prb_control.entities.listener import IGlobalListener
from gui.prb_control.settings import FUNCTIONAL_FLAG
from gui.server_events import finders
from gui.server_events.event_items import getPM3QuestTypeByQuestID
from gui.server_events.events_constants import BATTLE_ROYALE_GROUPS_ID
from gui.server_events.events_constants import RANKED_DAILY_GROUP_ID
from gui.server_events.events_dispatcher import showPersonalMission, showMissionsElen, showMissionsMarathon, showPersonalMissionOperationsPage, showPersonalMissionsOperationsMap, showMissionsCategories, showMissionsBattlePass, showMissionsMapboxProgression
from gui.server_events.events_helpers import isRankedDaily, isDailyEpic
from gui.shared import events
from gui.shared.event_bus import EVENT_BUS_SCOPE
from gui.shared.formatters import icons
from gui.shared.personality import ServicesLocator
from gui.shared.utils.functions import makeTooltip
from helpers import dependency
from helpers import time_utils
from helpers.i18n import makeString as _ms
from helpers.time_utils import ONE_DAY
from account_helpers import AccountSettings
from account_helpers.AccountSettings import MISSIONS_PAGE
from personal_missions import PM_BRANCH
from shared_utils import first
from skeletons.connection_mgr import IConnectionManager
from skeletons.gui.battle_matters import IBattleMattersController
from skeletons.gui.event_boards_controllers import IEventBoardController
from skeletons.gui.game_control import IBattlePassController, IBootcampController, ICollectiveGoalEntryPointController, IResourceWellController, IMarathonEventsController, IFestivityController, IRankedBattlesController, IQuestsController, IBattleRoyaleController, IMapboxController, IEpicBattleMetaGameController, IFunRandomController, IComp7Controller, ILimitedUIController, IArmoryYardController, IEarlyAccessController, IVersusAIController, IWinbackController, IUniversalFlagEntryPointController, ITankAcademyController
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.server_events import IEventsCache
from skeletons.gui.shared import IItemsCache
from skeletons.tutorial import ITutorialLoader
from soft_exception import SoftException
if typing.TYPE_CHECKING:
    from typing import Optional
_logger = logging.getLogger(__name__)

class WIDGET_PM_STATE(object):
    DISABLED = 0
    BRANCH_DISABLED = 2
    OPERATION_DISABLED = 4
    MISSION_DISABLED = 8
    UNAVAILABLE = 16
    LOW_LEVEL = 32
    NO_VEHICLE = 64
    DONE = 128
    DONE_LOCKED_NEXT = DONE | UNAVAILABLE
    DONE_LOW_NEXT = DONE | NO_VEHICLE
    COMPLETED = 256
    COMPLETED_LOCKED_NEXT = COMPLETED | UNAVAILABLE
    COMPLETED_LOW_NEXT = COMPLETED | NO_VEHICLE
    AVAILABLE = 512
    IN_PROGRESS = 1024
    ON_PAUSE = 2048


class LABEL_STATE(object):
    ACTIVE = 'active'
    EMPTY = 'empty'
    INACTIVE = 'inactive'
    ALL_DONE = 'all_done'


class ActiveWidgets(object):
    LEFT = 1
    CENTER = 2
    RIGHT = 3

    def __init__(self):
        self.__widgets = {self.LEFT: '',
         self.CENTER: '',
         self.RIGHT: ''}
        super(ActiveWidgets, self).__init__()

    def update(self, position, alias):
        if position in self.__widgets:
            if self.__widgets[position] != alias:
                self.__widgets[position] = alias
                return True
        return False


QUEST_TYPE_BY_PM_BRANCH = {PM_BRANCH.REGULAR: HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_REGULAR,
 PM_BRANCH.PERSONAL_MISSION_2: HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_PM2,
 PM_BRANCH.PERSONAL_MISSION_3: HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_PM3}
HANGAR_HEADER_QUESTS_TO_PM_BRANCH = {value:key for key, value in QUEST_TYPE_BY_PM_BRANCH.iteritems()}
FLAG_BY_QUEST_TYPE = {HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_REGULAR: RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_VINOUS,
 HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_PM2: RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_RED,
 HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_PM3: RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_PM3,
 HANGAR_HEADER_QUESTS.QUEST_TYPE_COMMON: RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_BLUE,
 HANGAR_HEADER_QUESTS.QUEST_TYPE_EVENT: RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_KHACKI,
 HANGAR_HEADER_QUESTS.QUEST_TYPE_BATTLE_ROYALE: RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_EPIC_STEELHUNTER,
 HANGAR_HEADER_QUESTS.QUEST_TYPE_EARLY_ACCESS: RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_EARLY_ACCESS,
 HANGAR_HEADER_QUESTS.QUEST_TYPE_ARMORY_YARD: RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_ARMORY_YARD}
NY_FLAG_BY_QUEST_TYPE = {HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_REGULAR: RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_RED,
 HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_PM2: RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_VINOUS,
 HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_PM3: RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_PM3}
TOOLTIPS_HANGAR_HEADER_PM = {WIDGET_PM_STATE.BRANCH_DISABLED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_BRANCH_DISABLED,
 WIDGET_PM_STATE.LOW_LEVEL: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_LOWLEVEL,
 WIDGET_PM_STATE.MISSION_DISABLED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_MISSION_DISABLED,
 WIDGET_PM_STATE.AVAILABLE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_AVAILABLE,
 WIDGET_PM_STATE.COMPLETED_LOW_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_COMPLETED,
 WIDGET_PM_STATE.COMPLETED_LOCKED_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_COMPLETEDLOCKEDNEXT,
 WIDGET_PM_STATE.COMPLETED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_COMPLETED,
 WIDGET_PM_STATE.DONE_LOW_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_DONE,
 WIDGET_PM_STATE.DONE_LOCKED_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_DONELOCKEDNEXT,
 WIDGET_PM_STATE.DONE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_DONE,
 WIDGET_PM_STATE.NO_VEHICLE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_NOVEHICLE,
 WIDGET_PM_STATE.UNAVAILABLE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_BRANCH_DISABLED,
 WIDGET_PM_STATE.OPERATION_DISABLED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_OPERATION_DISABLED,
 WIDGET_PM_STATE.DISABLED: None}
TOOLTIPS_HANGAR_HEADER_PM2 = {WIDGET_PM_STATE.BRANCH_DISABLED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_BRANCH_DISABLED,
 WIDGET_PM_STATE.LOW_LEVEL: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_LOWLEVEL,
 WIDGET_PM_STATE.MISSION_DISABLED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_MISSION_DISABLED,
 WIDGET_PM_STATE.AVAILABLE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_AVAILABLE,
 WIDGET_PM_STATE.COMPLETED_LOW_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_COMPLETED,
 WIDGET_PM_STATE.COMPLETED_LOCKED_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS2_COMPLETEDLOCKEDNEXT,
 WIDGET_PM_STATE.COMPLETED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_COMPLETED,
 WIDGET_PM_STATE.DONE_LOW_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_DONE,
 WIDGET_PM_STATE.DONE_LOCKED_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS2_DONELOCKEDNEXT,
 WIDGET_PM_STATE.DONE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_DONE,
 WIDGET_PM_STATE.NO_VEHICLE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS2_NOVEHICLE,
 WIDGET_PM_STATE.UNAVAILABLE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS2_UNAVAILABLEFULL,
 WIDGET_PM_STATE.OPERATION_DISABLED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_OPERATION_DISABLED,
 WIDGET_PM_STATE.DISABLED: None}
TOOLTIPS_HANGAR_HEADER_PM3 = {WIDGET_PM_STATE.BRANCH_DISABLED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_BRANCH_DISABLED,
 WIDGET_PM_STATE.LOW_LEVEL: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_LOWLEVEL,
 WIDGET_PM_STATE.MISSION_DISABLED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_MISSION_DISABLED,
 WIDGET_PM_STATE.AVAILABLE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_AVAILABLE,
 WIDGET_PM_STATE.COMPLETED_LOW_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_COMPLETED,
 WIDGET_PM_STATE.COMPLETED_LOCKED_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_COMPLETEDLOCKEDNEXT,
 WIDGET_PM_STATE.COMPLETED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_COMPLETED,
 WIDGET_PM_STATE.DONE_LOW_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_DONE,
 WIDGET_PM_STATE.DONE_LOCKED_NEXT: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_DONELOCKEDNEXT,
 WIDGET_PM_STATE.DONE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_DONE,
 WIDGET_PM_STATE.NO_VEHICLE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS3_NOVEHICLE,
 WIDGET_PM_STATE.UNAVAILABLE: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_BRANCH_DISABLED,
 WIDGET_PM_STATE.OPERATION_DISABLED: TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_OPERATION_DISABLED,
 WIDGET_PM_STATE.DISABLED: None}
ARMORY_YARD_FLAG_BONUS_TYPES = (constants.ARENA_BONUS_TYPE.REGULAR,
 constants.ARENA_BONUS_TYPE.GLOBAL_MAP,
 constants.ARENA_BONUS_TYPE.SORTIE_2,
 constants.ARENA_BONUS_TYPE.FORT_BATTLE_2,
 constants.ARENA_BONUS_TYPE.BOB,
 constants.ARENA_BONUS_TYPE.MAPBOX,
 constants.ARENA_BONUS_TYPE.FUN_RANDOM,
 constants.ARENA_BONUS_TYPE.COMP7,
 constants.ARENA_BONUS_TYPE.RANKED)
_SCREEN_WIDTH_FOR_WRAP_GROUPS = 1300
_MONITOR_SETTINGS = ('elenSettings',
 constants.PremiumConfigs.PREM_QUESTS,
 'disabledPMOperations',
 'disabledPersonalMissions',
 'isPM3QuestEnabled')
_WIDGETS_ORDER = (HANGAR_ALIASES.TANK_ACADEMY_ENTRY_POINT, HANGAR_ALIASES.BIRTHDAY_HEADER_ENTRY_POINT, HANGAR_ALIASES.BATTLE_PASSS_ENTRY_POINT)

def _widgetAliasToHangarAlias(widgetAlias):
    return widgetAlias.registerAlias if isinstance(widgetAlias, GFWidgetAliases) else widgetAlias


def _getWidgetIndex(widgetAlias):
    alias = _widgetAliasToHangarAlias(widgetAlias)
    try:
        return _WIDGETS_ORDER.index(alias)
    except ValueError:
        pass

    return len(_WIDGETS_ORDER)


def _findPersonalMissionsState(eventsCache, vehicle, branch):
    branchState = WIDGET_PM_STATE.DISABLED
    vehicleLvl = vehicle.level
    vehicleType = vehicle.descriptor.type
    fullDone = True
    isPM3 = branch == PM_BRANCH.PERSONAL_MISSION_3
    statesQueue = (WIDGET_PM_STATE.AVAILABLE,
     WIDGET_PM_STATE.COMPLETED_LOW_NEXT,
     WIDGET_PM_STATE.COMPLETED_LOCKED_NEXT,
     WIDGET_PM_STATE.COMPLETED,
     WIDGET_PM_STATE.DONE_LOW_NEXT,
     WIDGET_PM_STATE.DONE_LOCKED_NEXT,
     WIDGET_PM_STATE.DONE,
     WIDGET_PM_STATE.NO_VEHICLE,
     WIDGET_PM_STATE.UNAVAILABLE,
     WIDGET_PM_STATE.OPERATION_DISABLED,
     WIDGET_PM_STATE.DISABLED)
    for operation in eventsCache.getPersonalMissions().getOperationsForBranch(branch).itervalues():
        operationState = WIDGET_PM_STATE.DISABLED
        if not operation.isCompleted():
            fullDone = False
        if operation.isDisabled():
            operationState |= WIDGET_PM_STATE.OPERATION_DISABLED
        elif not operation.isUnlocked():
            operationState |= WIDGET_PM_STATE.UNAVAILABLE
            continue
        quests = operation.getQuests()
        for chainID, chain in quests.iteritems():
            if not operation.getChainClassifier(chainID).matchVehicle(vehicleType):
                continue
            firstQuest = first(chain.itervalues())
            if not firstQuest.getVehMinLevel() <= vehicleLvl <= firstQuest.getVehMaxLevel():
                if isPM3:
                    continue
                else:
                    operationState |= WIDGET_PM_STATE.NO_VEHICLE
            for quest in chain.itervalues():
                if quest.isInProgress():
                    if operation.isDisabled():
                        return (WIDGET_PM_STATE.OPERATION_DISABLED, quest)
                    if quest.isDisabled():
                        return (WIDGET_PM_STATE.MISSION_DISABLED, quest)
                    if operationState & WIDGET_PM_STATE.NO_VEHICLE:
                        return (WIDGET_PM_STATE.LOW_LEVEL, quest)
                    if quest.isOnPause:
                        return (WIDGET_PM_STATE.ON_PAUSE, quest)
                    return (WIDGET_PM_STATE.IN_PROGRESS, quest)
                if operation.isDisabled() or quest.isDisabled() or operationState & WIDGET_PM_STATE.NO_VEHICLE:
                    continue
                if quest.isFullCompleted():
                    operationState |= WIDGET_PM_STATE.DONE
                if quest.isMainCompleted():
                    operationState |= WIDGET_PM_STATE.COMPLETED
                operationState |= WIDGET_PM_STATE.AVAILABLE

        branchState |= operationState

    if fullDone:
        branchState |= WIDGET_PM_STATE.COMPLETED
    for priorState in statesQueue:
        if branchState & priorState == priorState:
            return (priorState, None)

    return None


def _getPersonalMissionsIcon(vehicle, branch, active, questID=None):
    if branch == PM_BRANCH.REGULAR:
        if active:
            return RES_ICONS.vehicleTypeOutline(vehicle.type)
        return RES_ICONS.vehicleTypeInactiveOutline(vehicle.type)
    if branch == PM_BRANCH.PERSONAL_MISSION_2:
        allianceId = nations.NATION_TO_ALLIANCE_IDS_MAP[vehicle.nationID]
        alliance = nations.ALLIANCES_TAGS_ORDER[allianceId]
        if active:
            return RES_ICONS.getAlliance32x32Icon(alliance)
        return RES_ICONS.getAlliance32x32InactiveIcon(alliance)
    if branch == PM_BRANCH.PERSONAL_MISSION_3:
        questType = getPM3QuestTypeByQuestID(questID)
        if active:
            return RES_ICONS.getPM3QuestType32x32ActiveIcon(questType)
        return RES_ICONS.getPM3QuestType32x32Icon(questType)


def _getPersonalMissionsTooltip(branch, key):
    if branch == PM_BRANCH.REGULAR:
        return TOOLTIPS_HANGAR_HEADER_PM.get(key, '')
    if branch == PM_BRANCH.PERSONAL_MISSION_2:
        return TOOLTIPS_HANGAR_HEADER_PM2.get(key, '')
    return TOOLTIPS_HANGAR_HEADER_PM3.get(key, '') if branch == PM_BRANCH.PERSONAL_MISSION_3 else ''


def _getActiveQuestLabel(total, completed):
    return backport.text(R.strings.menu.hangar_header.battle_quests_label.dyn(LABEL_STATE.ACTIVE)(), total=total - completed)


def _getQuestLabel(branch, quest):
    customQuestLabels = {PM_BRANCH.PERSONAL_MISSION_3: quest.getUserName()}
    return customQuestLabels.get(branch, quest.getInternalID())


def getFlagIconAndLabel(totalCountQuests, completedQuests):
    icon = R.images.gui.maps.icons.library.outline.quests_disabled
    label = ''
    if totalCountQuests < 1:
        return (backport.image(icon()), label)
    if completedQuests != totalCountQuests:
        label = _getActiveQuestLabel(totalCountQuests, completedQuests)
    else:
        label = icons.makeImageTag(backport.image(R.images.gui.maps.icons.library.outline.quests_all_done()))
    icon = R.images.gui.maps.icons.library.outline.quests_available
    return (backport.image(icon()), label)


def widgetFunc(alias):

    def decorator(fn):

        def wrapper(self, *args, **kwargs):
            return fn(self, *args, **kwargs)

        wrapper.alias = alias
        return wrapper

    return decorator


def setHideDoneFilter():
    filterData = {'hideDone': True,
     'hideUnavailable': False}
    AccountSettings.setFilter(MISSIONS_PAGE, filterData)


class HangarHeader(HangarHeaderMeta, IGlobalListener, IEventBoardsListener):
    __slots__ = ('_currentVehicle', '__screenWidth', '__isShowPersonalMission', '__activeWidgets', '__widgets')
    _itemsCache = dependency.descriptor(IItemsCache)
    _eventsCache = dependency.descriptor(IEventsCache)
    _questController = dependency.descriptor(IQuestsController)
    _eventsController = dependency.descriptor(IEventBoardController)
    _connectionMgr = dependency.descriptor(IConnectionManager)
    _lobbyContext = dependency.descriptor(ILobbyContext)
    _marathonsCtrl = dependency.descriptor(IMarathonEventsController)
    _festivityController = dependency.descriptor(IFestivityController)
    __battlePassController = dependency.descriptor(IBattlePassController)
    __bootcampController = dependency.descriptor(IBootcampController)
    __rankedController = dependency.descriptor(IRankedBattlesController)
    __battleRoyaleController = dependency.descriptor(IBattleRoyaleController)
    __tutorialLoader = dependency.descriptor(ITutorialLoader)
    __mapboxCtrl = dependency.descriptor(IMapboxController)
    __epicController = dependency.descriptor(IEpicBattleMetaGameController)
    __resourceWell = dependency.descriptor(IResourceWellController)
    __battleMattersController = dependency.descriptor(IBattleMattersController)
    __collectiveGoalEntryPointController = dependency.descriptor(ICollectiveGoalEntryPointController)
    __universalFlagEntryPointController = dependency.descriptor(IUniversalFlagEntryPointController)
    __funRandomCtrl = dependency.descriptor(IFunRandomController)
    __comp7Controller = dependency.descriptor(IComp7Controller)
    __armoryYardCtrl = dependency.descriptor(IArmoryYardController)
    __armoryYardRerollCtrl = dependency.descriptor(IArmoryYardRerollController)
    __earlyAccessCtrl = dependency.descriptor(IEarlyAccessController)
    __limitedUIController = dependency.descriptor(ILimitedUIController)
    __tankAcademyController = dependency.descriptor(ITankAcademyController)
    __externalWidgets = {}

    def __init__(self):
        super(HangarHeader, self).__init__()
        self._currentVehicle = None
        self.__screenWidth = None
        self.__isShowPersonalMission = True
        self.__activeWidgets = None
        self.__widgets = {wrapper.alias:wrapper for _, wrapper in inspect.getmembers(self.__class__, inspect.ismethod) if getattr(wrapper, 'alias', None)}
        return

    def onQuestBtnClick(self, questType, questID):
        if questType == HANGAR_HEADER_QUESTS.QUEST_TYPE_COMMON:
            setHideDoneFilter()
            if self._festivityController.isEnabled() and g_extensionsManager.isExtensionEnabled('new_year'):
                from new_year_common.items.components.ny_constants import NEW_YEAR_QUEST_GROUP_ID
                showMissionsCategories(groupID=NEW_YEAR_QUEST_GROUP_ID)
            else:
                showMissionsCategories(missionID=questID)
        elif questType == HANGAR_HEADER_QUESTS.QUEST_GROUP_RANKED_DAILY:
            showMissionsCategories(groupID=RANKED_DAILY_GROUP_ID)
        elif questType == HANGAR_HEADER_QUESTS.QUEST_TYPE_BATTLE_PASS:
            showMissionsBattlePass()
        elif questType == HANGAR_HEADER_QUESTS.QUEST_TYPE_MAPBOX:
            showMissionsMapboxProgression()
        elif questType in QUEST_TYPE_BY_PM_BRANCH.itervalues():
            if questID:
                showPersonalMission(missionID=int(questID))
            elif questType == HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_REGULAR:
                self.__showAvailablePMOperation(PM_BRANCH.REGULAR)
            elif questType == HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_PM2:
                self.__showAvailablePMOperation(PM_BRANCH.PERSONAL_MISSION_2)
            elif questType == HANGAR_HEADER_QUESTS.QUEST_TYPE_PERSONAL_PM3:
                self.__showAvailablePMOperation(PM_BRANCH.PERSONAL_MISSION_3)
        elif questType == HANGAR_HEADER_QUESTS.QUEST_TYPE_EVENT:
            showMissionsElen(questID)
        elif HANGAR_HEADER_QUESTS.QUEST_TYPE_MARATHON in questType:
            marathonPrefix = questID or self._marathonsCtrl.getPrimaryMarathon()
            showMissionsMarathon(marathonPrefix)
        elif questType == HANGAR_HEADER_QUESTS.QUEST_TYPE_BATTLE_ROYALE:
            showMissionsCategories(groupID=BATTLE_ROYALE_GROUPS_ID)
        elif questType == HANGAR_HEADER_QUESTS.QUEST_TYPE_EARLY_ACCESS:
            showEarlyAccessQuestsView()
        elif questType == HANGAR_HEADER_QUESTS.QUEST_TYPE_ARMORY_YARD:
            rerollContext = self.__armoryYardRerollCtrl.getRerollContext()
            currentTab = TabId.QUESTS if self.__armoryYardCtrl.getState() != State.PURCHASESTAGE else TabId.PROGRESS
            self.__armoryYardCtrl.goToArmoryYard(tabId=currentTab, ctx=rerollContext)

    def onUpdateHangarFlag(self):
        self.update()

    def onPrbEntitySwitched(self):
        super(HangarHeader, self).onPrbEntitySwitched()
        self.__updateBattleMattersEntryPoint()
        self.__updateNYEntryPoint()
        self.__updateTankAcademySecondaryEntryPoint()

    def update(self, *_):
        headerVO = self._makeHeaderVO()
        self.as_setDataS(headerVO)
        self.__updateWidget()
        self.__updateResourceWellEntryPoint()
        self.__updateCollectiveGoalEntryPoint()
        self.__updateUniversalFlagEntryPoint()
        self.__updateBattleMattersEntryPoint()
        self.__updateNYEntryPoint()

    def updateRankedHeader(self, *_):
        self.__updateWidget()

    def updateBattleRoyaleHeader(self):
        self.__updateWidget()

    def getCurrentArenaBonusType(self):
        queueType = None
        isInUnit = False
        isSortie = True
        if self.prbDispatcher is not None and self.prbEntity is not None:
            state = self.prbDispatcher.getFunctionalState()
            isInUnit = state.isInUnit(state.entityTypeID)
            queueType = self.prbEntity.getQueueType()
            if queueType == constants.QUEUE_TYPE.STRONGHOLD_UNITS:
                isSortie = self.prbEntity.isSortie()
        return getSupportedArenaBonusTypeFor(queueType, isInUnit, isSortie)

    def _populate(self):
        super(HangarHeader, self)._populate()
        self._currentVehicle = g_currentVehicle
        self.__screenWidth = BigWorld.screenSize()[0]
        self.__activeWidgets = ActiveWidgets()
        self._eventsCache.onSyncCompleted += self.update
        self._eventsCache.onProgressUpdated += self.update
        self._festivityController.onStateChanged += self.update
        self.__battlePassController.onSeasonStateChanged += self.update
        self.__battleRoyaleController.onPrimeTimeStatusUpdated += self.update
        self.__rankedController.onGameModeStatusUpdated += self.update
        self.__mapboxCtrl.onPrimeTimeStatusUpdated += self.update
        self.__mapboxCtrl.addProgressionListener(self.update)
        self.__resourceWell.onEventUpdated += self.update
        self.__collectiveGoalEntryPointController.onEventUpdated += self.__updateCollectiveGoalEntryPoint
        self.__universalFlagEntryPointController.onDataUpdated += self.__updateUniversalFlagEntryPoint
        self.__battleMattersController.onStateChanged += self.__onBattleMattersStateChanged
        self.__battleMattersController.onFinish += self.__onBattleMattersStateChanged
        self.__limitedUIController.startObserve(LuiRules.BP_ENTRY, self.__updateBattlePassWidgetVisibility)
        self.__limitedUIController.startObserve(LuiRules.BATTLE_MISSIONS, self.__updateVOHeader)
        self.__limitedUIController.startObserve(LuiRules.BM_FLAG, self.__updateVisibilityBattleMatter)
        self.__limitedUIController.startObserve(LuiRules.PERSONAL_MISSIONS, self.__updateVOHeader)
        self.__limitedUIController.startObserve(LuiRules.RESOURCE_WELL, self.__updateResourceWell)
        self.__limitedUIController.startObserve(LuiRules.UNIVERSAL_FLAG_ENTRY_POINT, self.__updateUniversalFlagEntryPoint)
        self.__updateBattleMattersEntryPoint()
        self.__updateNYEntryPoint()
        self.__updateTankAcademySecondaryEntryPoint()
        self.__armoryYardCtrl.onUpdated += self.update
        self.__armoryYardCtrl.onProgressUpdated += self.update
        self.__armoryYardCtrl.onQuestsUpdated += self.update
        self.__earlyAccessCtrl.onUpdated += self.update
        self.__earlyAccessCtrl.onQuestsUpdated += self.update
        self.__tankAcademyController.onStateChanged += self.__updateWidget
        self._festivityController.onStateChanged += self.__updateNYEntryPoint
        g_clientUpdateManager.addCallbacks({'inventory.1': self.update,
         'stats.tutorialsCompleted': self.update})
        if self._eventsController:
            self._eventsController.addListener(self)
        self._marathonsCtrl.onFlagUpdateNotify += self.update
        self.addListener(events.TutorialEvent.SET_HANGAR_HEADER_ENABLED, self.__onSetHangarHeaderEnabled, scope=EVENT_BUS_SCOPE.LOBBY)
        self.addListener(events.HangarHeaderEvent.UPDATE_VO_HEADER, self.__updateVOHeader, scope=EVENT_BUS_SCOPE.LOBBY)
        self._lobbyContext.getServerSettings().onServerSettingsChange += self.__onServerSettingChanged
        g_guiResetters.add(self.__onChangeScreenResolution)
        self.startGlobalListening()

    def _dispose(self):
        g_clientUpdateManager.removeObjectCallbacks(self)
        self._marathonsCtrl.onFlagUpdateNotify -= self.update
        self.__mapboxCtrl.removeProgressionListener(self.update)
        self.__mapboxCtrl.onPrimeTimeStatusUpdated -= self.update
        self._eventsCache.onSyncCompleted -= self.update
        self._eventsCache.onProgressUpdated -= self.update
        self._festivityController.onStateChanged -= self.update
        self.__battlePassController.onSeasonStateChanged -= self.update
        self.__battleRoyaleController.onPrimeTimeStatusUpdated -= self.update
        self.__rankedController.onGameModeStatusUpdated -= self.update
        self.__resourceWell.onEventUpdated -= self.update
        self.__collectiveGoalEntryPointController.onEventUpdated -= self.__updateCollectiveGoalEntryPoint
        self.__universalFlagEntryPointController.onDataUpdated -= self.__updateUniversalFlagEntryPoint
        self.__battleMattersController.onStateChanged -= self.__onBattleMattersStateChanged
        self.__battleMattersController.onFinish -= self.__onBattleMattersStateChanged
        self.__limitedUIController.stopObserve(LuiRules.BP_ENTRY, self.__updateBattlePassWidgetVisibility)
        self.__limitedUIController.stopObserve(LuiRules.BATTLE_MISSIONS, self.__updateVOHeader)
        self.__limitedUIController.stopObserve(LuiRules.BM_FLAG, self.__updateVisibilityBattleMatter)
        self.__limitedUIController.stopObserve(LuiRules.PERSONAL_MISSIONS, self.__updateVOHeader)
        self.__limitedUIController.stopObserve(LuiRules.RESOURCE_WELL, self.__updateResourceWell)
        self.__limitedUIController.stopObserve(LuiRules.UNIVERSAL_FLAG_ENTRY_POINT, self.__updateUniversalFlagEntryPoint)
        self.__armoryYardCtrl.onUpdated -= self.update
        self.__armoryYardCtrl.onProgressUpdated -= self.update
        self.__armoryYardCtrl.onQuestsUpdated -= self.update
        self.__earlyAccessCtrl.onUpdated -= self.update
        self.__earlyAccessCtrl.onQuestsUpdated -= self.update
        self.__tankAcademyController.onStateChanged -= self.__updateWidget
        self._festivityController.onStateChanged -= self.__updateNYEntryPoint
        self._currentVehicle = None
        self.__screenWidth = None
        self.__activeWidgets = None
        self.__widgets.clear()
        self.__widgets = None
        if self._eventsController:
            self._eventsController.removeListener(self)
        self.removeListener(events.TutorialEvent.SET_HANGAR_HEADER_ENABLED, self.__onSetHangarHeaderEnabled, scope=EVENT_BUS_SCOPE.LOBBY)
        self.removeListener(events.HangarHeaderEvent.UPDATE_VO_HEADER, self.__updateVOHeader, scope=EVENT_BUS_SCOPE.LOBBY)
        self._lobbyContext.getServerSettings().onServerSettingsChange -= self.__onServerSettingChanged
        g_guiResetters.remove(self.__onChangeScreenResolution)
        self.stopGlobalListening()
        super(HangarHeader, self)._dispose()
        return

    def _makeHeaderVO(self):
        emptyHeaderVO = {'isVisible': False,
         'quests': []}
        if not self.__tutorialLoader.gui.hangarHeaderEnabled:
            return emptyHeaderVO
        versusAIController = dependency.getInstanceIfHas(IVersusAIController)
        if versusAIController and versusAIController.isVersusAIPrbActive():
            return {'isVisible': True,
             'quests': self.__getWinbackQuestsToHeaderVO()}
        elif self.__rankedController.isRankedPrbActive():
            return {'isVisible': True,
             'quests': self.__getRankedQuestsToHeaderVO()}
        elif self.__epicController.isEpicPrbActive():
            return {'isVisible': True,
             'quests': self.__getEpicQuestsToHeaderVO()}
        elif self.__funRandomCtrl.isFunRandomPrbActive():
            return {'isVisible': True,
             'quests': []}
        elif self.prbEntity is not None and self.prbEntity.getQueueType() == constants.QUEUE_TYPE.STRONGHOLD_UNITS:
            return {'isVisible': True,
             'quests': self._getCommonQuestsToHeaderVO(self._currentVehicle.item)}
        prbState = None if not self.prbDispatcher else self.prbDispatcher.getFunctionalState()
        isTraining = prbState.isInLegacy(constants.PREBATTLE_TYPE.TRAINING) if prbState is not None else False
        if isTraining:
            return {'isVisible': True,
             'quests': []}
        elif self._currentVehicle.isPresent():
            vehicle = self._currentVehicle.item
            return {'isVisible': True,
             'quests': self._getCommonQuestsToHeaderVO(vehicle),
             'isNYWidgetVisible': self.__isNYWidgetVisible(),
             'isPostNYEnabled': self._festivityController.isCreditBonusVisible(prbState)}
        else:
            return {'isVisible': True,
             'quests': []} if self.__funRandomCtrl.isFunRandomPrbActive() else emptyHeaderVO

    def _getCommonQuestsToHeaderVO(self, vehicle):
        quests = []
        if self.__battleRoyaleController.isBattleRoyaleMode():
            if not (self.__battleRoyaleController.isInPrimeTime() and self.__isShowPersonalMission):
                return []
        if self.isPersonalMissionEnabled():
            personalMissions = self.__getPersonalMissionsVO(vehicle)
            if personalMissions:
                quests.append(personalMissions)
        isBattleMissionsVisible = self.__isBattleMissionsFlagVisible()
        isEarlyAccessFlagVisible = self.__isEarlyAccessFlagVisible()
        isArmoryYardFlagVisible = self.__isArmoryYardFlagVisible()
        isNeedsToWrapFlags = self.__screenWidth <= _SCREEN_WIDTH_FOR_WRAP_GROUPS
        missionFlagsVisibility = [isBattleMissionsVisible, isEarlyAccessFlagVisible, isArmoryYardFlagVisible]
        wrapMissionsToOneFlag = sum(missionFlagsVisibility) > 1 and isNeedsToWrapFlags
        missionFlags = []
        if isEarlyAccessFlagVisible:
            eaQuestsVO = self.__getEarlyAccessQuestsVO(not wrapMissionsToOneFlag)
            if eaQuestsVO:
                if wrapMissionsToOneFlag:
                    missionFlags.extend(eaQuestsVO)
                else:
                    quests.append(eaQuestsVO)
        if isArmoryYardFlagVisible:
            ayQuestsVO = self.__getArmoryYardQuestsVO(not wrapMissionsToOneFlag)
            if ayQuestsVO:
                if wrapMissionsToOneFlag:
                    missionFlags.extend(ayQuestsVO)
                else:
                    quests.append(ayQuestsVO)
        if isBattleMissionsVisible:
            battleQuests = self.__getBattleQuestsVO(vehicle, not wrapMissionsToOneFlag)
            if battleQuests:
                if wrapMissionsToOneFlag:
                    missionFlags.extend(battleQuests)
                else:
                    quests.append(battleQuests)
        if self.__mapboxCtrl.isMapboxMode():
            mapboxProgression = self.__getMapboxProgressionVO()
            if mapboxProgression:
                quests.append(mapboxProgression)
        marathonQuests = self.__getMarathonQuestsVO(vehicle, isNeedsToWrapFlags)
        if marathonQuests:
            if isNeedsToWrapFlags:
                quests.append(marathonQuests)
            else:
                quests.extend(marathonQuests)
        if self.isElenQuestsEnabled():
            eventQuests = self.__getElenQuestsVO(vehicle)
            if eventQuests:
                quests.append(eventQuests)
        if missionFlags:
            missions = self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_GROUP_COMMON, backport.image(R.images.gui.maps.icons.library.outline.all_quests()), missionFlags)
            quests.append(missions)
        return quests

    def __isArmoryYardFlagVisible(self):
        isActiveInCurrentArenaType = self.getCurrentArenaBonusType() in ARMORY_YARD_FLAG_BONUS_TYPES
        isActiveLimitedUi = self.__limitedUIController.isRuleCompleted(LuiRules.ARMORY_YARD_ENTRY_POINT)
        isActiveAnnouncementSate = self.__armoryYardCtrl.isInAnnouncement() and isActiveInCurrentArenaType and isActiveLimitedUi
        isActivePauseSate = self.__armoryYardCtrl.isPaused and isActiveLimitedUi and not self.__armoryYardCtrl.isAllTokensReceived() and isActiveInCurrentArenaType
        return self.__armoryYardCtrl.isEnabled() and self.__armoryYardCtrl.isQuestActive() and not self.__armoryYardCtrl.isAllTokensReceived() and isActiveLimitedUi and (isActiveInCurrentArenaType or self.prbEntity is not None and self.prbEntity.getModeFlags() & FUNCTIONAL_FLAG.STRONGHOLD) or isActiveAnnouncementSate or isActivePauseSate

    def __isEarlyAccessFlagVisible(self):
        return self.__earlyAccessCtrl.isEnabled() and self.__limitedUIController.isRuleCompleted(LuiRules.EARLY_ACCESS_ENTRY_POINT) and self.__earlyAccessCtrl.isAnyQuestAvailable() and self.getCurrentArenaBonusType() in (constants.ARENA_BONUS_TYPE.REGULAR, constants.ARENA_BONUS_TYPE.EPIC_RANDOM, constants.ARENA_BONUS_TYPE.COMP7)

    def __isBattleMissionsFlagVisible(self):
        return self.__limitedUIController.isRuleCompleted(LuiRules.BATTLE_MISSIONS) or self.getCurrentArenaBonusType() not in constants.ARENA_BONUS_TYPE.RANDOM_RANGE

    def isPersonalMissionEnabled(self):
        return self._lobbyContext.getServerSettings().isPersonalMissionsEnabled() and not self.__mapboxCtrl.isMapboxMode() and not self.__comp7Controller.isComp7PrbActive() and not isStrongholdEntity(self.prbEntity) and self.__limitedUIController.isRuleCompleted(LuiRules.PERSONAL_MISSIONS)

    def isElenQuestsEnabled(self):
        return not self.__comp7Controller.isComp7PrbActive()

    def __getRankedQuestsToHeaderVO(self):
        quests = []
        isArmoryYardFlagVisible = self.__isArmoryYardFlagVisible()
        if isArmoryYardFlagVisible:
            ayQuestsVO = self.__getArmoryYardQuestsVO()
            quests.append(ayQuestsVO)
        rankedBattleQuests = self.__getRankedBattleQuestsVO()
        if rankedBattleQuests:
            quests.append(rankedBattleQuests)
        return quests

    def __getEpicQuestsToHeaderVO(self):
        quests = []
        epicBattleQuests = self.__getEpicBattleQuestsVO()
        if epicBattleQuests:
            quests.append(epicBattleQuests)
        return quests

    @widgetFunc(HANGAR_ALIASES.COMP7_WIDGET)
    def __getComp7Widget(self):
        return self.__comp7Controller.isComp7PrbActive()

    @widgetFunc(HANGAR_ALIASES.STRONGHOLD_WIDGET)
    def __getStrongholdWidget(self):
        return self.prbEntity is not None and self.prbEntity.getQueueType() == constants.QUEUE_TYPE.STRONGHOLD_UNITS

    @widgetFunc(HANGAR_ALIASES.BATTLE_PASSS_ENTRY_POINT)
    def __getBPWidget(self):
        isBPAvailable = not self.__battlePassController.isDisabled()
        isValidBattleType = self.prbDispatcher and self.prbDispatcher.getEntity() and self.__battlePassController.isValidBattleType(self.prbDispatcher.getEntity())
        isRuleCompleted = self.__limitedUIController.isRuleCompleted(LuiRules.BP_ENTRY)
        isGameModeEnabled = self.__battlePassController.isGameModeEnabled(self.getCurrentArenaBonusType())
        isVisible = isBPAvailable and isValidBattleType and not self.__bootcampController.isInBootcamp() and isRuleCompleted and isGameModeEnabled and not self._festivityController.isEnabled()
        return isVisible

    @widgetFunc(HANGAR_ALIASES.RANKED_WIDGET)
    def __getRBWidget(self):
        return self.__rankedController.isRankedPrbActive()

    @widgetFunc(FUNRANDOM_ALIASES.FUN_RANDOM_HANGAR_WIDGET)
    def __getFunRandomWidget(self):
        return self.__funRandomCtrl.isFunRandomPrbActive()

    @widgetFunc(HANGAR_ALIASES.BATTLE_ROYALE_ENTRY_POINT)
    def __getBattleRoyaleWidgetAlias(self):
        return self.__battleRoyaleController.isGeneralHangarEntryPoint() and self.__battleRoyaleController.isBattleRoyaleMode() and self.__battleRoyaleController.isEnabled()

    @widgetFunc(HANGAR_ALIASES.BATTLE_ROYALE_TOURNAMENT)
    def __getBattleRoyaleTournamentWidgetAlias(self):
        return not self.__battleRoyaleController.isGeneralHangarEntryPoint()

    @widgetFunc(HANGAR_ALIASES.EPIC_WIDGET)
    def __getEpicWidget(self):
        return self.__epicController.isEnabled() and self.__epicController.isEpicPrbActive()

    def __updateWidget(self):
        alias = self.__getWidgetAlias()
        self.__updateBattlePassSmallWidget()
        if not self.__activeWidgets.update(ActiveWidgets.CENTER, alias):
            return
        self.__addEntryPoint(alias)
        if alias == HANGAR_ALIASES.BATTLE_ROYALE_ENTRY_POINT:
            self.__updateVisibilityPersonalMission(True)
        elif alias == HANGAR_ALIASES.BATTLE_ROYALE_TOURNAMENT:
            self.__updateVisibilityPersonalMission(False)
        elif alias == HANGAR_ALIASES.TANK_ACADEMY_ENTRY_POINT:
            self.__updateTankAcademySecondaryEntryPoint()

    def __addEntryPoint(self, alias):
        if self.__isNYWidgetVisible():
            alias = ''
        registerAlias = None
        if isinstance(alias, GFWidgetAliases):
            registerAlias = alias.registerAlias
            alias = alias.flashLinkage
        self.as_addEntryPointS(alias, registerAlias)
        return

    def __getWidgetAlias(self):
        enabledWidgetAliases = []
        for alias, widgetGetter in self.__widgets.iteritems():
            if widgetGetter(self):
                enabledWidgetAliases.append(alias)

        for alias, widgetGetter in self.__externalWidgets.iteritems():
            if widgetGetter(self):
                enabledWidgetAliases.append(alias)

        enabledWidgetAliases.sort(key=_getWidgetIndex)
        return first(enabledWidgetAliases) if enabledWidgetAliases else ''

    def __updateBattlePassWidgetVisibility(self, *_):
        self.__updateWidget()

    def __showAvailablePMOperation(self, branch):
        for operationID in finders.BRANCH_TO_OPERATION_IDS[branch]:
            operation = self._eventsCache.getPersonalMissions().getAllOperations()[operationID]
            result, _ = operation.isAvailable()
            if result:
                showPersonalMissionOperationsPage(branch, operationID)
                return

        showPersonalMissionsOperationsMap(branch)

    def __onChangeScreenResolution(self):
        self.__screenWidth = BigWorld.screenSize()[0]
        self.update()

    def __onBattleMattersStateChanged(self):
        self.__updateBattleMattersEntryPoint()

    def __getDisabledPersonalMissionsVO(self, modeName):
        result = []
        strPath = R.strings.tooltips.hangar.header.personalMissions.unavailable
        for branch in reversed(PM_BRANCH.ACTIVE_BRANCHES):
            questType = QUEST_TYPE_BY_PM_BRANCH[branch]
            result.append(self._headerQuestFormatterVo(enable=False, icon='', label=_ms(MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.EMPTY)), questType=questType, tooltip=makeTooltip(header=backport.text(strPath.header()), body=backport.text(strPath.body(), modeName=backport.text(strPath.mode.dyn(modeName)())))))

        return self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_GROUP_PERSONAL, RES_ICONS.MAPS_ICONS_QUESTS_HEADERFLAGICONS_PERSONAL, result, isRightSide=True)

    def __getPersonalMissionsVO(self, vehicle):
        result = []
        states = []
        if vehicle.isOnlyForBattleRoyaleBattles:
            return []
        else:
            isRightSide = True
            for branch in reversed(PM_BRANCH.ACTIVE_BRANCHES):
                questType = QUEST_TYPE_BY_PM_BRANCH[branch]
                flag = NY_FLAG_BY_QUEST_TYPE[questType] if not isRightSide else None
                if not self._lobbyContext.getServerSettings().isPersonalMissionsEnabled(branch):
                    result.append(self._headerQuestFormatterVo(False, _getPersonalMissionsIcon(vehicle, branch, False), _ms(MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.EMPTY)), questType, tooltip=_getPersonalMissionsTooltip(branch, WIDGET_PM_STATE.BRANCH_DISABLED), flag=flag))
                    states.append(WIDGET_PM_STATE.BRANCH_DISABLED)
                pmState, quest = _findPersonalMissionsState(self._eventsCache, vehicle, branch)
                states.append(pmState)
                enable = True
                personalMissionID = ''
                isTooltipWulf = False
                isPM3 = branch == PM_BRANCH.PERSONAL_MISSION_3
                if pmState == WIDGET_PM_STATE.IN_PROGRESS:
                    personalMissionID = quest.getID()
                    icon = _getPersonalMissionsIcon(vehicle, branch, True, personalMissionID)
                    label = _ms(MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.ACTIVE), current=_getQuestLabel(branch, quest))
                    tooltip = TOOLTIPS_CONSTANTS.PERSONAL_QUESTS_PREVIEW
                elif pmState == WIDGET_PM_STATE.ON_PAUSE:
                    personalMissionID = quest.getID()
                    icon = _getPersonalMissionsIcon(vehicle, branch, True, personalMissionID)
                    label = _ms(MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.ALL_DONE), icon=icons.makeImageTag(RES_ICONS.MAPS_ICONS_LIBRARY_OUTLINE_QUESTS_ON_PAUSE))
                    tooltip = TOOLTIPS_CONSTANTS.PERSONAL_QUESTS_PREVIEW
                elif pmState == WIDGET_PM_STATE.AVAILABLE:
                    icon = RES_ICONS.MAPS_ICONS_LIBRARY_OUTLINE_PLUS
                    label = MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.EMPTY)
                    tooltip = _getPersonalMissionsTooltip(branch, WIDGET_PM_STATE.AVAILABLE)
                elif pmState == WIDGET_PM_STATE.COMPLETED:
                    icon = _getPersonalMissionsIcon(vehicle, branch, True)
                    label = _ms(MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.ALL_DONE), icon=icons.makeImageTag(RES_ICONS.MAPS_ICONS_LIBRARY_OUTLINE_QUESTS_ALL_DONE))
                    tooltip = _getPersonalMissionsTooltip(branch, WIDGET_PM_STATE.COMPLETED)
                elif pmState == WIDGET_PM_STATE.COMPLETED_LOW_NEXT:
                    icon = _getPersonalMissionsIcon(vehicle, branch, True)
                    label = _ms(MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.ALL_DONE), icon=icons.makeImageTag(RES_ICONS.MAPS_ICONS_LIBRARY_OUTLINE_QUESTS_ALL_DONE))
                    tooltip = _getPersonalMissionsTooltip(branch, WIDGET_PM_STATE.COMPLETED_LOW_NEXT)
                elif pmState == WIDGET_PM_STATE.COMPLETED_LOCKED_NEXT:
                    icon = _getPersonalMissionsIcon(vehicle, branch, True)
                    label = _ms(MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.ALL_DONE), icon=icons.makeImageTag(RES_ICONS.MAPS_ICONS_LIBRARY_OUTLINE_QUESTS_ALL_DONE))
                    tooltip = _getPersonalMissionsTooltip(branch, WIDGET_PM_STATE.COMPLETED_LOCKED_NEXT)
                elif pmState == WIDGET_PM_STATE.DONE:
                    icon = _getPersonalMissionsIcon(vehicle, branch, True)
                    label = _ms(MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.ALL_DONE), icon=icons.makeImageTag(RES_ICONS.MAPS_ICONS_LIBRARY_OUTLINE_QUESTS_ALL_DONE))
                    tooltip = _getPersonalMissionsTooltip(branch, WIDGET_PM_STATE.DONE)
                elif pmState == WIDGET_PM_STATE.DONE_LOW_NEXT:
                    icon = _getPersonalMissionsIcon(vehicle, branch, True)
                    label = _ms(MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.ALL_DONE), icon=icons.makeImageTag(RES_ICONS.MAPS_ICONS_LIBRARY_OUTLINE_QUESTS_ALL_DONE))
                    tooltip = _getPersonalMissionsTooltip(branch, WIDGET_PM_STATE.DONE_LOW_NEXT)
                elif pmState == WIDGET_PM_STATE.DONE_LOCKED_NEXT:
                    icon = _getPersonalMissionsIcon(vehicle, branch, True)
                    label = _ms(MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.ALL_DONE), icon=icons.makeImageTag(RES_ICONS.MAPS_ICONS_LIBRARY_OUTLINE_QUESTS_ALL_DONE))
                    tooltip = _getPersonalMissionsTooltip(branch, WIDGET_PM_STATE.DONE_LOCKED_NEXT)
                    enable = False
                else:
                    icon = _getPersonalMissionsIcon(vehicle, branch, False, quest.getID() if quest else None)
                    label = MENU.hangarHeaderPersonalMissionsLabel(LABEL_STATE.INACTIVE)
                    tooltip = _getPersonalMissionsTooltip(branch, pmState)
                    enable = False
                if isPM3 and pmState in (WIDGET_PM_STATE.IN_PROGRESS, WIDGET_PM_STATE.ON_PAUSE):
                    isTooltipWulf = True
                    tooltip = TOOLTIPS_CONSTANTS.PM3_QUEST_CARD_TOOLTIP
                isTooltipSpecial = bool((pmState & WIDGET_PM_STATE.IN_PROGRESS or pmState & WIDGET_PM_STATE.ON_PAUSE) and not isPM3)
                result.append(self._headerQuestFormatterVo(enable, icon, label, questType, questID=personalMissionID, tooltip=tooltip, isTooltipSpecial=isTooltipSpecial, isTooltipWulf=isTooltipWulf))

            if all([ st == WIDGET_PM_STATE.DONE for st in states ]):
                for vo in result:
                    vo['tooltip'] = TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_DONEALL

            elif all([ st == WIDGET_PM_STATE.NO_VEHICLE for st in states ]):
                for vo in result:
                    vo['tooltip'] = TOOLTIPS.HANGAR_HEADER_PERSONALMISSIONS_DISABLEDALL

            result = sorted(result, key=lambda quest: quest['enable'], reverse=True)
            return self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_GROUP_PERSONAL, RES_ICONS.MAPS_ICONS_QUESTS_HEADERFLAGICONS_PERSONAL, result, self.__isPersonalMissionsOnRight())

    def __isPersonalMissionsOnRight(self):
        return not (self.__isSecondaryBattlePassEntryPointAvaliable() and (self.__isTankAcademyEntryPointVisible() or self.__isBirthdayEntryPointVisible()) or self.__isTankAcademySecondaryEntryPointAvailable())

    def __onServerSettingChanged(self, diff):
        for key in _MONITOR_SETTINGS:
            if key in diff:
                self.update()
                break

    def __getMapboxProgressionVO(self):
        data = self.__mapboxCtrl.getProgressionData()
        if data is not None and self.__mapboxCtrl.isActive():
            completed = data.totalBattles
            if completed is None:
                _logger.error('battles played is None')
                return
            total = max(data.rewards)
            if completed < total:
                label = _ms(MENU.hangarHeaderMapboxProgressionLabel(LABEL_STATE.ACTIVE), total=completed)
            else:
                label = icons.makeImageTag(RES_ICONS.MAPS_ICONS_MISSIONS_ICONS_CHECK_GREEN_XS)
            progressionIcon = backport.image(R.images.gui.maps.icons.quests.headerFlagIcons.mapbox())
            flag = backport.image(R.images.gui.maps.icons.library.hangarFlag.flag_green())
        else:
            flag = backport.image(R.images.gui.maps.icons.library.hangarFlag.flag_gray())
            progressionIcon = backport.image(R.images.gui.maps.icons.quests.headerFlagIcons.mapbox_disabled())
            label = ''
        quests = [self._headerQuestFormatterVo(data is not None, progressionIcon, label, HANGAR_HEADER_QUESTS.QUEST_TYPE_MAPBOX, flag=flag, tooltip=TOOLTIPS_CONSTANTS.MAPBOX_PROGRESSION_PREVIEW, isTooltipSpecial=True)]
        return self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_GROUP_PERSONAL, '', quests)

    def __getBattleQuestsVO(self, vehicle, wrap=True):
        quests = self._questController.getCurrentModeQuestsForVehicle(vehicle)
        if self.__comp7Controller.isComp7PrbActive():
            quests = [ quest for quest in quests if quest.hasBonusType(constants.ARENA_BONUS_TYPE.COMP7) ]
        totalCount = len(quests)
        completedQuests = len([ q for q in quests if q.isCompleted() ])
        festivityFlagData = self._festivityController.getHangarQuestsFlagData()
        commonQuestsIcon, label = getFlagIconAndLabel(totalCount, completedQuests)
        if totalCount > 0:
            commonQuestsIcon = festivityFlagData.icon or commonQuestsIcon
        else:
            commonQuestsIcon = festivityFlagData.iconDisabled or commonQuestsIcon
        if self.__battleRoyaleController.isBattleRoyaleMode() and totalCount > 0:
            questType = HANGAR_HEADER_QUESTS.QUEST_TYPE_BATTLE_ROYALE
            label = self.__getBattleRoyaleLableForQuestsTooltip(totalCount, completedQuests)
        else:
            questType = HANGAR_HEADER_QUESTS.QUEST_TYPE_COMMON
        quests = [self._headerQuestFormatterVo(totalCount > 0, commonQuestsIcon, label, questType, flag=festivityFlagData.flagBackground, tooltip=TOOLTIPS_CONSTANTS.QUESTS_PREVIEW, isTooltipSpecial=True)]
        return self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_GROUP_COMMON, '', quests) if wrap else quests

    def __getEarlyAccessQuestsVO(self, wrap=True):
        isEnabled, label, mainIcon, stateIcon, tooltip = getFlagData()
        quests = [self._headerQuestFormatterVo(isEnabled, mainIcon, label, HANGAR_HEADER_QUESTS.QUEST_TYPE_EARLY_ACCESS, tooltip=tooltip, stateIcon=stateIcon, isTooltipWulf=True)]
        return self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_TYPE_EARLY_ACCESS, '', quests) if wrap else quests

    def __getArmoryYardQuestsVO(self, wrap=True):
        enabled, flagDisabled, stateIcon, mainIcon, tooltip, label, isWolf = self.__armoryYardCtrl.getHangarFlagData()
        quests = [self._headerQuestFormatterVo(enabled, mainIcon, label, questType=HANGAR_HEADER_QUESTS.QUEST_TYPE_ARMORY_YARD, tooltip=tooltip, flagDisabled=flagDisabled, stateIcon=stateIcon, isTooltipWulf=isWolf)]
        return self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_TYPE_ARMORY_YARD, '', quests) if wrap else quests

    def __getBattleRoyaleLableForQuestsTooltip(self, totalCount, completedQuests):
        libraryIcons = R.images.gui.maps.icons.library
        if completedQuests != totalCount:
            label = _getActiveQuestLabel(totalCount, completedQuests)
        else:
            currentCycleEndTime, _ = self.__battleRoyaleController.getCurrentCycleInfo()
            cycleTimeLeft = currentCycleEndTime - time_utils.getCurrentLocalServerTimestamp()
            if cycleTimeLeft < ONE_DAY or not self.__battleRoyaleController.isDailyQuestsRefreshAvailable():
                label = icons.makeImageTag(backport.image(libraryIcons.ConfirmIcon_1()))
            else:
                label = icons.makeImageTag(backport.image(libraryIcons.time_icon()))
        return label

    def __getRankedBattleQuestsVO(self):
        quests = self._eventsCache.getActiveQuests(lambda q: isRankedDaily(q.getID()))
        label = ''
        totalCount = len(quests)
        completedQuests = len([ q for q in quests.itervalues() if q.isCompleted() ])
        commonQuestsIcon = R.images.gui.maps.icons.library.outline.quests_disabled()
        if totalCount > 0:
            commonQuestsIcon = R.images.gui.maps.icons.library.outline.quests_available()
            diff = totalCount - completedQuests
            isLeagues = self.__rankedController.isAccountMastered()
            isAnyPrimeNow = self.__rankedController.hasAvailablePrimeTimeServers()
            isAnyPrimeLeftTotal = self.__rankedController.hasPrimeTimesTotalLeft()
            isAnyPrimeLeftNextDay = self.__rankedController.hasPrimeTimesNextDayLeft()
            if not isAnyPrimeLeftTotal or not isLeagues:
                label = icons.makeImageTag(backport.image(R.images.gui.maps.icons.library.CancelIcon_1()))
            elif diff > 0:
                if isAnyPrimeNow:
                    label = backport.text(R.strings.menu.hangar_header.battle_quests_label.active(), total=diff)
                else:
                    label = icons.makeImageTag(backport.image(R.images.gui.maps.icons.library.CancelIcon_1()))
            elif not isAnyPrimeLeftNextDay:
                label = icons.makeImageTag(backport.image(R.images.gui.maps.icons.library.ConfirmIcon_1()))
            else:
                label = icons.makeImageTag(backport.image(R.images.gui.maps.icons.library.time_icon()))
        questsVo = [self._headerQuestFormatterVo(totalCount > 0, backport.image(commonQuestsIcon), label, HANGAR_HEADER_QUESTS.QUEST_GROUP_RANKED_DAILY, flag=backport.image(R.images.gui.maps.icons.library.hangarFlag.flag_ranked()), tooltip=TOOLTIPS_CONSTANTS.RANKED_QUESTS_PREVIEW, isTooltipSpecial=True)]
        return self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_GROUP_RANKED_DAILY, '', questsVo)

    def __getMarathonQuestsVO(self, vehicle, isGroupped=False):
        marathons = self._marathonsCtrl.getMarathons()
        if marathons:
            result = []
            for index, marathonEvent in enumerate(marathons):
                flagVO = marathonEvent.getMarathonFlagState(vehicle)
                if flagVO['visible']:
                    quest = self._headerQuestFormatterVo(flagVO['enable'], flagVO['flagHeaderIcon'], '', ''.join((HANGAR_HEADER_QUESTS.QUEST_TYPE_MARATHON, str(index))), flag=flagVO['flagMain'], stateIcon=flagVO['flagStateIcon'], questID=marathonEvent.prefix, tooltip=flagVO['tooltip'], isTooltipSpecial=flagVO['enable'])
                    if not isGroupped:
                        wrappedGroup = self._wrapQuestGroup(''.join((HANGAR_HEADER_QUESTS.QUEST_GROUP_MARATHON, str(index))), '', [quest])
                    result.append(quest if isGroupped else wrappedGroup)

            if result:
                if isGroupped:
                    return self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_GROUP_MARATHON, RES_ICONS.MAPS_ICONS_QUESTS_HEADERFLAGICONS_MARATHONS, result)
                return result
        return None

    def __getEpicBattleQuestsVO(self):
        if not self.__epicController.isEnabled() or not self.__limitedUIController.isRuleCompleted(LuiRules.BATTLE_MISSIONS):
            return None
        else:
            quests = [ q for q in self._questController.getQuestForVehicle(g_currentVehicle.item) if isDailyEpic(q.getGroupID()) ]
            totalCount = len(quests)
            completedQuests = len([ q for q in quests if q.isCompleted() ])
            libraryIcons = R.images.gui.maps.icons.library
            commonQuestsIcon = libraryIcons.outline.quests_available()
            if not totalCount:
                commonQuestsIcon = libraryIcons.outline.quests_disabled()
                label = ''
            elif not self.__epicController.isDailyQuestsUnlocked():
                label = icons.makeImageTag(backport.image(libraryIcons.CancelIcon_1()))
            elif completedQuests != totalCount:
                label = _getActiveQuestLabel(totalCount, completedQuests)
            else:
                currentCycleEndTime, _ = self.__epicController.getCurrentCycleInfo()
                cycleTimeLeft = currentCycleEndTime - time_utils.getCurrentLocalServerTimestamp()
                if cycleTimeLeft < ONE_DAY or not self.__epicController.isDailyQuestsRefreshAvailable():
                    label = icons.makeImageTag(backport.image(libraryIcons.ConfirmIcon_1()))
                else:
                    label = icons.makeImageTag(backport.image(libraryIcons.time_icon()))
            quests = [self._headerQuestFormatterVo(totalCount > 0, backport.image(commonQuestsIcon), label, HANGAR_HEADER_QUESTS.QUEST_TYPE_COMMON, flag=backport.image(R.images.gui.maps.icons.library.hangarFlag.flag_epic()), tooltip=TOOLTIPS_CONSTANTS.EPIC_QUESTS_PREVIEW, isTooltipSpecial=True)]
            return self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_GROUP_COMMON, '', quests)

    def __getElenQuestsVO(self, vehicle):
        eventsData = self._eventsController.getEventsSettingsData()
        hangarFlagData = self._eventsController.getHangarFlagData()
        isElenEnabled = ServicesLocator.lobbyContext.getServerSettings().isElenEnabled()
        dataError = eventsData is None or hangarFlagData is None
        if dataError or not isElenEnabled or not eventsData.hasActiveEvents() or hangarFlagData.isSpecialAccount():
            return
        else:
            isRegistered = False
            currentEvent = eventsData.getEventForVehicle(vehicle.intCD)
            if currentEvent is not None and currentEvent.isStarted() and not currentEvent.isFinished():
                eventId = currentEvent.getEventID()
                isRegistered = hangarFlagData.isRegistered(eventId)
                hasAnotherActiveEvents = eventsData.hasAnotherActiveEvents(eventId)
                regIsFinished = currentEvent.isRegistrationFinished()
                notValidEvent = regIsFinished and not isRegistered or hangarFlagData.wasCanceled(eventId)
                if notValidEvent and not hasAnotherActiveEvents:
                    return
                if notValidEvent and hasAnotherActiveEvents:
                    enable = False
                else:
                    enable = True
            else:
                if not eventsData.hasActiveEventsByState(hangarFlagData.getHangarFlags()):
                    return
                eventId = None
                enable = False
            if enable:
                eventQuestsTooltip = TOOLTIPS_CONSTANTS.EVENT_QUESTS_PREVIEW
                eventQuestsTooltipIsSpecial = True
                battleType = currentEvent.getBattleType()
                wrongBattleType = self.prbEntity.getEntityType() != battleType
                inSquadState = False
                if self.prbDispatcher is not None:
                    inSquadState = self.prbDispatcher.getFunctionalState().isInUnit(constants.PREBATTLE_TYPE.SQUAD)
                    if inSquadState:
                        unit = prb_getters.getUnit(safe=True)
                        if len(unit.getMembers()) == 1:
                            inSquadState = False
                wrongSquadState = inSquadState and not currentEvent.getIsSquadAllowed()
                noserver = not currentEvent.isAvailableServer(self._connectionMgr.peripheryID)
                hasWarning = wrongBattleType or noserver or wrongSquadState
                registrationWillExpiredSoon = currentEvent.isRegistrationFinishSoon()
                endSoonWarning = currentEvent.isEndSoon() and not hasWarning and isRegistered
                if registrationWillExpiredSoon and not isRegistered or endSoonWarning:
                    eventQuestsLabel = icons.makeImageTag(RES_ICONS.MAPS_ICONS_EVENTBOARDS_FLAGICONS_TIME_ICON)
                elif hasWarning and isRegistered:
                    eventQuestsLabel = icons.makeImageTag(RES_ICONS.MAPS_ICONS_EVENTBOARDS_FLAGICONS_ALERT_ICON)
                else:
                    eventQuestsLabel = icons.makeImageTag(RES_ICONS.MAPS_ICONS_EVENTBOARDS_FLAGICONS_ICON_FLAG)
                if isRegistered:
                    eventQuestsIcon = RES_ICONS.MAPS_ICONS_EVENTBOARDS_FLAGICONS_CUP_ICON
                else:
                    eventQuestsIcon = RES_ICONS.MAPS_ICONS_EVENTBOARDS_FLAGICONS_CROSS
            else:
                if not eventsData.hasActiveEvents():
                    return
                eventQuestsTooltip = TOOLTIPS.HANGAR_ELEN_BOTTOM_NOEVENTS
                eventQuestsTooltipIsSpecial = False
                eventQuestsLabel = '--'
                eventQuestsIcon = RES_ICONS.MAPS_ICONS_EVENTBOARDS_FLAGICONS_CUP_DISABLE_ICON
            quests = [self._headerQuestFormatterVo(enable, eventQuestsIcon, eventQuestsLabel, HANGAR_HEADER_QUESTS.QUEST_TYPE_EVENT, questID=eventId, isReward=True, tooltip=eventQuestsTooltip, isTooltipSpecial=eventQuestsTooltipIsSpecial)]
            return self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_GROUP_EVENTS, '', quests)

    def __getWinbackQuestsToHeaderVO(self):
        winbackController = dependency.getInstanceIfHas(IWinbackController)
        if not winbackController:
            return []
        flagVO = winbackController.getHeaderFlagState()
        if flagVO['visible']:
            quest = self._headerQuestFormatterVo(flagVO['enable'], flagVO['flagIcon'], flagVO['flagLabel'], HANGAR_HEADER_QUESTS.QUEST_TYPE_COMMON, flag=flagVO['flagMain'], tooltip=flagVO['tooltip'], isTooltipSpecial=flagVO['enable'])
            return [self._wrapQuestGroup(HANGAR_HEADER_QUESTS.QUEST_TYPE_COMMON, '', [quest])]
        return []

    @staticmethod
    def _wrapQuestGroup(groupID, icon, quests, isRightSide=False):
        return {'groupID': groupID,
         'groupIcon': icon,
         'quests': quests,
         'isRightSide': isRightSide}

    @staticmethod
    def _headerQuestFormatterVo(enable, icon, label, questType, flag=None, flagDisabled=None, stateIcon=None, questID=None, isReward=False, tooltip='', isTooltipSpecial=False, isTooltipWulf=False):
        return {'enable': enable,
         'flag': flag or FLAG_BY_QUEST_TYPE[questType],
         'flagDisabled': flagDisabled or RES_ICONS.MAPS_ICONS_LIBRARY_HANGARFLAG_FLAG_GRAY,
         'icon': icon,
         'stateIcon': stateIcon,
         'label': label,
         'questType': questType,
         'questID': str(questID),
         'isReward': isReward,
         'tooltip': tooltip,
         'isTooltipSpecial': isTooltipSpecial,
         'isTooltipWulf': isTooltipWulf}

    def __onSetHangarHeaderEnabled(self, _=None):
        self.update()

    def __hideHeader(self):
        return {'isVisible': False,
         'quests': []}

    def __isNYWidgetVisible(self):
        if g_extensionsManager.isExtensionEnabled('new_year'):
            prbState = None if not self.prbDispatcher else self.prbDispatcher.getFunctionalState()
            return self._festivityController.isWidgetVisible(prbState)
        else:
            return

    def __isExternalWidgetVisible(self, hangarWidgetAlias):
        if self.__isNYWidgetVisible():
            return False
        else:
            widgetGetter = self.__externalWidgets.get(hangarWidgetAlias)
            return False if widgetGetter is None else widgetGetter(self)

    def __isTankAcademyEntryPointVisible(self):
        hangarWidgetAlias = self.__tankAcademyController.getHangarWidgetAlias()
        return False if hangarWidgetAlias is None else self.__isExternalWidgetVisible(hangarWidgetAlias)

    def __isBirthdayEntryPointVisible(self):
        if not g_extensionsManager.isExtensionEnabled('mt_birthday'):
            return False
        else:
            from mt_birthday.skeletons.mt_birthday_controller import ITanksBirthdayController
            birthdayContoller = dependency.instance(ITanksBirthdayController)
            hangarWidgetAlias = birthdayContoller.getHangarWidgetAlias()
            return False if hangarWidgetAlias is None else self.__isExternalWidgetVisible(hangarWidgetAlias)

    def __isSecondaryBattlePassEntryPointAvaliable(self):
        currentArenaBonusType = self.getCurrentArenaBonusType()
        isSpecialGameMode = currentArenaBonusType not in (constants.ARENA_BONUS_TYPE.REGULAR, constants.ARENA_BONUS_TYPE.UNKNOWN, constants.ARENA_BONUS_TYPE.MAPBOX)
        isRegularGameMode = currentArenaBonusType == constants.ARENA_BONUS_TYPE.REGULAR
        secondaryPointCanBeAvailable = isRegularGameMode and (self.__isTankAcademyEntryPointVisible() or self.__isBirthdayEntryPointVisible()) or isSpecialGameMode
        isRuleCompleted = self.__limitedUIController.isRuleCompleted(LuiRules.BP_ENTRY)
        isGameModeEnabled = self.__battlePassController.isGameModeEnabled(self.getCurrentArenaBonusType())
        return secondaryPointCanBeAvailable and not self.__battlePassController.isDisabled() and isRuleCompleted and isGameModeEnabled

    def __updateBattlePassSmallWidget(self):
        secondaryEntryPointAvailable = self.__isSecondaryBattlePassEntryPointAvaliable()
        self.as_setSecondaryEntryPointVisibleS(secondaryEntryPointAvailable)
        if secondaryEntryPointAvailable:
            currentArenaBonusType = self.getCurrentArenaBonusType()
            self.getComponent(HANGAR_ALIASES.SECONDARY_ENTRY_POINT).update(currentArenaBonusType)

    def __updateVisibilityPersonalMission(self, isVisible):
        self.__isShowPersonalMission = isVisible

    def __updateVOHeader(self, *_):
        headerVO = self._makeHeaderVO()
        self.as_setDataS(headerVO)

    def __updateResourceWellEntryPoint(self):
        if self.__isTankAcademySecondaryEntryPointAvailable():
            return
        isArenaBonusTypeFit = self.getCurrentArenaBonusType() == constants.ARENA_BONUS_TYPE.REGULAR
        isRandom = isArenaBonusTypeFit and not self.__bootcampController.isInBootcamp()
        isLuiRuleCompleted = self.__limitedUIController.isRuleCompleted(LuiRules.RESOURCE_WELL)
        isResourceWellVisible = self.__resourceWell.isActive() or self.__resourceWell.isPaused() or self.__resourceWell.isNotStarted()
        showResourceWellEntryPoint = isRandom and isResourceWellVisible and isLuiRuleCompleted
        alias = HANGAR_ALIASES.RESOURCE_WELL_ENTRY_POINT if showResourceWellEntryPoint else ''
        if self.__activeWidgets.update(ActiveWidgets.RIGHT, alias):
            self.as_addSecondaryEntryPointS(alias, True)

    def __updateCollectiveGoalEntryPoint(self):
        isCollecitveGoalVisible = self.__collectiveGoalEntryPointController.isEnabled()
        isVisibleInBonusType = self.getCurrentArenaBonusType() in (constants.ARENA_BONUS_TYPE.REGULAR, constants.ARENA_BONUS_TYPE.EPIC_RANDOM)
        self.as_setCollectiveGoalEntryPointS(isCollecitveGoalVisible and isVisibleInBonusType)

    def __updateUniversalFlagEntryPoint(self, *_):
        state = self.__universalFlagEntryPointController.visibilityState
        isUniversalFlagVisible = state != IUniversalFlagEntryPointController.VisibilityState.HIDDEN
        isVisibleInBonusType = self.getCurrentArenaBonusType() in (constants.ARENA_BONUS_TYPE.REGULAR, constants.ARENA_BONUS_TYPE.EPIC_RANDOM)
        isLuiRuleCompleted = self.__limitedUIController.isRuleCompleted(LuiRules.UNIVERSAL_FLAG_ENTRY_POINT)
        self.as_setUniversalFlagEntryPointS(isUniversalFlagVisible and isVisibleInBonusType and isLuiRuleCompleted)

    def __updateBattleMattersEntryPoint(self):
        isRandom = self.getCurrentArenaBonusType() == constants.ARENA_BONUS_TYPE.REGULAR
        controller = self.__battleMattersController
        isLuiRuleCompleted = self.__limitedUIController.isRuleCompleted(LuiRules.BM_FLAG)
        isBattleMattersMShow = controller.isEnabled() and (not controller.isFinished() or controller.hasUnobtainedDelayedRewards()) and controller.isValidConfiguration() and isRandom and isLuiRuleCompleted
        alias = HANGAR_ALIASES.BATTLE_MATTERS_ENTRY_POINT if isBattleMattersMShow else ''
        if self.__activeWidgets.update(ActiveWidgets.LEFT, alias):
            self.as_addSecondaryEntryPointS(alias, False)

    def __updateTankAcademySecondaryEntryPoint(self):
        alias = ''
        if self.__isTankAcademySecondaryEntryPointAvailable():
            alias = HANGAR_ALIASES.TANK_ACADEMY_SECONDARY_ENTRY_POINT
        if self.__activeWidgets.update(ActiveWidgets.RIGHT, alias):
            self.as_addSecondaryEntryPointS(alias, True)

    def __isTankAcademySecondaryEntryPointAvailable(self):
        tankAcademyWidgetAlias = self.__tankAcademyController.getHangarWidgetAlias()
        if tankAcademyWidgetAlias is None:
            return False
        else:
            widgetGetter = self.__externalWidgets.get(tankAcademyWidgetAlias)
            if widgetGetter is None:
                return False
            shouldMainWidgetBeVisible = widgetGetter(self)
            return shouldMainWidgetBeVisible and self.__isNYWidgetVisible()

    def __updateNYEntryPoint(self):
        self.as_setNYEntryPointS(self.__isNYWidgetVisible())

    def __updateVisibilityBattleMatter(self, *_):
        self.__updateBattleMattersEntryPoint()

    def __updateResourceWell(self, *_):
        self.__updateResourceWellEntryPoint()

    @classmethod
    def addExternalWidgetHandler(cls, alias, handler):
        if not callable(handler):
            raise SoftException('[HangarHeader] handler is not callable.')
        if alias in cls.__externalWidgets:
            _logger.error('[HangarHeader] handler already in __externalWidgets')
        cls.__externalWidgets[alias] = handler

    @classmethod
    def removeExternalWidgetHandler(cls, alias):
        handler = cls.__externalWidgets.pop(alias, None)
        if handler is None:
            _logger.error('__externalWidgets not have handler with %s alias', alias)
        return
