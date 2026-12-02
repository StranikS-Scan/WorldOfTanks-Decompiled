# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/main_view.py
from __future__ import absolute_import
import weakref
from functools import partial
import typing
from future.utils import iteritems, viewvalues
import BigWorld
from frameworks.wulf import ViewSettings, WindowFlags
from frameworks.wulf.view.submodel_presenter import SubModelPresenter
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from gui.impl.gen import R
from gui.impl.lobby.hangar.presenters.lootbox_entry_point_presenter import LootboxEntryPointPresenter
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HO_MAIN_VIEW_SOUND_SPACE, HolidayOpsSoundsManager, HolidayOpsSoundEvents
from gui.impl.pub import WindowImpl
from gui.impl.pub.view_component import ViewComponent
from gui.lobby_state_machine.routable_view import IRoutableView
from gui.shared import EVENT_BUS_SCOPE, events, g_eventBus
from gui.shared.event_dispatcher import showHangar
from gui.shared.events import LobbySimpleEvent
from helpers import dependency, uniprof
from holiday_ops.gui.ho_constants import HOWidgetTopMenu
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.glade.ho_glade_view_model import AnimationLevelUpStates
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.main_view_model import MainViewModel, MainViews
from holiday_ops.gui.impl.lobby.ho_sidebar_component import HOSidebar
from holiday_ops.gui.impl.lobby.ho_menu_component import HOMainMenu
from holiday_ops.gui.impl.lobby.observers import HolidayOpsObserver
from holiday_ops.gui.impl.lobby.popovers.select_vehicle_for_discount_popover import SelectVehicleForDiscountPopover
from holiday_ops.gui.impl.lobby.states import GladeTownState
from holiday_ops.gui.shared.events import GladeVisibilityEvent
from holiday_ops.helpers.navigation import HolidayOpsNavigation
from holiday_ops.skeletons.game_control import IHolidayOpsController, IFriendServiceController
from shared_utils import nextTick
from skeletons.account_helpers.settings_core import ISettingsCore
from skeletons.gui.app_loader import IAppLoader
from skeletons.gui.shared.utils import IHangarSpace
if typing.TYPE_CHECKING:
    from typing import Dict
    from gui.lobby_state_machine.lobby_state_machine import LobbyStateMachine
_SubModelInfo = typing.NamedTuple('_SubModelInfo', [('ID', MainViews), ('presenter', SubModelPresenter), ('canBeLoaded', typing.Optional[typing.Callable[[], bool]])])
_STAGE_ENABLED_TAB = (HOWidgetTopMenu.GLADE,
 HOWidgetTopMenu.CHALLENGE,
 HOWidgetTopMenu.FRIEND_GLADE,
 HOWidgetTopMenu.FRIEND_CHALLENGE,
 HOWidgetTopMenu.MARKETPLACE,
 HOWidgetTopMenu.GIFT_MACHINE)

class MainViewWindow(WindowImpl):

    def __init__(self, layer, *args, **kwargs):
        super(MainViewWindow, self).__init__(content=MainView(*args, **kwargs), wndFlags=WindowFlags.WINDOW, layer=layer)


