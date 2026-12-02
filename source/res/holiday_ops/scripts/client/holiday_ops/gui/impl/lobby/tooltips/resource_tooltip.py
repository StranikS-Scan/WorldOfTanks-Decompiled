# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/resource_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_resource_tooltip_model import HoResourceTooltipModel
from holiday_ops.helpers.ho_resource_collecting_helper import getResourceCollectings
from holiday_ops.skeletons.game_control import IHolidayOpsController

class ResourceTooltip(ViewImpl):
    __slots__ = ()

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_tooltip(), model=HoResourceTooltipModel(), args=args, kwargs=kwargs)
        super(ResourceTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(ResourceTooltip, self).getViewModel()

    def _onLoading(self, resourceType, *args, **kwargs):
        super(ResourceTooltip, self)._onLoading()
        value = dependency.instance(IHolidayOpsController).currencies.getResourceBalance(resourceType)
        with self.viewModel.transaction() as model:
            model.setFirstCollectAmount(getResourceCollectings(resourceType=resourceType, isExtraCollect=False))
            model.setSecondCollectAmount(getResourceCollectings(resourceType=resourceType, isExtraCollect=True))
            model.resource.setType(resourceType)
            model.resource.setValue(value)
