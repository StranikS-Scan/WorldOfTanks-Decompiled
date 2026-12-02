# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ho_economic_bonus_simple_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_economic_bonus_simple_tooltip_model import HoEconomicBonusSimpleTooltipModel

class HOEconomicBonusSimpleTooltip(ViewImpl):

    def __init__(self, header, body):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_economic_bonus_simple_tooltip())
        settings.model = HoEconomicBonusSimpleTooltipModel()
        self.__header = header
        self.__body = body
        super(HOEconomicBonusSimpleTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(HOEconomicBonusSimpleTooltip, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        super(HOEconomicBonusSimpleTooltip, self)._onLoading()
        with self.viewModel.transaction() as model:
            model.setHeader(self.__header)
            model.setBody(self.__body)
