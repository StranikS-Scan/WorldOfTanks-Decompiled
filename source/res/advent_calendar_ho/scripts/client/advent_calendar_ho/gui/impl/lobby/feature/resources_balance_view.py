# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/resources_balance_view.py
from __future__ import absolute_import
from functools import partial
from frameworks.wulf import WindowLayer
from gui.impl.gen import R
from gui.impl.pub.view_component import ViewComponent
from gui.impl.wrappers.function_helpers import replaceNoneKwargsModel
from gui.shared.utils import decorators
from gui.shared.utils.scheduled_notifications import SimpleNotifier
from helpers import dependency, time_utils
from holiday_ops.gui.ho_constants import RESOURCES_ORDER
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resource_model import HoResourceModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resources_balance_model import CollectState, HoResourcesBalanceModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_resource_collector_tooltip_model import CollectorTooltipType
from holiday_ops.gui.impl.lobby.dialogs.dialogs import showResourcesConvertDialog
from holiday_ops.gui.impl.lobby.popovers.ho_resources_convert_popover import HOResourcesConvertPopover
from holiday_ops.gui.impl.lobby.states import GladeResourcesState
from holiday_ops.gui.impl.lobby.tooltips.ny_resource_collector_tooltip import NyResourceCollectorTooltip
from holiday_ops.gui.impl.lobby.tooltips.resource_tooltip import ResourceTooltip
from holiday_ops.helpers.ho_resource_collecting_helper import getCollectingCooldownTime, isCollectingAvailable, isExtraCollectingAvailable
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from holiday_ops.processor import ConvertResourcesProcessor
from holiday_ops.skeletons.game_control import IHolidayOpsController
from skeletons.gui.game_control import IWalletController

class ResourcesConvertPopover(HOResourcesConvertPopover):

    def __init__(self, closeClb=None, parentView=None):
        super(ResourcesConvertPopover, self).__init__()
        self.__closeClb = closeClb
        self.__parentView = parentView

    def _onGoToQuests(self):
        super(ResourcesConvertPopover, self)._onGoToQuests()
        if self.__closeClb is not None:
            self.__closeClb()
        return

    def _onGoToRewardKits(self):
        super(ResourcesConvertPopover, self)._onGoToRewardKits()
        if self.__closeClb is not None:
            self.__closeClb()
        return

    @decorators.adisp_process('holidayOps/resourcesConverter')
    def _convert(self, fromResourceType, fromValue, toResourceType, toValue, callback):
        result = yield ConvertResourcesProcessor(fromResourceType, fromValue, toResourceType, toValue, self.__getConfirmator).request()
        callback(result=result)

    @property
    def __getConfirmator(self):
        return partial(showResourcesConvertDialog, parent=self.__parentView, layer=WindowLayer.TOP_WINDOW)


class ResourceBalancePanel(ViewComponent[HoResourcesBalanceModel]):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __wallet = dependency.descriptor(IWalletController)

    def __init__(self, closeClb, isConvertPopoverAvailable=None):
        super(ResourceBalancePanel, self).__init__(model=HoResourcesBalanceModel)
        self.__closeClb = closeClb
        self.__isConvertPopoverAvailable = isConvertPopoverAvailable or (lambda : True)
        self.__notifier = SimpleNotifier(getCollectingCooldownTime, self.__updateCollecting)

    def _finalize(self):
        self.__notifier.stopNotification()
        self.__notifier.clear()
        self.__closeClb = None
        super(ResourceBalancePanel, self)._finalize()
        return

    @property
    def viewModel(self):
        return self.getViewModel()

    def createToolTipContent(self, event, contentID):
        tooltips = R.views.holiday_ops.mono.holiday_ops.tooltips
        if contentID == tooltips.ho_resource_tooltip():
            resourceType = event.getArgument('type')
            return ResourceTooltip(resourceType)
        if contentID == tooltips.ho_resource_collector_tooltip():
            collectorTooltipType = CollectorTooltipType(event.getArgument('type'))
            return NyResourceCollectorTooltip(collectorTooltipType)
        return super(ResourceBalancePanel, self).createToolTipContent(event, contentID)

    def createPopOverContent(self, event):
        return ResourcesConvertPopover(self.__closeClb, self.getParentWindow()) if event.contentID == R.views.holiday_ops.mono.holiday_ops.popovers.ho_resources_convert_popover() and self.__isConvertPopoverAvailable() else super(ResourceBalancePanel, self).createPopOverContent(event)

    def _onLoading(self, *args, **kwargs):
        super(ResourceBalancePanel, self)._onLoading(*args, **kwargs)
        self.__updateResources()

    def _getEvents(self):
        return ((self.viewModel.onCollectResources, self.__onCollectResources),
         (self.viewModel.onGoToResources, self.__onGoToResources),
         (self.__wallet.onWalletStatusChanged, self.__onWalletChanged),
         (self.__hoController.currencies.onBalanceUpdated, self.__onBalanceUpdated))

    def __onCollectResources(self):
        self.__closeClb()
        GladeResourcesState.goTo(instantly=True)

    def __onGoToResources(self):
        self.__onCollectResources()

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

    def __updateResources(self):
        with self.viewModel.transaction() as model:
            self.__updateCollecting(model=model)
            model.setIsWalletAvailable(self.__wallet.isAvailable)
            resources = model.getResources()
            resources.clear()
            for resource in RESOURCES_ORDER:
                amount = self.__hoController.currencies.getResourceBalance(resource.value)
                resourceModel = HoResourceModel()
                resourceModel.setType(resource.value)
                resourceModel.setValue(amount)
                resources.addViewModel(resourceModel)

            resources.invalidate()

    def __onBalanceUpdated(self):
        self.__updateResources()

    def __onWalletChanged(self, _):
        self.viewModel.setIsWalletAvailable(self.__wallet.isAvailable)
