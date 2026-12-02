# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ho_surprise_banner_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings, ViewModel
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_surprise_banner_tooltip_model import HoSurpriseBannerTooltipModel

class HOSurpriseBannerTooltip(ViewImpl):

    def __init__(self, isActiveState):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_surprise_banner_tooltip())
        settings.model = HoSurpriseBannerTooltipModel()
        self.__isActiveState = isActiveState
        super(HOSurpriseBannerTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(HOSurpriseBannerTooltip, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        super(HOSurpriseBannerTooltip, self)._onLoading()
        with self.viewModel.transaction() as model:
            model.setIsActiveState(self.__isActiveState)
