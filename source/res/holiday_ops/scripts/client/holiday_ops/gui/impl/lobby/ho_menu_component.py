# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/ho_menu_component.py
from __future__ import absolute_import
import typing
from account_helpers.AccountSettings import HolidayOps
import Event
from account_helpers import AccountSettings
from frameworks_common.state_machine import BaseStateObserver
from frameworks.wulf.view.array import fillStringsArray
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from gui.impl.gen import R
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.hangar_name_view_model import TypeView
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundConfigKeys, HolidayOpsSoundEvents, HolidayOpsSoundStates, HolidayOpsSoundsManager, HolidayOpsSoundVars
from gui.impl.pub.view_component import ViewComponent
from gui.shared import EVENT_BUS_SCOPE
from helpers import dependency
from holiday_ops.gui.game_control.ho_trigger_hints_controller import TriggerHintsStates
from holiday_ops.gui.ho_constants import HOWidgetTopMenu
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_trigger_hint_tabs_model import MenuTriggerHints
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.ho_main_menu_model import HoMainMenuModel
from holiday_ops.gui.impl.lobby.ho_main_widget_helpers import WidgetLevelProgressHelper, WidgetFriendStatusHelper
from holiday_ops.gui.impl.lobby.states import HolidayOpsState, getMainMenuName
from holiday_ops.gui.impl.lobby.tooltips.ny_menu_gift_tooltip import NyMenuGiftTooltip
from holiday_ops.gui.impl.tabs_controller import HOMainTabsController
from holiday_ops.gui.shared.event_dispatcher import showHOHangarNameSelectionWindow
from holiday_ops.gui.shared.events import LevelUpAnimation
from holiday_ops.helpers.ho_level_helper import HolidayOpsAtmospherePresenter
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from holiday_ops.helpers.navigation import HolidayOpsNavigation
from holiday_ops.skeletons.game_control import ICelebritySceneController, IFriendServiceController, IHolidayOpsController, IHolidayOpsTriggerHintsController
from holiday_ops_common.ho_constants import CelebrityQuestTokenParts
from skeletons.gui.impl import IGuiLoader
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from gui.lobby_state_machine.lobby_state_machine import LobbyStateMachine
_SOUNDS_MAP = {HolidayOpsSoundConfigKeys.ENTRANCE_EVENT: {HOWidgetTopMenu.GLADE: HolidayOpsSoundEvents.GLADE,
                                            HOWidgetTopMenu.REWARDS: HolidayOpsSoundEvents.REWARDS_LEVELS,
                                            HOWidgetTopMenu.GIFT_MACHINE: HolidayOpsSoundEvents.TOYS,
                                            HOWidgetTopMenu.CHALLENGE: HolidayOpsSoundEvents.CELEBRITY,
                                            HOWidgetTopMenu.FRIENDS: HolidayOpsSoundEvents.FRIENDS},
 HolidayOpsSoundConfigKeys.EXIT_EVENT: {HOWidgetTopMenu.GLADE: HolidayOpsSoundEvents.GLADE_EXIT,
                                        HOWidgetTopMenu.MARKETPLACE: HolidayOpsSoundEvents.MARKETPLACE_EXIT,
                                        HOWidgetTopMenu.REWARDS: HolidayOpsSoundEvents.REWARDS_LEVELS_EXIT,
                                        HOWidgetTopMenu.GIFT_MACHINE: HolidayOpsSoundEvents.TOYS_EXIT,
                                        HOWidgetTopMenu.CHALLENGE: HolidayOpsSoundEvents.CELEBRITY_EXIT,
                                        HOWidgetTopMenu.FRIENDS: HolidayOpsSoundEvents.FRIENDS_EXIT},
 HolidayOpsSoundConfigKeys.STATE_VALUE: {HOWidgetTopMenu.MARKETPLACE: HolidayOpsSoundStates.MARKETPLACE,
                                         HOWidgetTopMenu.GIFT_MACHINE: HolidayOpsSoundStates.TOYS,
                                         HOWidgetTopMenu.FRIENDS: HolidayOpsSoundStates.FRIENDS,
                                         HOWidgetTopMenu.CHALLENGE: HolidayOpsSoundStates.CELEBRITY,
                                         HOWidgetTopMenu.REWARDS: HolidayOpsSoundStates.REWARDS_LEVELS}}
