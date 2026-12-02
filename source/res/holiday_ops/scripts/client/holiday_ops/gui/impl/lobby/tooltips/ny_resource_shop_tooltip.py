# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_resource_shop_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_resource_shop_tooltip_model import HoResourceShopTooltipModel
from holiday_ops.skeletons.game_control import IHolidayOpsController

class NyResourceShopTooltip(ViewImpl):
    __slots__ = ()

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_shop_tooltip())
        settings.model = HoResourceShopTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        super(NyResourceShopTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyResourceShopTooltip, self).getViewModel()

    def _onLoading(self, resourceType):
        super(NyResourceShopTooltip, self)._onLoading()
        value = dependency.instance(IHolidayOpsController).currencies.getResourceBalance(resourceType)
        with self.viewModel.transaction() as model:
            model.resource.setType(resourceType)
            model.resource.setValue(value)
