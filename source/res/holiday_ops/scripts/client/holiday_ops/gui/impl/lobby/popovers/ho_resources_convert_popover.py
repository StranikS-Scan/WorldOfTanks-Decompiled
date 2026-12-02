# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/popovers/ho_resources_convert_popover.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui import SystemMessages
from gui.impl import backport
from gui.impl.gen.resources import R
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resource_model import HoResourceModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.popovers.ho_resources_convert_popover_model import HoResourcesConvertPopoverModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_resource_converter_info_tooltip_model import ConverterInfoTooltipType
from gui.impl.lobby.user_missions.hub.hub_view import DailyTabs
from holiday_ops.gui.impl.lobby.tooltips.ny_resource_converter_info_tooltip import NyResourceConverterInfoTooltip
from holiday_ops.helpers.holiday_ops_helper import getRewardKitsCount
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundsManager
from gui.impl.pub import PopOverViewImpl
from gui.impl.wrappers.function_helpers import replaceNoneKwargsModel
from gui.server_events.events_dispatcher import showDailyQuests
from gui.shared import g_eventBus
from gui.shared.event_dispatcher import showLootBoxEntry, showLootBoxBuyWindow
from gui.shared.gui_items.loot_box import NewYearLootBoxes
from gui.shared.utils import decorators
from helpers import dependency
from holiday_ops.gui.ho_constants import RESOURCES_ORDER
from holiday_ops.gui.shared.events import ResourcesConverterPopup
from holiday_ops.processor import ConvertResourcesProcessor
from holiday_ops.skeletons.game_control import IHolidayOpsController
from skeletons.gui.game_control import IWalletController
from skeletons.gui.game_control import ILootBoxSystemController

class HOResourcesConvertPopover(PopOverViewImpl):
    __slots__ = ()
    __hoController = dependency.descriptor(IHolidayOpsController)
    __wallet = dependency.descriptor(IWalletController)
    __lootBoxes = dependency.descriptor(ILootBoxSystemController)

    def __init__(self):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.popovers.ho_resources_convert_popover())
        settings.model = HoResourcesConvertPopoverModel()
        super(HOResourcesConvertPopover, self).__init__(settings)

    @property
    def viewModel(self):
        return super(HOResourcesConvertPopover, self).getViewModel()

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_converter_info_tooltip():
            tooltipType = ConverterInfoTooltipType(event.getArgument('tooltipType'))
            return NyResourceConverterInfoTooltip(tooltipType)
        return super(HOResourcesConvertPopover, self).createToolTipContent(event, contentID)

    def _initialize(self, *args, **kwargs):
        super(HOResourcesConvertPopover, self)._initialize()
        g_eventBus.handleEvent(ResourcesConverterPopup(eventType=ResourcesConverterPopup.SHOW))

    def _onLoading(self, *args, **kwargs):
        super(HOResourcesConvertPopover, self)._onLoading(*args, **kwargs)
        with self.viewModel.transaction() as model:
            self.__updateAvailableResources(model=model)
            self.__updateBoxesAvailability()
            convertRate = model.convertRate
            initialValueCoeff, receivedValueCoeff = self.__hoController.currencies.getResourceConverterCoefficients()
            convertRate.setFrom(initialValueCoeff)
            convertRate.setTo(receivedValueCoeff)
            model.setIsWalletAvailable(self.__wallet.isAvailable)
            model.setResourceTypeFrom(self.__hoController.getResourceTypeFrom())
            model.setResourceTypeTo(self.__hoController.getResourceTypeTo())

    def _finalize(self):
        g_eventBus.handleEvent(ResourcesConverterPopup(eventType=ResourcesConverterPopup.HIDE))
        super(HOResourcesConvertPopover, self)._finalize()

    def _getEvents(self):
        return ((self.viewModel.onConvertClick, self.__onConvertClick),
         (self.viewModel.onGoToQuests, self._onGoToQuests),
         (self.viewModel.onGoToRewardKits, self._onGoToRewardKits),
         (self.viewModel.onChangeResourcesType, self.__onChangeResourcesType),
         (self.__wallet.onWalletStatusChanged, self.__updateWallet),
         (self.__lootBoxes.onStatusChanged, self.__updateBoxesAvailability),
         (self.__lootBoxes.onBoxesAvailabilityChanged, self.__updateBoxesAvailability),
         (self.__hoController.currencies.onBalanceUpdated, self.__updateAvailableResources))

    def _onGoToQuests(self):
        showDailyQuests(subTab=DailyTabs.QUESTS)

    def _onGoToRewardKits(self):
        if getRewardKitsCount():
            showLootBoxEntry()
        else:
            showLootBoxBuyWindow(NewYearLootBoxes.PREMIUM)

    def __onConvertClick(self, args):
        fromResourceType = args.get('fromResource')
        toResourceType = args.get('toResource')
        toValue = int(args.get('value'))
        fromValue = int(self.__hoController.currencies.calculateInitialValueByReceived(toValue))
        self._convert(fromResourceType, fromValue, toResourceType, toValue, callback=self.__checkConvertResult)
        self.destroyWindow()

    @decorators.adisp_process('holidayOps/resourcesConverter')
    def _convert(self, fromResourceType, fromValue, toResourceType, toValue, callback):
        result = yield ConvertResourcesProcessor(fromResourceType, fromValue, toResourceType, toValue).request()
        callback(result=result)

    @staticmethod
    def __checkConvertResult(result):
        if result.success:
            HolidayOpsSoundsManager.playEvent(backport.sound(R.sounds.hangar_newyear_level_points_anim()))
        elif result.userMsg:
            SystemMessages.pushI18nMessage(result.userMsg, type=result.sysMsgType)

    @replaceNoneKwargsModel
    def __updateAvailableResources(self, model=None):
        availableResources = model.getAvailableResources()
        availableResources.clear()
        for resource in RESOURCES_ORDER:
            amount = self.__hoController.currencies.getResourceBalance(resource.value)
            resourceModel = HoResourceModel()
            resourceModel.setType(resource.value)
            resourceModel.setValue(amount)
            availableResources.addViewModel(resourceModel)

        availableResources.invalidate()

    def __updateWallet(self, *args):
        self.viewModel.setIsWalletAvailable(self.__wallet.isAvailable)

    def __onChangeResourcesType(self, args):
        resourceFrom = args.get('resourceFrom')
        resourceTo = args.get('resourceTo')
        if resourceFrom not in [ res.value for res in RESOURCES_ORDER ] or resourceTo not in [ res.value for res in RESOURCES_ORDER ]:
            return
        self.__hoController.setResourceTypeFrom(resourceFrom)
        self.__hoController.setResourceTypeTo(resourceTo)

    def __updateBoxesAvailability(self):
        self.viewModel.setIsBoxesAvailable(self.__lootBoxes.isAvailable(NewYearLootBoxes.PREMIUM))
