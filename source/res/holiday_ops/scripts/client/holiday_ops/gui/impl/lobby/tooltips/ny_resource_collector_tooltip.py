# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_resource_collector_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_resource_collector_tooltip_model import HoResourceCollectorTooltipModel
from holiday_ops.helpers.ho_resource_collecting_helper import getCollectingCooldownTime, getAvgResourcesByCollecting
from skeletons.gui.shared import IItemsCache

class NyResourceCollectorTooltip(ViewImpl):
    __slots__ = ()
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_collector_tooltip())
        settings.model = HoResourceCollectorTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        super(NyResourceCollectorTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyResourceCollectorTooltip, self).getViewModel()

    def _onLoading(self, collectorTooltipType, *args, **kwargs):
        super(NyResourceCollectorTooltip, self)._onLoading()
        with self.viewModel.transaction() as model:
            model.setType(collectorTooltipType)
            model.setCooldown(getCollectingCooldownTime())
            model.setBaseCollectAmount(getAvgResourcesByCollecting(forceExtraCollect=False))
            model.setExtraCollectAmount(getAvgResourcesByCollecting(forceExtraCollect=True))
