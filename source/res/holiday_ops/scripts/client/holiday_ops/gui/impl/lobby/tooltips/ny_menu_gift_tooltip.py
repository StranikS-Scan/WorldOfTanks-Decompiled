# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_menu_gift_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_menu_gift_tooltip_model import HoMenuGiftTooltipModel
from holiday_ops.skeletons.game_control import IHolidayOpsController

class NyMenuGiftTooltip(ViewImpl):
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_menu_gift_tooltip(), model=HoMenuGiftTooltipModel())
        super(NyMenuGiftTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyMenuGiftTooltip, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        with self.viewModel.transaction() as model:
            model.setCoinsCount(self.__hoController.currencies.getCoinsCount())
