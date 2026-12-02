# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/dialogs/marketplace/market_purchase_dialog.py
from __future__ import absolute_import
from functools import partial
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resource_model import HoResourceModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.dialogs.marketplace.market_purchase_dialog_model import MarketPurchaseDialogModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import Resource
from gui.impl.lobby.dialogs.full_screen_dialog_view import FullScreenDialogBaseView
from holiday_ops.gui.impl.lobby.marketplace import getMarketRewards, bonusChecker, getKitName
from holiday_ops.gui.impl.lobby.tooltips.ny_market_lack_the_res_tooltip import NyMarketLackTheResTooltip
from holiday_ops.gui.impl.lobby.tooltips.resource_tooltip import ResourceTooltip
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator
from gui.impl.pub.dialog_window import DialogButtons
from helpers import dependency
from holiday_ops.helpers.ho_marketplace_helper import getHOMarketplaceConfig, calcMarketplaceItemDiscount
from holiday_ops.gui.ho_constants import RESOURCES_ORDER
from holiday_ops.skeletons.game_control import IHolidayOpsController
from shared_utils import nextTick
from skeletons.gui.game_control import IWalletController
from skeletons.gui.shared import IItemsCache

class MarketPurchaseDialogView(FullScreenDialogBaseView):
    __slots__ = ('_tooltips', '__yearName', '__resource', '__kitId')
    _itemsCache = dependency.descriptor(IItemsCache)
    _hoController = dependency.descriptor(IHolidayOpsController)
    _wallet = dependency.descriptor(IWalletController)

    def __init__(self, yearName, kitId, resource, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.dialogs.marketplace.market_purchase_dialog())
        settings.args = args
        settings.kwargs = kwargs
        settings.model = MarketPurchaseDialogModel()
        self._tooltips = {}
        self.__yearName = yearName
        self.__resource = resource
        self.__kitId = kitId
        super(MarketPurchaseDialogView, self).__init__(settings)

    @property
    def viewModel(self):
        return super(MarketPurchaseDialogView, self).getViewModel()

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(MarketPurchaseDialogView, self).createToolTip(event)

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_market_lack_the_res_tooltip():
            return NyMarketLackTheResTooltip(str(event.getArgument('resourceType')), int(event.getArgument('price')))
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_tooltip():
            resourceType = event.getArgument('type')
            return ResourceTooltip(resourceType)
        return super(MarketPurchaseDialogView, self).createToolTipContent(event, contentID)

    def _onLoading(self, *args, **kwargs):
        super(MarketPurchaseDialogView, self)._onLoading(args, kwargs)
        prevNYLevel = self._itemsCache.items.festivity.getPrevHOLevel(self.__yearName)
        config = getHOMarketplaceConfig()
        item = config.getCategoryItem(self.__yearName, self.__kitId)
        if item is None:
            return
        else:
            kitRewards = getMarketRewards(item, isMerge=True)
            self.__updateBalance()
            with self.viewModel.transaction() as model:
                rewards = model.getRewards()
                rewards.clear()
                for index, (bonus, tooltip) in enumerate(kitRewards):
                    tooltipId = str(index)
                    bonus.setTooltipId(tooltipId)
                    bonus.setIndex(index)
                    self._tooltips[tooltipId] = tooltip
                    rewards.addViewModel(bonus)

                rewards.invalidate()
                model.setCollectionNameAndYear('{}_{}'.format(getKitName(item), self.__yearName))
                model.setPrice(item.getPrice())
                discount = calcMarketplaceItemDiscount(item, self.__yearName)
                model.setPriceWithDiscount(item.getTotalPrice(bonusChecker, prevNYLevel, discount=discount))
                model.setResourceType(self.__resource.value)
                model.setIsWalletAvailable(self._wallet.isAvailable)
            return

    def _onLoaded(self, *args, **kwargs):
        super(MarketPurchaseDialogView, self)._onLoaded(*args, **kwargs)
        nextTick(partial(self.__onNyStateUpdated))()

    def _finalize(self):
        self._tooltips.clear()
        super(MarketPurchaseDialogView, self)._finalize()

    def _subscribe(self):
        super(MarketPurchaseDialogView, self)._subscribe()
        self.viewModel.onAccept += self._onAccept
        self.viewModel.onCancel += self._onCancel
        self._hoController.onStateChanged += self.__onNyStateUpdated
        self._hoController.currencies.onBalanceUpdated += self.__onBalanceUpdated
        self._wallet.onWalletStatusChanged += self.__onWalletStatusChanged

    def _unsubscribe(self):
        self.viewModel.onAccept -= self._onAccept
        self.viewModel.onCancel -= self._onCancel
        self._hoController.onStateChanged -= self.__onNyStateUpdated
        self._hoController.currencies.onBalanceUpdated -= self.__onBalanceUpdated
        self._wallet.onWalletStatusChanged -= self.__onWalletStatusChanged
        super(MarketPurchaseDialogView, self)._unsubscribe()

    def __updateBalance(self):
        with self.viewModel.transaction() as model:
            resources = model.getResources()
            resources.clear()
            for res in RESOURCES_ORDER:
                resourceViewModel = HoResourceModel()
                resourceViewModel.setType(res.value)
                resourceViewModel.setValue(self._hoController.currencies.getResourceBalance(res.value))
                resources.addViewModel(resourceViewModel)

            resources.invalidate()

    def __onBalanceUpdated(self):
        self.__updateBalance()

    def __onWalletStatusChanged(self, _):
        with self.viewModel.transaction() as model:
            model.setIsWalletAvailable(self._wallet.isAvailable)

    def _onAccept(self):
        self._setResult(DialogButtons.SUBMIT)

    def _onCancel(self):
        self._setResult(DialogButtons.CANCEL)

    def __onNyStateUpdated(self):
        if not self._hoController.isEnabled():
            self.destroyWindow()
