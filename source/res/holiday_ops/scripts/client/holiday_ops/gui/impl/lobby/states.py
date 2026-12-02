# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/states.py
from __future__ import absolute_import
import typing
from functools import partial
import CGF
from ClientSelectableCameraObject import ClientSelectableCameraObject
from CurrentVehicle import g_currentPreviewVehicle
from account_helpers.settings_core.settings_constants import NewYearStorageKeys
from account_helpers.AccountSettings import HolidayOps
from cgf_components.hangar_camera_manager import HangarCameraSystem
from frameworks_common.state_machine import StateFlags, visitor
from frameworks_common.state_machine.transitions import TransitionType
from gui.Scaleform.framework.entities.View import ViewKey
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from gui.app_loader import sf_lobby
from gui.hangar_cameras.hangar_camera_common import CameraMovementStates, CameraRelatedEvents
from gui.impl import backport
from gui.impl.gen import R
from gui.impl.lobby.battle_results.states import PostBattleResultsEntryState, MissionProgressTab
from gui.lobby_state_machine.router import SubstateRouter
from gui.lobby_state_machine.states import LobbyState, LobbyStateDescription, LobbyStateFlags, SubScopeSubLayerState, ViewLobbyState, isHangarState
from gui.shared import EVENT_BUS_SCOPE, g_eventBus
from gui.shared.event_dispatcher import showHangar
from gui.shared.view_helpers.blur_manager import ImmediateSceneBlurConfig
from gui.subhangar.subhangar_state_groups import SubhangarStateGroupConfigProvider
from helpers import dependency
from holiday_ops.gui.ho_constants import CHALLENGE_TAB_TO_CAMERA_OBJ, FRIEND_GLADE_TAB_TO_OBJECTS, VIEW_ALIAS, GuestsQuestsTokens, HOObjects, HOTabBarChallengeView, HOWidgetTopMenu, NyTabBarFriendGladeView, NyTabBarMainView, NyTabBarMarketplaceView
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundEvents, HolidayOpsSoundsManager
from holiday_ops.gui.shared.event_dispatcher import showHOGiftMachineLootListView, showHOInfoViewWindow
from holiday_ops.helpers.celebrity_quests_helpers import checkSacksBuyingAbility
from holiday_ops.helpers.holiday_ops_helper import getHolidayOpsSetting, setHolidayOpsSetting
from holiday_ops.helpers.navigation import HolidayOpsNavigation
from holiday_ops.skeletons.game_control import ICelebrityController, ICelebritySceneController, IFriendServiceController, IGiftMachineController, IHolidayOpsController, IHolidayOpsTutorialController
from skeletons.account_helpers.settings_core import ISettingsCore
from skeletons.gui.app_loader import IAppLoader
from skeletons.gui.game_control import IBlurController
from skeletons.gui.shared.utils import IHangarSpace
if typing.TYPE_CHECKING:
    from holiday_ops.gui.impl.lobby.main_view import MainView
_SWITCH_OBJECT_SOUND_EVENTS = {HOObjects.TREE: HolidayOpsSoundEvents.TRANSITION_TREE,
 HOObjects.SCULPTURE: HolidayOpsSoundEvents.TRANSITION_INSTALLATION,
 HOObjects.FIELD_KITCHEN: HolidayOpsSoundEvents.TRANSITION_FAIR,
 HOObjects.RESOURCES: HolidayOpsSoundEvents.TRANSITION_RESOURCES,
 HOObjects.CHALLENGE: HolidayOpsSoundEvents.TRANSITION_CELEBRITY,
 HOObjects.CELEBRITY_A: HolidayOpsSoundEvents.TRANSITION_CELEBRITY,
 HOObjects.SACK_OWNER: HolidayOpsSoundEvents.TRANSITION_CELEBRITY,
 HOObjects.CELEBRITY: HolidayOpsSoundEvents.TRANSITION_CELEBRITY}

def registerStates(machine):
    machine.addState(HolidayOpsState())


def registerTransitions(machine):
    holidayOpsMain = machine.getStateByCls(HolidayOpsState)
    machine.addNavigationTransitionFromParent(holidayOpsMain)


def getLastPathSegment(stateID):
    return stateID.split('/')[-1]


def _withoutInstantly(params):
    return {key:value for key, value in (params or {}).items() if key != 'instantly'}