class MainView(ViewComponent, IRoutableView):
    _COMMON_SOUND_SPACE = HO_MAIN_VIEW_SOUND_SPACE
    __hangarSpace = dependency.descriptor(IHangarSpace)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __friendsService = dependency.descriptor(IFriendServiceController)
    __appLoader = dependency.descriptor(IAppLoader)
    __settingsCore = dependency.descriptor(ISettingsCore)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.main())
        settings.args = args
        settings.kwargs = kwargs
        settings.model = MainViewModel()
        self.__contentPresentersMap = {}
        self.__appLoader.getApp().setBackgroundAlpha(0.0)
        self.__regionName = None
        self.__lsmObserver = HolidayOpsObserver()
        self.__menuName = None
        super(MainView, self).__init__(R.views.holiday_ops.mono.holiday_ops.main(), MainViewModel)
        return

    @property
    def viewModel(self):
        return self.getViewModel()

    def getRouterModel(self):
        return self.getViewModel().router

    @property
    def currentPresenter(self):
        return self.__contentPresentersMap[self.__menuName].presenter

    def _initChildren(self):
        holidayOps = R.aliases.holiday_ops
        self._registerChild(holidayOps.default.Sidebar(), HOSidebar())
        self._registerChild(holidayOps.default.MainMenu(), HOMainMenu())
        self._registerChild(R.aliases.hangar.shared.LootboxEntryPoint(), LootboxEntryPointPresenter())
        self._registerChild(holidayOps.tournament.DiscountPopover(), SelectVehicleForDiscountPopover())

    def createToolTipContent(self, event, contentID):
        return self.currentPresenter.createToolTipContent(event, contentID) or super(MainView, self).createToolTipContent(event, contentID)

    def createToolTip(self, event):
        for _, child in iteritems(self._childrenByUid):
            content = child.createToolTip(event)
            if content is not None:
                return content

        return self.currentPresenter.createToolTip(event) or super(MainView, self).createToolTip(event)

    def _initialize(self, *args, **kwargs):
        g_eventBus.handleEvent(events.LobbyHeaderEvent(events.LobbyHeaderEvent.TOGGLE_VISIBILITY, ctx={'visible': False}), EVENT_BUS_SCOPE.LOBBY)
        self.viewModel.gladeModel.setAnimationLevelUpState(AnimationLevelUpStates.IDLE)
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.ENTER_CUSTOM)
        HolidayOpsNavigation.closeMainViewInProcess(False)

    def _getEvents(self):
        return super(MainView, self)._getEvents() + ((self.viewModel.onClose, self.__onCloseClick),
         (self.viewModel.onStartClose, self.__onStartClose),
         (self.viewModel.onGlobalFadeIn, self.__onGlobalFadeIn),
         (self.viewModel.onGlobalFadeOut, self.__onGlobalFadeOut),
         (self.__hoController.onStateChanged, self.__onStateChanged),
         (self.__friendsService.onFriendServiceStateChanged, self.__onChangeFriendService),
         (self.__lsmObserver.onNavigationChanged, self.__switchSubView),
         (self.__lsmObserver.onExitView, self.__exitSubView))

    def _getListeners(self):
        return super(MainView, self)._getListeners() + ((GladeVisibilityEvent.START_FADE_IN, self.__handleStartFadeIn, EVENT_BUS_SCOPE.DEFAULT),
         (GladeVisibilityEvent.START_FADE_OUT, self.__handleStartFadeOut, EVENT_BUS_SCOPE.DEFAULT),
         (LobbySimpleEvent.WAITING_SHOWN, self.__showWaiting, EVENT_BUS_SCOPE.LOBBY),
         (LobbySimpleEvent.WAITING_HIDDEN, self.__hideWaiting, EVENT_BUS_SCOPE.LOBBY))

    def _onLoading(self, *args, **kwargs):
        super(MainView, self)._onLoading(args, kwargs)
        self.__registerSubModels()
        lsm = getLobbyStateMachine()
        lsm.connect(self.__lsmObserver)

    def _onLoaded(self, *args, **kwargs):
        nextTick(partial(self.__onStateChanged))()

    def _finalize(self):
        lsm = getLobbyStateMachine()
        lsm.disconnect(self.__lsmObserver)
        if dependency.instance(IHangarSpace).spaceInited:
            BigWorld.worldDrawEnabled(True)
        if self.currentPresenter.isLoaded:
            self.currentPresenter.finalize()
        if self.__regionName:
            uniprof.exitFromRegion(self.__regionName)
            self.__regionName = None
        for subModelInfo in self.__contentPresentersMap.presenterValues():
            subModelInfo.presenter.clear()

        self.__contentPresentersMap.clear()
        self.__contentPresentersMap = None
        HolidayOpsNavigation.clear()
        g_eventBus.handleEvent(events.LobbyHeaderEvent(events.LobbyHeaderEvent.TOGGLE_VISIBILITY, ctx={'visible': True}), EVENT_BUS_SCOPE.LOBBY)
        super(MainView, self)._finalize()
        return

    def __updateWaitingStatus(self, isWaitingShown):
        if self.viewModel is None:
            return
        else:
            self.viewModel.setIsWaitingShown(isWaitingShown)
            return

    def __showWaiting(self, _):
        self.__updateWaitingStatus(True)

    def __hideWaiting(self, _):
        self.__updateWaitingStatus(False)

    def __registerSubModels(self):
        self.__contentPresentersMap = _PresentersMap(self)

    def __switchSubView(self, menuName):
        if self.__menuName == menuName:
            return
        if self.__regionName:
            uniprof.exitFromRegion(self.__regionName)
        self.__regionName = menuName
        uniprof.enterToRegion(self.__regionName)
        if dependency.instance(IHangarSpace).spaceInited:
            BigWorld.worldDrawEnabled(menuName in _STAGE_ENABLED_TAB)
        subModelInfo = self.__contentPresentersMap[menuName]
        with self.viewModel.transaction() as tx:
            if subModelInfo:
                subModelInfo.presenter.initialize()
                tx.setViewType(subModelInfo.ID)
        self.__menuName = menuName

    def __exitSubView(self, exitMenuName):
        subModelInfo = self.__contentPresentersMap[exitMenuName]
        if subModelInfo and subModelInfo.presenter.isLoaded:
            subModelInfo.presenter.finalize()

    def __onStateChanged(self):
        if not self.__hoController.isEnabled():
            self.__onClose()

    def __onChangeFriendService(self):
        if self.__friendsService.isServiceEnabled is False and self.__friendsService.isInFriendHangar:
            self.__friendsService.leaveFriendHangar()
            GladeTownState.goTo(instantly=True)

    @staticmethod
    def __onClose():
        showHangar()

    def __onCloseClick(self, args):
        self.__onClose()

    @staticmethod
    def __onStartClose():
        HolidayOpsNavigation.closeMainViewInProcess(True)

    def __handleStartFadeIn(self, *_):
        with self.viewModel.transaction() as model:
            model.setIsGlobalFaded(True)

    def __handleStartFadeOut(self, _):
        with self.viewModel.transaction() as model:
            model.setIsGlobalFaded(False)

    @staticmethod
    def __onGlobalFadeIn():
        g_eventBus.handleEvent(GladeVisibilityEvent(eventType=GladeVisibilityEvent.END_FADE_IN), scope=EVENT_BUS_SCOPE.DEFAULT)

    @staticmethod
    def __onGlobalFadeOut():
        g_eventBus.handleEvent(GladeVisibilityEvent(eventType=GladeVisibilityEvent.END_FADE_OUT), scope=EVENT_BUS_SCOPE.DEFAULT)


