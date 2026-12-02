# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_market_card_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_market_card_tooltip_model import HoMarketCardTooltipModel
from holiday_ops.gui.impl.lobby.marketplace import bonusChecker
from holiday_ops.helpers.ho_marketplace_helper import getHOMarketplaceConfig, calcMarketplaceItemDiscount
from holiday_ops.skeletons.game_control import IHolidayOpsController
from skeletons.gui.shared import IItemsCache

class NyMarketCardTooltip(ViewImpl):
    __slots__ = ()
    __itemsCache = dependency.descriptor(IItemsCache)
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_market_card_tooltip())
        settings.model = HoMarketCardTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        super(NyMarketCardTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyMarketCardTooltip, self).getViewModel()

    def _onLoading(self, kitState, kitName, yearName, kitIdx, resourceType, prevNYLevel, currentToysCount, totalToysCount):
        config = getHOMarketplaceConfig()
        item = config.getCategoryItem(yearName, kitIdx)
        with self.viewModel.transaction() as model:
            model.setKitState(kitState)
            model.setKitName(kitName)
            model.setCurrentTabName(yearName)
            prevNYLevel = self.__itemsCache.items.festivity.getPrevHOLevel(yearName)
            discount = calcMarketplaceItemDiscount(item, yearName)
            priceWithDiscount = item.getTotalPrice(bonusChecker, prevNYLevel, discount)
            balance = self.__hoController.currencies.getResourceBalance(resourceType)
            model.setPrice(item.getPrice())
            model.setPriceWithDiscount(priceWithDiscount)
            model.setDiscount(discount)
            model.setNotEnoughResource(priceWithDiscount > balance)
            model.setPrevNYLevel(prevNYLevel)
            model.setCurrentToysCount(currentToysCount)
            model.setTotalToysCount(totalToysCount)