def _goToLastViewedTab(entryState, tabName, defaultStateCls, instantly):
    targetState = None
    if tabName:
        for state in entryState.getParent().getChildrenStates():
            if state is not entryState and getLastPathSegment(state.getStateID()) == tabName:
                targetState = state
                break

    if targetState is None:
        targetState = entryState.getMachine().getStateByCls(defaultStateCls)
    targetState.goTo(instantly=instantly)
    return


def getMainMenuName(stateID):
    keys = stateID.split('/')
    menuIndex = keys.index(VIEW_ALIAS.HOLIDAY_OPS)
    return keys[menuIndex + 1]


holidayOpsNavigationButton = LobbyStateDescription.Info(onMoreInfoRequested=showHOInfoViewWindow, tooltipBody=backport.text(R.strings.holiday_ops.widget.menu.info.body()), tooltipHeader=backport.text(R.strings.holiday_ops.widget.menu.info.header()))

class HolidayOpsNavigationMixin(object):

    def getNavigationDescription(self):
        return LobbyStateDescription(title=backport.text(R.strings.holiday_ops.titles.holidayOps()), infos=(holidayOpsNavigationButton,))


class HolidayOpsStylePreviewMixin(object):

    def _onEntered(self, event):
        if g_currentPreviewVehicle.isPresent():
            g_currentPreviewVehicle.selectNoVehicle()
        super(HolidayOpsStylePreviewMixin, self)._onEntered(event)

    def registerTransitions(self):
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import StylePreviewState
        lsm = self.getMachine()
        self.addNavigationTransition(lsm.getStateByCls(StylePreviewState), record=True)


@SubScopeSubLayerState.parentOf
class HolidayOpsState(HolidayOpsNavigationMixin, ViewLobbyState):
    STATE_ID = VIEW_ALIAS.HOLIDAY_OPS
    VIEW_KEY = ViewKey(VIEW_ALIAS.HOLIDAY_OPS)
    __DEFAULT_CAMERAS = ('HeroTank', 'Customization', 'Tank', 'Platoon')
    __hangarSpace = dependency.descriptor(IHangarSpace)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __friendsService = dependency.descriptor(IFriendServiceController)

    def __init__(self, flags=StateFlags.UNDEFINED):
        super(HolidayOpsState, self).__init__(flags=flags | LobbyStateFlags.HANGAR)
        self._router = None
        return

    def registerStates(self):
        lsm = self.getMachine()
        lsm.addState(GladeState(flags=StateFlags.INITIAL))
        lsm.addState(FriendsState())
        lsm.addState(ChallengeState())
        lsm.addState(GiftMachineState())
        lsm.addState(MarketplaceState())
        lsm.addState(RewardsState())
        lsm.addState(FriendGladeState())
        lsm.addState(FriendChallengeState())

    def registerTransitions(self):
        lsm = self.getMachine()
        children = self.getChildrenStates()
        for state in children:
            lsm.addNavigationTransitionFromParent(state)
            self.getParent().addNavigationTransition(state)

        lsm.getStateByCls(MissionProgressTab).addNavigationTransition(self, record=True)

    def _onEntered(self, event):
        super(HolidayOpsState, self)._onEntered(event)
        self._router = SubstateRouter(self.getMachine(), self._getView(), self)
        self._router.init()
        ClientSelectableCameraObject.deselectAll()
        g_eventBus.addListener(CameraRelatedEvents.CAMERA_ENTITY_UPDATED, self.__handleSelectedEntityUpdated, EVENT_BUS_SCOPE.DEFAULT)
        self.__hoController.setSomethingVisited()
        if isinstance(self.getMachine().visibleState, SubhangarStateGroupConfigProvider):
            self.getMachine().onVisibleRouteChanged += self.__restoreObjectCamera

    def _getView(self):
        appLoader = dependency.instance(IAppLoader)
        app = appLoader.getApp()
        view = app.containerManager.getViewByKey(self.getViewKey())
        return view.content

    def _onExited(self):
        self.getMachine().onVisibleRouteChanged -= self.__restoreObjectCamera
        self._router.fini()
        self._router = None
        HolidayOpsNavigation.setObject(None)
        if self.__friendsService.isInFriendHangar:
            self.__friendsService.leaveFriendHangar()
        g_eventBus.removeListener(CameraRelatedEvents.CAMERA_ENTITY_UPDATED, self.__handleSelectedEntityUpdated, EVENT_BUS_SCOPE.DEFAULT)
        self._switchCameraToTank()
        super(HolidayOpsState, self)._onExited()
        return

    def _switchCameraToTank(self):
        if self.__hangarSpace.space is None:
            return
        else:
            cameraManager = CGF.getSystem(self.__hangarSpace.spaceID, HangarCameraSystem)
            if not cameraManager:
                return
            if cameraManager.getCurrentCameraName() not in self.__DEFAULT_CAMERAS:
                cameraManager.switchToTank(instantly=True)
            return

    def __restoreObjectCamera(self, *_):
        self.getMachine().onVisibleRouteChanged -= self.__restoreObjectCamera
        objectName = HolidayOpsNavigation.getCurrentObject()
        if objectName is None or self.__hangarSpace.space is None:
            return
        else:
            cameraManager = CGF.getSystem(self.__hangarSpace.spaceID, HangarCameraSystem)
            if cameraManager and cameraManager.getCurrentCameraName() in self.__DEFAULT_CAMERAS:
                cameraManager.switchByCameraName(objectName, instantly=True)
            return

    def __handleSelectedEntityUpdated(self, event):
        ctx = event.ctx
        if ctx['state'] != CameraMovementStates.FROM_OBJECT:
            entityId = ctx['entityId']
            if self.__hangarSpace.space and entityId == self.__hangarSpace.space.vehicleEntityId:
                showHangar()


