# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_sacks_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_sacks_tooltip_model import HoSacksTooltipModel

class NySacksTooltip(ViewImpl):
    __slots__ = ('__bundleType',)

    def __init__(self, bundleType, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_sacks_tooltip())
        settings.model = HoSacksTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        super(NySacksTooltip, self).__init__(settings)
        self.__bundleType = bundleType

    @property
    def viewModel(self):
        return super(NySacksTooltip, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        super(NySacksTooltip, self)._onLoading(*args, **kwargs)
        with self.viewModel.transaction() as model:
            model.setBundleType(self.__bundleType)
