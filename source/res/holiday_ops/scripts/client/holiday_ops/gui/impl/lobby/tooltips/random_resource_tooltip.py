# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/random_resource_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_random_resource_tooltip_model import HoRandomResourceTooltipModel

class RandomResourceTooltip(ViewImpl):

    def __init__(self, *args):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_random_resource_tooltip(), model=HoRandomResourceTooltipModel(), args=args)
        super(RandomResourceTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(RandomResourceTooltip, self).getViewModel()

    def _onLoading(self, resourceValue, isShownFromStore):
        super(RandomResourceTooltip, self)._onLoading()
        with self.viewModel.transaction() as model:
            model.setResourceValue(resourceValue)
            model.setIsShownFromStore(isShownFromStore)