class BaseState(HolidayOpsNavigationMixin, LobbyState):
    __hangarSpace = dependency.descriptor(IHangarSpace)
    __settingsCore = dependency.descriptor(ISettingsCore)
    __hoTutorialController = dependency.descriptor(IHolidayOpsTutorialController)
    __pendingGoTo = None

    def addNavigationTransition(self, targetViewState, transitionType=TransitionType.INTERNAL, record=True):
        if isinstance(targetViewState, PostBattleResultsEntryState):
            record = False
        super(BaseState, self).addNavigationTransition(targetViewState, transitionType, record)

    @classmethod
    def goTo(cls, **params):
        nyStorage = cls.__settingsCore.serverSettings.getNewYearStorage()
        isIntroShown = nyStorage.get(NewYearStorageKeys.NY_INTRO_SHOWN, False)
        if not isIntroShown:
            cls.__setPendingGoTo(partial(cls.goTo, **params))
            lsm = getLobbyStateMachine()
            if lsm is not None and not isHangarState(lsm.visibleState):
                lsm.onVisibleRouteChanged += BaseState.__startIntroInHangar
                showHangar()
                return
            if lsm is not None:
                lsm.onVisibleRouteChanged -= BaseState.__startIntroInHangar
            cls.__hoTutorialController.startIntro(cameraSwitchNeeded=False)
            return
        else:
            super(BaseState, cls).goTo(**params)
            return

    @classmethod
    def __setPendingGoTo(cls, pendingGoTo):
        onIntroEnd = cls.__hoTutorialController.onIntroEnd
        if BaseState.__pendingGoTo is not None:
            onIntroEnd -= BaseState.__pendingGoTo
        BaseState.__pendingGoTo = pendingGoTo
        if pendingGoTo is not None:
            onIntroEnd += pendingGoTo
        return

    @classmethod
    def __startIntroInHangar(cls, *_):
        lsm = getLobbyStateMachine()
        if lsm is None:
            return
        else:
            lsm.onVisibleRouteChanged -= BaseState.__startIntroInHangar
            if isHangarState(lsm.visibleState):
                cls.__hoTutorialController.startIntro(cameraSwitchNeeded=False)
            else:
                cls.__setPendingGoTo(None)
            return

    def serializeParams(self):
        params = dict(super(BaseState, self).serializeParams())
        params['instantly'] = True
        return params

    def compareParams(self, params, otherParams):
        return super(BaseState, self).compareParams(_withoutInstantly(params), _withoutInstantly(otherParams))

    def getObject(self):
        return None

    def _onEntered(self, event):
        super(BaseState, self)._onEntered(event)
        objectName = self.getObject()
        HolidayOpsNavigation.setObject(objectName)
        if objectName is None:
            return
        else:
            instantly = event.params.get('instantly')
            self.switchCamera(objectName, instantly)
            self.playTransitionSound(objectName)
            return

    @sf_lobby
    def _app(self):
        return None

    def switchCamera(self, cameraName, instantly=True):
        if self.__hangarSpace.space is None:
            return
        else:
            cameraManager = CGF.getSystem(self.__hangarSpace.spaceID, HangarCameraSystem)
            if cameraManager and cameraName:
                cameraManager.switchByCameraName(cameraName, instantly)
            return

    def playTransitionSound(self, objectName):
        lsm = self.getMachine()
        if not visitor.isDescendantOf(self, lsm.getStateByCls(GladeState)) and not visitor.isDescendantOf(self, lsm.getStateByCls(ChallengeState)):
            return
        eventName = _SWITCH_OBJECT_SOUND_EVENTS.get(objectName)
        if eventName:
            HolidayOpsSoundsManager.playEvent(eventName)


