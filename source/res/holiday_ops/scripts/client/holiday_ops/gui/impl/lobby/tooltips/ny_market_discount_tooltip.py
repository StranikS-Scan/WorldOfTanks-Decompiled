# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_market_discount_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_market_discount_tooltip_model import HoMarketDiscountTooltipModel

class NyMarketDiscountTooltip(ViewImpl):
    __slots__ = ()

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_market_discount_tooltip())
        settings.model = HoMarketDiscountTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        super(NyMarketDiscountTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyMarketDiscountTooltip, self).getViewModel()

    def _onLoading(self, discount, collection, year, prevNYLevel, currentToys, totalToys):
        with self.viewModel.transaction() as model:
            model.setDiscount(discount)
            model.setCollection(collection)
            model.setYear(year)
            model.setPrevNYLevel(prevNYLevel)
            model.setCurrentToysCount(currentToys)
            model.setTotalToysCount(totalToys)
