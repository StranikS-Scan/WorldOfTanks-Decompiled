# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/dialogs/gift_machine/gift_machine_token_purchase_dialog.py
from __future__ import absolute_import
from adisp import adisp_process
from frameworks.wulf import ViewSettings
from gui import SystemMessages
from gui.impl.gen import R
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resource_model import HoResourceModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.dialogs.gift_machine.gift_machine_coin_purchase_dialog_model import GiftMachineCoinPurchaseDialogModel, DialogState
from holiday_ops.gui.impl.lobby.tooltips.resource_tooltip import ResourceTooltip
from gui.impl.pub import ViewImpl
from gui.shared.notifications import NotificationPriorityLevel
from gui.shared.view_helpers.blur_manager import CachedBlur
from helpers import dependency
from holiday_ops.gui.ho_constants import RESOURCES_ORDER
from holiday_ops.helpers.gift_machine_helper import getCoinPrice
from holiday_ops.processor import BuyHOCoinProcessor
from holiday_ops.skeletons.game_control import IHolidayOpsController
from skeletons.gui.game_control import IWalletController

class GiftMachineCoinPurchaseDialogView(ViewImpl):
    __hoController = dependency.descriptor(IHolidayOpsController)
    _wallet = dependency.descriptor(IWalletController)

    def __init__(self, layoutID, resourceType, amount, *args, **kwargs):
        settings = ViewSettings(layoutID, model=GiftMachineCoinPurchaseDialogModel(), args=args, kwargs=kwargs)
        self.__blur = None
        self.__resourceType = resourceType
        self.__amount = amount
        super(GiftMachineCoinPurchaseDialogView, self).__init__(settings)
        return

    def _initialize(self, *args, **kwargs):
        super(GiftMachineCoinPurchaseDialogView, self)._initialize(*args, **kwargs)
        window = self.getParentWindow()
        self.__blur = CachedBlur(enabled=True, ownLayer=window.layer - 1)

    @property
    def viewModel(self):
        return super(GiftMachineCoinPurchaseDialogView, self).getViewModel()

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_tooltip():
            resourceType = event.getArgument('type')
            return ResourceTooltip(resourceType)
        return super(GiftMachineCoinPurchaseDialogView, self).createToolTipContent(event, contentID)

    def _getEvents(self):
        events = super(GiftMachineCoinPurchaseDialogView, self)._getEvents()
        return events + ((self.viewModel.onAccept, self._onAccept),
         (self.viewModel.onCancel, self._onCancel),
         (self._wallet.onWalletStatusChanged, self.__updateWalletStatus),
         (self.__hoController.currencies.onBalanceUpdated, self.__onBalanceUpdated))

    def _onLoading(self, *args, **kwargs):
        super(GiftMachineCoinPurchaseDialogView, self)._onLoading(args, kwargs)
        with self.viewModel.transaction() as model:
            model.setDialogState(DialogState.DEFAULT)
            model.setTokenAmount(self.__amount)
            model.price.setType(self.__resourceType)
            model.price.setValue(getCoinPrice() * self.__amount)
            self.__updateBalance(model.getResources())
            self.__updateWalletStatus()

    def _finalize(self):
        self.__blur.fini()
        super(GiftMachineCoinPurchaseDialogView, self)._finalize()

    def _onAccept(self):
        self.viewModel.setDialogState(DialogState.PURCHASING)
        self.__buyCoins()

    def _onCancel(self):
        self.destroyWindow()

    def __onBalanceUpdated(self):
        self.__updateBalance(self.viewModel.getResources())

    def __updateBalance(self, model):
        model.clear()
        for res in RESOURCES_ORDER:
            amount = self.__hoController.currencies.getResourceBalance(res.value)
            resourceModel = HoResourceModel()
            resourceModel.setType(res.value)
            resourceModel.setValue(amount)
            model.addViewModel(resourceModel)

        model.invalidate()

    def __updateWalletStatus(self, *args):
        self.viewModel.setIsWalletAvailable(self._wallet.isAvailable)

    @adisp_process
    def __buyCoins(self):
        result = yield BuyHOCoinProcessor(self.__resourceType, self.__amount).request()
        if result.userMsg:
            SystemMessages.pushMessage(result.userMsg, type=result.sysMsgType, priority=NotificationPriorityLevel.MEDIUM)
        if result.success:
            self.destroyWindow()
        else:
            self.viewModel.setDialogState(DialogState.ERROR)
