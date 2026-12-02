# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/purchase_dialog_view.py
from __future__ import absolute_import
import logging
import typing
from advent_calendar.gui.impl.lobby.feature.purchase_dialog_view import BasePurchaseDialogView
from advent_calendar_ho.gui.impl.gen.view_models.views.lobby.components.resource import Resource as ResourceModel
from advent_calendar_ho.gui.impl.gen.view_models.views.lobby.purchase_dialog_model import PurchaseDialogModel
from advent_calendar_ho.gui.impl.lobby.feature.resources_balance_view import ResourceBalancePanel
from gui.impl.gen import R
from gui.impl.pub.dialog_window import DialogButtons
from gui.impl.pub.view_component import ViewComponent
from gui.impl.wrappers.function_helpers import replaceNoneKwargsModel
from gui.shared.event_dispatcher import showLootBoxEntry
from helpers import dependency
from holiday_ops.gui.impl.lobby.tooltips.resource_tooltip import ResourceTooltip
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import Resource
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common.ho_constants import HOCurrency
from shared_utils import first
if typing.TYPE_CHECKING:
    from typing import Callable, Dict
_logger = logging.getLogger(__name__)

class PurchaseDialogView(BasePurchaseDialogView[PurchaseDialogModel]):
    _BALANCE_PANEL_RESOURCE = 'coui://holiday_ops/gui/gameface/_dist/production/mono/plugins/holiday_ops/balance_panel/balance_panel.js'
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, dayId, price, currencyProvider):
        super(PurchaseDialogView, self).__init__(dayId, price, currencyProvider, layoutID=R.views.advent_calendar_ho.mono.lobby.purchase_dialog_view(), model=PurchaseDialogModel)

    @property
    def viewModel(self):
        return self.getViewModel()

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_tooltip():
            resourceType = event.getArgument('type')
            return ResourceTooltip(resourceType)
        return super(PurchaseDialogView, self).createToolTipContent(event, contentID)

    def _getEvents(self):
        return super(PurchaseDialogView, self)._getEvents() + ((self.viewModel.onAccept, self._onAccept),
         (self.viewModel.onCancel, self._onClose),
         (self.viewModel.onSwitchToBoxes, self.__onOpenBoxes),
         (self.viewModel.resources.onSwitchResource, self.__onSwitchResource))

    def _getChildComponents(self):
        return {R.aliases.holiday_ops.default.BalancePanel(): lambda : ResourceBalancePanel(self._onClose)}

    def _fillModel(self):
        with self.viewModel.transaction() as tx:
            tx.setDayId(self._dayId)
            tx.setIsWalletAvailable(self._wallet.isAvailable)
            tx.setBalancePluginPath(self._BALANCE_PANEL_RESOURCE)
            resources = tx.resources.getResources()
            resources.clear()
            for currency in HOCurrency.ALL:
                resourceModel = ResourceModel()
                resourceModel.setType(currency)
                resourceModel.setTooltipContentId(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_tooltip())
                resources.addViewModel(resourceModel)

            resources.invalidate()
            self._updatePrice(model=tx)

    @replaceNoneKwargsModel
    def _updatePrice(self, model=None):
        if self._currency:
            model.resources.setCurrentResource(self._currency.code)
            model.resources.setPrice(self._price)
            model.resources.setNotEnoughResource(self._price > self._currencyProvider.getBalance(self._currency.code))

    def __onSwitchResource(self, args):
        resourceValue = args.get('resource', '')
        if not resourceValue:
            _logger.error('Argument - "resource" is omitted for command - "onSwitchResource"')
            return
        resource = first((item for item in Resource if item.value == resourceValue))
        self._currency = self._currencyProvider.getCurrency(resource.value if resource else Resource.CRYSTAL.value)
        _logger.info('Switching to resource with name=%s, required resource=%s', self._currency.code, resourceValue)
        self._updatePrice()

    def __onOpenBoxes(self):
        self._setResult(DialogButtons.CANCEL)
        self.destroyWindow()
        showLootBoxEntry()