class _PresentersMap(object):

    def __init__(self, mainView):
        self.__presentersCache = {}
        self.__mainView = weakref.proxy(mainView)
        self.__loadersMap = self.__makeLoadersMap()

    def presenterValues(self):
        return viewvalues(self.__presentersCache)

    def clear(self):
        self.__loadersMap = {}
        self.__presentersCache = {}
        self.__mainView = None
        return

    def __getitem__(self, item):
        if item not in self.__presentersCache:
            self.__tryToLoadPresenter(item)
        return self.__presentersCache.get(item, None)

    def __tryToLoadPresenter(self, key):
        if key in self.__loadersMap:
            self.__presentersCache[key] = self.__loadersMap[key]()

    def __makeLoadersMap(self):
        return {HOWidgetTopMenu.GLADE: partial(self.__makeSubModel, MainViews.GLADE, self.__loadGlade),
         HOWidgetTopMenu.GIFT_MACHINE: partial(self.__makeSubModel, MainViews.GIFT_MACHINE, self.__loadGiftMachine),
         HOWidgetTopMenu.REWARDS: partial(self.__makeSubModel, MainViews.REWARDS, self.__loadRewards),
         HOWidgetTopMenu.MARKETPLACE: partial(self.__makeSubModel, MainViews.MARKETPLACE, self.__loadMarketplace),
         HOWidgetTopMenu.CHALLENGE: partial(self.__makeSubModel, MainViews.CHALLENGE, self.__loadChallenge),
         HOWidgetTopMenu.FRIENDS: partial(self.__makeSubModel, MainViews.FRIENDS, self.__loadFriends),
         HOWidgetTopMenu.FRIEND_GLADE: partial(self.__makeSubModel, MainViews.FRIEND_GLADE, self.__loadFriendGlade),
         HOWidgetTopMenu.FRIEND_CHALLENGE: partial(self.__makeSubModel, MainViews.FRIEND_CHALLENGE, self.__loadFriendChallenge)}

    def __loadGlade(self):
        from holiday_ops.gui.impl.lobby.glade.ho_glade_view import HOGladeView
        return HOGladeView(self.__mainView.viewModel.gladeModel, self.__mainView)

    def __loadGiftMachine(self):
        from holiday_ops.gui.impl.lobby.gift_machine.gift_machine_view import GiftMachineView
        return GiftMachineView(self.__mainView.viewModel.giftMachineModel, self.__mainView)

    def __loadRewards(self):
        from holiday_ops.gui.impl.lobby.rewards_info.ho_rewards_info_presenter import HORewardsInfoPresenter
        return HORewardsInfoPresenter(self.__mainView.viewModel.rewardsModel, self.__mainView)

    def __loadMarketplace(self):
        from holiday_ops.gui.impl.lobby.marketplace.marketplace_view import MarketplaceView
        return MarketplaceView(self.__mainView.viewModel.marketplaceModel, self.__mainView)

    def __loadChallenge(self):
        from holiday_ops.gui.impl.lobby.challenge.ho_challenge import HolidayOpsChallenge
        return HolidayOpsChallenge(self.__mainView.viewModel.challengeModel, self.__mainView)

    def __loadFriends(self):
        from holiday_ops.gui.impl.lobby.friends.ho_friends_view import HOFriendsView
        return HOFriendsView(self.__mainView.viewModel.friendsModel, self.__mainView)

    def __loadFriendGlade(self):
        from holiday_ops.gui.impl.lobby.friend_glade.ho_friend_glade_view import HOFriendGladeView
        return HOFriendGladeView(self.__mainView.viewModel.friendGladeModel, self.__mainView)

    def __loadFriendChallenge(self):
        from holiday_ops.gui.impl.lobby.friend_challenge.ho_friend_challenge_view import HOFriendChallengeView
        return HOFriendChallengeView(self.__mainView.viewModel.friendChallengeModel, self.__mainView)

    @staticmethod
    def __makeSubModel(viewAlias, loader, customPredicate=None):
        return _SubModelInfo(viewAlias, loader(), customPredicate)
