# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_market_lack_the_res_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_market_lack_the_res_tooltip_model import HoMarketLackTheResTooltipModel
from holiday_ops.skeletons.game_control import IHolidayOpsController

class NyMarketLackTheResTooltip(ViewImpl):
    __slots__ = ()
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_market_lack_the_res_tooltip())
        settings.model = HoMarketLackTheResTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        super(NyMarketLackTheResTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyMarketLackTheResTooltip, self).getViewModel()

    def _onLoading(self, resourceType, price):
        currentAmountOfCertainResourceType = self.__hoController.currencies.getResourceBalance(resourceType)
        with self.viewModel.transaction() as model:
            model.setResourceType(resourceType)
            model.setShortageValue(price - currentAmountOfCertainResourceType)
