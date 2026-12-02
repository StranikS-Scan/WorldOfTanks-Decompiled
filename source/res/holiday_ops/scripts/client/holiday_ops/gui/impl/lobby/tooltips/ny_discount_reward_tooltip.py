# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_discount_reward_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_discount_reward_tooltip_model import HoDiscountRewardTooltipModel
from holiday_ops.variadic_discount import VariadicDiscount

class NyDiscountRewardTooltip(ViewImpl):
    __slots__ = ()

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_discount_reward_tooltip())
        settings.model = HoDiscountRewardTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        super(NyDiscountRewardTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyDiscountRewardTooltip, self).getViewModel()

    def _initialize(self, variadicID, discount, isCurrentProgressionCompleted):
        variadicDiscount = VariadicDiscount(variadicID)
        with self.viewModel.transaction() as tx:
            tx.setLevel(variadicDiscount.getTankLevel())
            tx.setDiscount(discount)
            tx.setIsCurrentProgressionCompleted(isCurrentProgressionCompleted)
            selectedVehicle = variadicDiscount.getSelectedVehicle()
            if selectedVehicle:
                tx.setSelectedVehicle(selectedVehicle.userName)
