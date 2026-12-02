# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/presenters/ho_balance_presenter.py
from __future__ import absolute_import
import typing
from PlayerEvents import g_playerEvents
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from gui.impl.gen import R
from gui.impl.pub.view_component import ViewComponent
from gui.impl.wrappers.function_helpers import replaceNoneKwargsModel
from gui.lobby_state_machine.lobby_state_machine import LobbyStateMachine
from gui.shared import EVENT_BUS_SCOPE
from gui.shared.utils.scheduled_notifications import SimpleNotifier
from helpers import dependency, time_utils
from holiday_ops.gui.game_control.ho_trigger_hints_controller import TriggerHintsStates
from holiday_ops.gui.ho_constants import HOWidgetTopMenu, RESOURCES_ORDER, HOObjects
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resource_model import HoResourceModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resources_balance_model import CollectState, HoResourcesBalanceModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_resource_collector_tooltip_model import CollectorTooltipType
from holiday_ops.gui.impl.lobby.ho_sidebar_component import ViewWithSidebarStateObserver
from holiday_ops.gui.impl.lobby.observers import HolidayOpsObserver
from holiday_ops.gui.impl.lobby.popovers.ho_resources_convert_popover import HOResourcesConvertPopover
from holiday_ops.gui.impl.lobby.states import GladeResourcesState, GladeState
from holiday_ops.gui.impl.lobby.tooltips.ny_resource_collector_tooltip import NyResourceCollectorTooltip
from holiday_ops.gui.impl.lobby.tooltips.resource_tooltip import ResourceTooltip
from holiday_ops.gui.shared.events import ResourcesEvent
from holiday_ops.helpers.ho_resource_collecting_helper import getCollectingCooldownTime, isCollectingAvailable, isExtraCollectingAvailable
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from holiday_ops.helpers.navigation import HolidayOpsNavigation
from holiday_ops.skeletons.game_control import IFriendServiceController, IHolidayOpsTriggerHintsController, IHolidayOpsController
from holiday_ops_common.ho_constants import HOCurrency
from shared_utils import findFirst
from skeletons.account_helpers.settings_core import ISettingsCore
from skeletons.gui.game_control import IWalletController
if typing.TYPE_CHECKING:
    from frameworks.wulf.view.view import View, ViewEvent

