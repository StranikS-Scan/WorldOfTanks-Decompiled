# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_replacement_timer_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import time_utils
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_replacement_timer_tooltip_model import HoReplacementTimerTooltipModel

class NyReplacementTimerTooltip(ViewImpl):
    __slots__ = ('__isAvailable', '__isFinished')

    def __init__(self, isAvailable, isFinished):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_replacement_timer_tooltip())
        settings.model = HoReplacementTimerTooltipModel()
        super(NyReplacementTimerTooltip, self).__init__(settings)
        self.__isAvailable = isAvailable
        self.__isFinished = isFinished

    @property
    def viewModel(self):
        return super(NyReplacementTimerTooltip, self).getViewModel()

    def _onLoaded(self, *args, **kwargs):
        super(NyReplacementTimerTooltip, self)._onLoaded()
        self.viewModel.setTimeTill(time_utils.getDayTimeLeft())
        self.viewModel.setIsAvailable(self.__isAvailable)
        self.viewModel.setIsFinished(self.__isFinished)