_TRIGGER_HINT_TYPES = {TriggerHintsStates.DECORATION_ZONES: MenuTriggerHints.DECORATIONZONES,
 TriggerHintsStates.GUESTA: MenuTriggerHints.GUESTA,
 TriggerHintsStates.TOURNAMENT: MenuTriggerHints.TOURNAMENT,
 TriggerHintsStates.MARKETPLACE: MenuTriggerHints.MARKETPLACE}

class _MainViewStateObserver(BaseStateObserver):

    def __init__(self):
        super(_MainViewStateObserver, self).__init__()
        self.onMenuSwitched = Event.Event()

    def clear(self):
        super(_MainViewStateObserver, self).clear()
        self.onMenuSwitched.clear()

    def isObservingState(self, state):
        lsm = state.getMachine()
        return state.getParent() == lsm.getStateByCls(HolidayOpsState)

    def onEnterState(self, state, event):
        menuName = getMainMenuName(state.getStateID())
        self.onMenuSwitched(menuName)


class HOMainMenu(ViewComponent):
    __celebrityController = dependency.descriptor(ICelebritySceneController)
    __friendsService = dependency.descriptor(IFriendServiceController)
    __guiLoader = dependency.descriptor(IGuiLoader)
    __triggerHintsController = dependency.descriptor(IHolidayOpsTriggerHintsController)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, *args, **kwargs):
        super(HOMainMenu, self).__init__(model=HoMainMenuModel, *args, **kwargs)
        self.__tabsController = HOMainTabsController()
        self.__mainViewObserver = _MainViewStateObserver()
        self.__soundsManager = None
        self.__currentView = None
        self.__widgetHelper = None
        self.__widgetFriendHelper = None
        self.__hangarNameRerollToken = getHOGeneralConfig().getHangarNameRerollToken()
        return

    @property
    def viewModel(self):
        return self.getViewModel()

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_menu_gift_tooltip():
            return NyMenuGiftTooltip()
        if self.__widgetHelper:
            content = self.__widgetHelper.createToolTipContent(event, contentID)
            if content:
                return content
        return super(HOMainMenu, self).createToolTipContent(event, contentID)

    def _onLoading(self, *args, **kwargs):
        super(HOMainMenu, self)._onLoading(*args, **kwargs)
        lsm = getLobbyStateMachine()
        lsm.connect(self.__mainViewObserver)

    def _onLoaded(self, *args, **kwargs):
        super(HOMainMenu, self)._onLoaded(*args, **kwargs)
        self.__widgetHelper.onLevelChanged += self.__onLevelChanged

    def _initialize(self, *args, **kwargs):
        super(HOMainMenu, self)._initialize(*args, **kwargs)
        self.__widgetHelper = WidgetLevelProgressHelper(self.viewModel.widgetLevelProgress)
        self.__widgetHelper.initialize()
        self.__widgetFriendHelper = WidgetFriendStatusHelper(self.viewModel.widgetFriendStatus)
        self.__widgetFriendHelper.initialize()
        soundConfig = {HolidayOpsSoundConfigKeys.ENTRANCE_EVENT: self.__getEntranceSoundEvent,
         HolidayOpsSoundConfigKeys.EXIT_EVENT: self.__getExitSoundEvent,
         HolidayOpsSoundConfigKeys.STATE_VALUE: self.__getSoundStateValue}
        self.__soundsManager = HolidayOpsSoundsManager(soundConfig)
        self.__updateRerollToken()

    def _finalize(self):
        self.__widgetHelper.onLevelChanged -= self.__onLevelChanged
        self.__soundsManager.onExitView()
        self.__soundsManager.clear()
        self.__soundsManager = None
        self.__widgetHelper.clear()
        self.__widgetHelper = None
        self.__widgetFriendHelper.clear()
        self.__widgetFriendHelper = None
        self.__currentView = None
        super(HOMainMenu, self)._finalize()
        lsm = getLobbyStateMachine()
        lsm.disconnect(self.__mainViewObserver)
        self.__mainViewObserver.clear()
        self.__mainViewObserver = None
        return

    def _getEvents(self):
        return ((self.__mainViewObserver.onMenuSwitched, self.__onMenuItemSelected),
         (self.viewModel.onGoToFriendsList, self.__onGoToFriendsView),
         (self.__hoController.onDataUpdated, self.__onDataUpdated),
         (self.__hoController.sacksHelper.onUpdated, self.__onDataUpdated),
         (self.__hoController.currencies.onHOCoinsUpdate, self.__onHOCoinsUpdate),
         (self.__celebrityController.onQuestsUpdated, self.__onDataUpdated),
         (self.__friendsService.onFriendServiceStateChanged, self.__onDataUpdated),
         (AccountSettings.onSettingsChanging, self.__onAccountDataUpdated),
         (self.__triggerHintsController.onStateChanged, self.__onTriggerHintsStateChanged),
         (self.__hoController.onWidgetLevelUpAnimationEnd, self.__setAnimationEnd),
         (self.__itemsCache.onSyncCompleted, self.__onSyncCompleted),
         (self.viewModel.onEditName, self.__onEditName),
         (self.__hoController.onServerSettingsChanged, self.__serverSettingsChanged))

    def _getCallbacks(self):
        return (('tokens', self.__onTokensChanged),)

    def _getListeners(self):
        return ((LevelUpAnimation.CHANGED_VIEW, self.__updateChangedView, EVENT_BUS_SCOPE.LOBBY), (LevelUpAnimation.START, self.__startLevelUp, EVENT_BUS_SCOPE.LOBBY))

    def __onMenuItemSelected(self, menuName):
        if not self.__needHangarSwitch(menuName):
            with self.viewModel.transaction() as tx:
                tx.setStartIndexMenu(self.__tabsController.tabOrderKey(menuName))
            if self.__currentView and self.__currentView != menuName:
                self.__soundsManager.playEvent(HolidayOpsSoundEvents.TAB_BAR_CLICK)
        self.__onSwitchView(menuName)
        HolidayOpsNavigation.setCurrentMenuName(menuName)

    def __onGoToFriendsView(self):
        leaveService = self.__currentView in HOWidgetTopMenu.ALL_FRIEND_HANGAR
        if leaveService:
            self.__friendsService.preLeaveFriendHangar()

    def __onSwitchView(self, menuName):
        if menuName != self.__currentView:
            if self.__currentView:
                self.__soundsManager.onExitView()
                wasInFriendHangar = self.__currentView in HOWidgetTopMenu.ALL_FRIEND_HANGAR
                toFriendHangar = menuName in HOWidgetTopMenu.ALL_FRIEND_HANGAR
                if wasInFriendHangar and not toFriendHangar or not wasInFriendHangar and not toFriendHangar and self.__friendsService.isInFriendHangar:
                    self.__friendsService.leaveFriendHangar()
            self.__currentView = menuName
            self.__soundsManager.onEnterView()
        isHangarSwitch = self.__needHangarSwitch(menuName)
        if isHangarSwitch:
            isFriendHangar = not self.__tabsController.getIsFriendHangar()
            self.__tabsController.updateIsFriendHangar(isFriendHangar)
            self.__recreateMenu()
        elif self.__tabsController.getCurrentTabName() != menuName:
            self.__tabsController.selectTab(menuName)
        self.__updateMenu()

    def __needHangarSwitch(self, menuName):
        return menuName in HOWidgetTopMenu.ALL_PLAYER_HANGAR if self.__tabsController.getIsFriendHangar() else menuName in HOWidgetTopMenu.ALL_FRIEND_HANGAR

    def __onDataUpdated(self, *_):
        self.__updateMenu()

    def __onHOCoinsUpdate(self):
        self.__tryToDestroyTooltip((R.views.holiday_ops.mono.holiday_ops.tooltips.ho_menu_gift_tooltip(),))
        self.__updateMenu()

    def __onAccountDataUpdated(self, key, _):
        if key == HolidayOps.SETTINGS:
            self.__updateMenu()

    def __onTokensChanged(self, tokens):
        if any((token.startswith(CelebrityQuestTokenParts.PREFIX) for token in tokens)):
            self.__updateMenu()

    def __onTriggerHintsStateChanged(self):
        self.__updateMenu()

    def __recreateMenu(self):
        with self.viewModel.transaction() as model:
            tabIdx = self.__getTabIdx()
            model.setStartIndexMenu(tabIdx)
            self.__tabsController.setSelectedTabIdx(tabIdx)
            self.__tabsController.createTabModels(model.getItemsMenu())

    def __updateMenu(self):
        tabIdx = self.__getTabIdx()
        if not self.__currentView:
            return
        else:
            with self.viewModel.transaction() as model:
                self.__tabsController.updateTabModels(model.getItemsMenu())
                model.setCurrentView(self.__currentView)
                model.setStartIndexMenu(tabIdx)
                activeTriggerHintTabs = self.__triggerHintsController.getActiveMenuTabs(self.__currentView)
                if activeTriggerHintTabs is not None:
                    triggerHintsState = self.__triggerHintsController.triggerHintsState
                    triggerHintTabs = model.triggerHintTabs
                    triggerHintTabs.setTriggerHintType(_TRIGGER_HINT_TYPES.get(triggerHintsState, MenuTriggerHints.NONE))
                    triggerHintTabsArray = model.triggerHintTabs.getActiveTabs()
                    fillStringsArray(activeTriggerHintTabs, triggerHintTabsArray)
            return

    def __updateChangedView(self, event):
        with self.viewModel.transaction() as model:
            model.setHasChangedViewAnimation(event.ctx['hasChanged'])

    def __startLevelUp(self, _):
        with self.viewModel.transaction() as model:
            model.setIsAnimationLevelUp(True)

    def __setAnimationEnd(self):
        with self.viewModel.transaction() as model:
            model.setIsAnimationLevelUp(False)

    def __getEntranceSoundEvent(self):
        return _SOUNDS_MAP.get(HolidayOpsSoundConfigKeys.ENTRANCE_EVENT, {}).get(self.__currentView)

    def __getExitSoundEvent(self):
        return _SOUNDS_MAP.get(HolidayOpsSoundConfigKeys.EXIT_EVENT, {}).get(self.__currentView)

    def __getSoundStateValue(self):
        return None if self.__friendsService.isInFriendHangar else _SOUNDS_MAP.get(HolidayOpsSoundConfigKeys.STATE_VALUE, {}).get(self.__currentView)

    def __getTabIdx(self):
        currentView = self.__currentView
        return 0 if currentView not in self.__tabsController.tabs else self.__tabsController.tabOrderKey(currentView)

    def __tryToDestroyTooltip(self, tooltipIDs):
        for tooltipID in tooltipIDs:
            tooltipView = self.__guiLoader.windowsManager.getViewByLayoutID(tooltipID)
            if tooltipView:
                tooltipView.destroyWindow()

    def __updateRerollToken(self):
        hasToken = self.__itemsCache.items.tokens.isTokenAvailable(self.__hangarNameRerollToken)
        self.viewModel.setHasEditNameButton(hasToken)

    def __onSyncCompleted(self, *_):
        self.__updateRerollToken()

    def __serverSettingsChanged(self):
        self.__hangarNameRerollToken = getHOGeneralConfig().getHangarNameRerollToken()

    @staticmethod
    def __onLevelChanged():
        HolidayOpsSoundsManager.setRTPC(HolidayOpsSoundVars.RTPC_LEVEL_ATMOSPHERE, HolidayOpsAtmospherePresenter.getReachedLevel())

    @staticmethod
    def __onEditName():
        showHOHangarNameSelectionWindow(TypeView.CHANGE)