class HOBalancePresenter(ViewComponent[HoResourcesBalanceModel]):
    __friendsService = dependency.descriptor(IFriendServiceController)
    __settingsCore = dependency.descriptor(ISettingsCore)
    __wallet = dependency.descriptor(IWalletController)
    __triggerHintsController = dependency.descriptor(IHolidayOpsTriggerHintsController)
    _hoController = dependency.descriptor(IHolidayOpsController)
    _friendsService = dependency.descriptor(IFriendServiceController)

    def __init__(self):
        super(HOBalancePresenter, self).__init__(model=HoResourcesBalanceModel)
        self.__lockForCustomAnimation = False
        self.__notifier = None
        self.__currentView = None
        self.__menuObserver = HolidayOpsObserver()
        self.__gladeTabsObserver = ViewWithSidebarStateObserver(GladeState)
        return

    @property
    def viewModel(self):
        return super(HOBalancePresenter, self).getViewModel()

    def createToolTipContent(self, event, contentID):
        tooltips = R.views.holiday_ops.mono.holiday_ops.tooltips
        if contentID == tooltips.ho_resource_tooltip():
            resourceType = event.getArgument('type')
            return ResourceTooltip(resourceType)
        if contentID == tooltips.ho_resource_collector_tooltip():
            collectorTooltipType = CollectorTooltipType(event.getArgument('type'))
            return NyResourceCollectorTooltip(collectorTooltipType)
        return super(HOBalancePresenter, self).createToolTipContent(event, contentID)

    def createPopOverContent(self, event):
        return HOResourcesConvertPopover() if event.contentID == R.views.holiday_ops.mono.holiday_ops.popovers.ho_resources_convert_popover() else super(HOBalancePresenter, self).createPopOverContent(event)

    def _initialize(self, *args, **kwargs):
        super(HOBalancePresenter, self)._initialize(*args, **kwargs)
        self.__notifier = SimpleNotifier(getCollectingCooldownTime, self.__updateCollecting)

    def _onLoading(self, *args, **kwargs):
        super(HOBalancePresenter, self)._onLoading(args, kwargs)
        lsm = getLobbyStateMachine()
        lsm.connect(self.__menuObserver)
        lsm.connect(self.__gladeTabsObserver)
        self.__updatePanel()

    def _finalize(self):
        self.__notifier.stopNotification()
        self.__notifier.clear()
        super(HOBalancePresenter, self)._finalize()
        lsm = getLobbyStateMachine()
        lsm.disconnect(self.__menuObserver)
        lsm.disconnect(self.__gladeTabsObserver)
        self.__menuObserver = None
        self.__gladeTabsObserver = None
        return

    def _getEvents(self):
        return ((self._hoController.currencies.onBalanceUpdated, self.__onBalanceUpdated),
         (self.viewModel.onCollectResources, self.__onCollectResources),
         (self.viewModel.onGoToResources, self.__onGoToResources),
         (self.viewModel.pollCollectCooldown, self.__updateCollecting),
         (self.__menuObserver.onNavigationChanged, self.__switchSubView),
         (self.__gladeTabsObserver.onSidebarSelected, self.__onSidebarSelected),
         (self._hoController.onDataUpdated, self.__onDataUpdated),
         (self._hoController.onServerSettingsChanged, self.__onServerSettingsChanged),
         (self.__triggerHintsController.onStateChanged, self.__onTriggerHintsStateChanged),
         (self._hoController.resourceCollecting.onCollectingUpdateLock, self.__onCollectingUpdateLock),
         (self._hoController.resourceCollecting.onCollectingUpdateResource, self.__onCollectingUpdateResource),
         (g_playerEvents.onDisconnected, self.__stopNotification),
         (self.__wallet.onWalletStatusChanged, self.__onWalletChanged))

    def __switchSubView(self, menuName):
        self.__currentView = menuName
        self.__updatePanel()
        self.viewModel.setIsFriendHangar(menuName in HOWidgetTopMenu.ALL_FRIEND_HANGAR)

    def __onSidebarSelected(self, tabName, menuName):
        self.viewModel.setIsResourcesTabOpen(self.__isResourcesTabOpened)

    def _getListeners(self):
        return ((ResourcesEvent.RESOURCE_COLLECTED, self.__onResourceCollected, EVENT_BUS_SCOPE.LOBBY),)

    def __onCollectResources(self):
        if self.__isResourcesTabOpened:
            return
        if self.__friendsService.isInFriendHangar:
            self.__friendsService.leaveFriendHangar()
        GladeResourcesState.goTo(instantly=True)

    def __onGoToResources(self):
        self.__onCollectResources()

    def __onDataUpdated(self, *_):
        self.__updatePanel()

    def __onServerSettingsChanged(self):
        self.__updatePanel()

    def __onTriggerHintsStateChanged(self):
        self.__updatePanel()

    def __updatePanel(self):
        if not self.__currentView:
            return
        with self.viewModel.transaction() as model:
            model.setIsResourcesTabOpen(self.__isResourcesTabOpened)
            self.__updateCollecting(model=model)
        self.__updateResources()

    def __getCollectState(self):
        if isCollectingAvailable():
            if not self.__wallet.isAvailable:
                return CollectState.UNAVAILABLE
            if isExtraCollectingAvailable():
                return CollectState.AVAILABLEEXTRA
            return CollectState.AVAILABLE
        eventEndTimeTill = getHOGeneralConfig().getEventEndTime() - time_utils.getServerUTCTime()
        return CollectState.FINISHED if getCollectingCooldownTime() > eventEndTimeTill else CollectState.COLLECTED

    @replaceNoneKwargsModel
    def __updateCollecting(self, model=None):
        state = self.__getCollectState()
        cooldown = getCollectingCooldownTime()
        model.setCollectState(state)
        model.setCollectCooldown(cooldown)
        if cooldown > 0:
            self.__notifier.startNotification()
        else:
            self.__notifier.stopNotification()

    def __stopNotification(self):
        self.__notifier.stopNotification()

    def __onWalletChanged(self, _):
        self.__updatePanel()
        with self.viewModel.transaction() as model:
            model.setIsWalletAvailable(self.__wallet.isAvailable)

    def __updateResources(self):
        if self.__lockForCustomAnimation:
            return
        with self.viewModel.transaction() as model:
            model.setIsHintVisible(self.__triggerHintsController.triggerHintsState == TriggerHintsStates.RESOURCES and self.__currentView != HOWidgetTopMenu.GLADE)
            model.setIsWalletAvailable(self.__wallet.isAvailable)
            resources = model.getResources()
            resources.clear()
            for resource in RESOURCES_ORDER:
                amount = self._hoController.currencies.getResourceBalance(resource.value)
                resourceModel = HoResourceModel()
                resourceModel.setType(resource.value)
                resourceModel.setValue(amount)
                resources.addViewModel(resourceModel)

            resources.invalidate()

    def __updateResource(self, resourceID):
        if not self.__lockForCustomAnimation or resourceID not in HOCurrency.ALL:
            return
        with self.viewModel.transaction() as model:
            resources = model.getResources()
            for resourceModel in resources:
                if resourceModel.getType() == resourceID:
                    amount = self._hoController.currencies.getResourceBalance(resourceID)
                    resourceModel.setValue(amount)

            resources.invalidate()

    def __onCollectingUpdateResource(self, resourceID):
        self.__updateResource(resourceID)

    def __onCollectingUpdateLock(self, enable):
        self.__lockForCustomAnimation = enable
        if enable is False:
            self.__updateResources()

    def __onResourceCollected(self, event):
        resource = event.ctx.get('resource')
        if resource is None:
            return
        else:
            with self.viewModel.transaction() as model:
                resources = model.getResources()
                resourceModel = findFirst(lambda r: r.getType() == resource.value, resources)
                if resourceModel is not None:
                    amount = self._hoController.currencies.getResourceBalance(resource.value)
                    resourceModel.setValue(amount)
                    resources.invalidate()
            return

    @property
    def __isResourcesTabOpened(self):
        return self.__currentView == HOWidgetTopMenu.GLADE and HolidayOpsNavigation.getCurrentObject() == HOObjects.RESOURCES

    def __onBalanceUpdated(self):
        self.__updateResources()