@HolidayOpsState.parentOf
class GladeState(LobbyState):
    STATE_ID = HOWidgetTopMenu.GLADE

    def getObject(self):
        return HOObjects.TREE

    def registerStates(self):
        lsm = self.getMachine()
        lsm.addState(GladeEntryState(flags=StateFlags.INITIAL))
        lsm.addState(GladeResourcesState())
        lsm.addState(GladeTownState())
        lsm.addState(GladeFirState())
        lsm.addState(GladeFairState())
        lsm.addState(GladeInstallationState())

    def registerTransitions(self):
        lsm = self.getMachine()
        holidayOpsMain = lsm.getStateByCls(HolidayOpsState)
        children = self.getChildrenStates()
        for state in children:
            lsm.addNavigationTransitionFromParent(state)
            holidayOpsMain.addNavigationTransition(state)
            holidayOpsMain.getParent().addNavigationTransition(state)


class GladeTabState(BaseState):

    def getObject(self):
        return getLastPathSegment(self.getStateID())


@GladeState.parentOf
class GladeEntryState(BaseState):
    STATE_ID = 'entry'
    __hoController = dependency.descriptor(IHolidayOpsController)

    def _onEntered(self, event):
        instantly = event.params.get('instantly')
        lastViewedTab = self.__hoController.getLastViewedTab(HOWidgetTopMenu.GLADE)
        _goToLastViewedTab(self, lastViewedTab, GladeFirState, instantly)


@GladeState.parentOf
class GladeResourcesState(GladeTabState):
    STATE_ID = NyTabBarMainView.RESOURCES


@GladeState.parentOf
class GladeTownState(GladeTabState):
    STATE_ID = NyTabBarMainView.TOWN


@GladeState.parentOf
class GladeFirState(GladeTabState):
    STATE_ID = NyTabBarMainView.FIR


@GladeState.parentOf
class GladeFairState(GladeTabState):
    STATE_ID = NyTabBarMainView.FAIR


@GladeState.parentOf
class GladeInstallationState(GladeTabState):
    STATE_ID = NyTabBarMainView.INSTALLATION


@HolidayOpsState.parentOf
class FriendsState(HolidayOpsStylePreviewMixin, BaseState):
    STATE_ID = HOWidgetTopMenu.FRIENDS

    def getBackNavigationDescription(self, params):
        return backport.text(R.strings.holiday_ops.friends.backLabel())


@HolidayOpsState.parentOf
class ChallengeState(LobbyState):
    STATE_ID = HOWidgetTopMenu.CHALLENGE

    def getObject(self):
        return HOObjects.CHALLENGE

    def registerStates(self):
        lsm = self.getMachine()
        lsm.addState(EntryState(flags=StateFlags.INITIAL))
        lsm.addState(TournamentState())
        lsm.addState(TournamentCompletedState())
        lsm.addState(AssignmentsState())
        lsm.addState(SackOwnerState())
        lsm.addState(HeadquartersState())

    def registerTransitions(self):
        lsm = self.getMachine()
        children = self.getChildrenStates()
        holidayOpsMain = lsm.getStateByCls(HolidayOpsState)
        for state in children:
            lsm.addNavigationTransitionFromParent(state)
            holidayOpsMain.addNavigationTransition(state)
            holidayOpsMain.getParent().addNavigationTransition(state)


class ChallengeTabState(BaseState):

    def getObject(self):
        name = getLastPathSegment(self.STATE_ID)
        return CHALLENGE_TAB_TO_CAMERA_OBJ.get(name)


