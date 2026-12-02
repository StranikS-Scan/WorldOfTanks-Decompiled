# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_resource_converter_info_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_resource_converter_info_tooltip_model import HoResourceConverterInfoTooltipModel, ConverterInfoTooltipType
from holiday_ops.skeletons.game_control import IHolidayOpsController

class NyResourceConverterInfoTooltip(ViewImpl):
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_converter_info_tooltip())
        settings.model = HoResourceConverterInfoTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        super(NyResourceConverterInfoTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyResourceConverterInfoTooltip, self).getViewModel()

    def _onLoading(self, tooltipType, *args, **kwargs):
        super(NyResourceConverterInfoTooltip, self)._onLoading()
        initialValueCoeff, receivedValueCoeff = self.__hoController.currencies.getResourceConverterCoefficients()
        multiple = initialValueCoeff if tooltipType == ConverterInfoTooltipType.FROM else receivedValueCoeff
        with self.viewModel.transaction() as model:
            model.setTooltipType(tooltipType)
            model.setMultiple(multiple)