@ChallengeState.parentOf
class EntryState(ChallengeTabState):
    STATE_ID = 'entry'
    __hoController = dependency.descriptor(IHolidayOpsController)
    __celebrityController = dependency.descriptor(ICelebrityController)
    __celebritySceneController = dependency.descriptor(ICelebritySceneController)

    def _onEntered(self, event):
        doAutoRouting = event.params.get('doAutoRouting')
        instantly = True
        if doAutoRouting:
            isHQVisited = getHolidayOpsSetting(HolidayOps.HO_IS_HEADQUARTER_VISITED)
            if not isHQVisited:
                HeadquartersState.goTo(instantly=instantly)
                return
            if not self.__celebritySceneController.isChallengeCompleted:
                TournamentState.goTo(instantly=instantly)
            elif not self.__celebrityController.isGuestQuestsCompletedFully((GuestsQuestsTokens.GUEST_A,)):
                AssignmentsState.goTo(instantly=instantly)
            elif self.__hoController.isTokenReceived(GuestsQuestsTokens.TOKEN_SACK_OWNER) and checkSacksBuyingAbility():
                SackOwnerState.goTo(instantly=instantly)
            else:
                HeadquartersState.goTo(instantly=instantly)
        else:
            TournamentState.goTo(instantly=instantly)


@ChallengeState.parentOf
class TournamentState(ChallengeTabState):
    STATE_ID = HOTabBarChallengeView.TOURNAMENT
    __hangarSpace = dependency.descriptor(IHangarSpace)
    __blurCtrl = dependency.descriptor(IBlurController)
    _TOURNAMENT_BLUR_SETTINGS_KEY = 'medium'

    def __init__(self):
        super(TournamentState, self).__init__()
        self.__blur = None
        return

    def getBackNavigationDescription(self, params):
        return backport.text(R.strings.holiday_ops.tournament.backLabel())

    def switchBlur(self, hasBlur):
        if self.__blur is None:
            return
        else:
            if hasBlur:
                self.__blur.enable()
            else:
                self.__blur.disable()
            return

    def registerTransitions(self):
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import StylePreviewState
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import VehiclePreviewState
        lsm = self.getMachine()
        self.addNavigationTransition(lsm.getStateByCls(StylePreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(VehiclePreviewState), record=True)
        lsm.getStateByCls(MissionProgressTab).addNavigationTransition(self, record=True)

    def _onEntered(self, event):
        super(TournamentState, self)._onEntered(event)
        self.__blur = self.__blurCtrl.createBlur((ImmediateSceneBlurConfig(spaceID=self.__hangarSpace.spaceID, settings=self.__blurCtrl.getSettingsByAlias(self._TOURNAMENT_BLUR_SETTINGS_KEY), enabled=False),))
        if g_currentPreviewVehicle.isPresent():
            g_currentPreviewVehicle.selectNoVehicle()

    def _onExited(self):
        self.__blur.disable()
        self.__blur.fini()
        self.__blur = None
        super(TournamentState, self)._onExited()
        return


@ChallengeState.parentOf
class TournamentCompletedState(TournamentState):
    STATE_ID = HOTabBarChallengeView.TOURNAMENT_COMPLETED


@ChallengeState.parentOf
class AssignmentsState(HolidayOpsStylePreviewMixin, ChallengeTabState):
    STATE_ID = HOTabBarChallengeView.GUEST_A

    def getBackNavigationDescription(self, params):
        return backport.text(R.strings.holiday_ops.celebrityChallenge.backLabel())


@ChallengeState.parentOf
class SackOwnerState(HolidayOpsStylePreviewMixin, ChallengeTabState):
    STATE_ID = HOTabBarChallengeView.SACK_OWNER

    def getBackNavigationDescription(self, params):
        return backport.text(R.strings.holiday_ops.sackOwner.backLabel())


@ChallengeState.parentOf
class HeadquartersState(ChallengeTabState):
    STATE_ID = HOTabBarChallengeView.HEADQUARTERS

    def _onEntered(self, event):
        setHolidayOpsSetting(HolidayOps.HO_IS_HEADQUARTER_VISITED, True)
        super(HeadquartersState, self)._onEntered(event)


@HolidayOpsState.parentOf
class GiftMachineState(BaseState):
    STATE_ID = HOWidgetTopMenu.GIFT_MACHINE
    __objectName = HOObjects.GIFT_MACHINE
    __giftMachineCtrl = dependency.descriptor(IGiftMachineController)

    def _onEntered(self, event):
        self.__objectName = event.params.get('objectName', HOObjects.GIFT_MACHINE)
        self.__giftMachineCtrl.onLootListInfoUpdated += self.__update
        super(GiftMachineState, self)._onEntered(event)

    def _onExited(self):
        self.__giftMachineCtrl.onLootListInfoUpdated -= self.__update
        super(GiftMachineState, self)._onExited()

    def __update(self):
        GiftMachineState.goTo(instantly=True)

    def getObject(self):
        return self.__objectName

    def registerTransitions(self):
        lsm = self.getMachine()
        lsm.addNavigationTransitionFromParent(lsm.getStateByCls(GiftMachineState), transitionType=TransitionType.EXTERNAL)

    def getNavigationDescription(self):
        if bool(self.__giftMachineCtrl.getLootListInfo()):
            lootListButton = LobbyStateDescription.Info(label=backport.text(R.strings.holiday_ops.menu.showGiftMachineLootList()), type=LobbyStateDescription.Info.Type.DROP_LIST, onMoreInfoRequested=showHOGiftMachineLootListView)
            return LobbyStateDescription(title=backport.text(R.strings.holiday_ops.titles.holidayOps()), infos=(holidayOpsNavigationButton, lootListButton))
        return super(GiftMachineState, self).getNavigationDescription()


@HolidayOpsState.parentOf
class MarketplaceState(LobbyState):
    STATE_ID = HOWidgetTopMenu.MARKETPLACE
    __hoController = dependency.descriptor(IHolidayOpsController)

    def getObject(self):
        return HOObjects.MARKETPLACE

    def registerStates(self):
        lsm = self.getMachine()
        lsm.addState(PreviousCollectionsState())
        lsm.addState(CollectionEntryState(flags=StateFlags.INITIAL))
        lsm.addState(Collection1State())
        lsm.addState(Collection2State())
        lsm.addState(Collection3State())
        lsm.addState(Collection4State())
        lsm.addState(Collection5State())

    def registerTransitions(self):
        lsm = self.getMachine()
        children = self.getChildrenStates()
        for state in children:
            lsm.addNavigationTransitionFromParent(state)

    def _onEntered(self, event):
        lsm = self.getMachine()
        instantly = event.params.get('instantly')
        _, self.__tabName = self.__hoController.getFirstNonReceivedMarketPlaceCollectionData()
        lastViewedTab = self.__hoController.getLastViewedTab(HOWidgetTopMenu.MARKETPLACE)
        if lastViewedTab:
            category = lastViewedTab
        else:
            category = NyTabBarMarketplaceView.PREVIOUS_CATEGORY if self.__tabName in NyTabBarMarketplaceView.PREVIOUS_CATEGORIES else self.__tabName
        targetState = lsm.getStateByID(event.targetStateID + '/' + category)
        targetState.goTo(instantly=instantly)


class CollectionState(BaseState):

    def getObject(self):
        return HOObjects.MARKETPLACE


@MarketplaceState.parentOf
class PreviousCollectionsState(CollectionState):
    STATE_ID = NyTabBarMarketplaceView.PREVIOUS_CATEGORY


@MarketplaceState.parentOf
class CollectionEntryState(BaseState):
    STATE_ID = 'entry'


@MarketplaceState.parentOf
class Collection1State(CollectionState):
    STATE_ID = NyTabBarMarketplaceView.VISIBLE_CATEGORIES[0]


@MarketplaceState.parentOf
class Collection2State(CollectionState):
    STATE_ID = NyTabBarMarketplaceView.VISIBLE_CATEGORIES[1]


@MarketplaceState.parentOf
class Collection3State(CollectionState):
    STATE_ID = NyTabBarMarketplaceView.VISIBLE_CATEGORIES[2]


@MarketplaceState.parentOf
class Collection4State(CollectionState):
    STATE_ID = NyTabBarMarketplaceView.VISIBLE_CATEGORIES[3]


@MarketplaceState.parentOf
class Collection5State(CollectionState):
    STATE_ID = NyTabBarMarketplaceView.VISIBLE_CATEGORIES[4]


@HolidayOpsState.parentOf
class RewardsState(BaseState):
    STATE_ID = HOWidgetTopMenu.REWARDS


class HolidayOpsFriendHangarNavigationMixin(object):

    def getNavigationDescription(self):
        return LobbyStateDescription(title=backport.text(R.strings.holiday_ops.titles.friendHangar()), infos=(holidayOpsNavigationButton,))


@HolidayOpsState.parentOf
class FriendGladeState(LobbyState):
    STATE_ID = HOWidgetTopMenu.FRIEND_GLADE

    def getObject(self):
        return HOObjects.TREE

    def registerStates(self):
        lsm = self.getMachine()
        lsm.addState(FriendGladeEntryState(flags=StateFlags.INITIAL))
        lsm.addState(FriendGladeResourcesState())
        lsm.addState(FriendGladeTownState())
        lsm.addState(FriendGladeFirState())
        lsm.addState(FriendGladeFairState())
        lsm.addState(FriendGladeInstallationState())

    def registerTransitions(self):
        lsm = self.getMachine()
        children = self.getChildrenStates()
        for state in children:
            lsm.addNavigationTransitionFromParent(state)
            self.getParent().addNavigationTransition(state)

        holidayOps = lsm.getStateByCls(HolidayOpsState)
        friendResources = lsm.getStateByCls(FriendGladeResourcesState)
        holidayOps.getParent().addNavigationTransition(friendResources)


class FriendGladeTabState(HolidayOpsFriendHangarNavigationMixin, BaseState):

    def getObject(self):
        name = getLastPathSegment(self.STATE_ID)
        return FRIEND_GLADE_TAB_TO_OBJECTS.get(name)


@FriendGladeState.parentOf
class FriendGladeEntryState(FriendGladeTabState):
    STATE_ID = 'entry'
    __hoController = dependency.descriptor(IHolidayOpsController)

    def _onEntered(self, event):
        instantly = event.params.get('instantly')
        lastViewedTab = self.__hoController.getLastViewedTab(HOWidgetTopMenu.FRIEND_GLADE)
        _goToLastViewedTab(self, lastViewedTab, FriendGladeFirState, instantly)


@FriendGladeState.parentOf
class FriendGladeResourcesState(FriendGladeTabState):
    STATE_ID = NyTabBarFriendGladeView.RESOURCES


@FriendGladeState.parentOf
class FriendGladeTownState(FriendGladeTabState):
    STATE_ID = NyTabBarFriendGladeView.TOWN


@FriendGladeState.parentOf
class FriendGladeFirState(FriendGladeTabState):
    STATE_ID = NyTabBarFriendGladeView.FIR


@FriendGladeState.parentOf
class FriendGladeFairState(FriendGladeTabState):
    STATE_ID = NyTabBarFriendGladeView.FAIR


@FriendGladeState.parentOf
class FriendGladeInstallationState(FriendGladeTabState):
    STATE_ID = NyTabBarFriendGladeView.INSTALLATION


@HolidayOpsState.parentOf
class FriendChallengeState(HolidayOpsFriendHangarNavigationMixin, BaseState):
    STATE_ID = HOWidgetTopMenu.FRIEND_CHALLENGE

    def getObject(self):
        return HOObjects.CELEBRITY


STATES_BY_OBJECT = {HOObjects.RESOURCES: GladeResourcesState,
 HOObjects.TOWN: GladeTownState,
 HOObjects.TREE: GladeFirState,
 HOObjects.FIELD_KITCHEN: GladeFairState,
 HOObjects.SCULPTURE: GladeInstallationState,
 HOObjects.CHALLENGE: EntryState,
 HOObjects.CELEBRITY_A: AssignmentsState,
 HOObjects.SACK_OWNER: SackOwnerState,
 HOObjects.CELEBRITY: HeadquartersState,
 HOObjects.GIFT_MACHINE: GiftMachineState,
 HOObjects.GIFT_MACHINE_SIDE: GiftMachineState,
 HOObjects.MARKETPLACE: MarketplaceState}
FRIEND_STATES_BY_OBJECT = {HOObjects.RESOURCES: FriendGladeResourcesState,
 HOObjects.TOWN: FriendGladeTownState,
 HOObjects.TREE: FriendGladeFirState,
 HOObjects.FIELD_KITCHEN: FriendGladeFairState,
 HOObjects.SCULPTURE: FriendGladeInstallationState,
 HOObjects.CELEBRITY: FriendChallengeState}
