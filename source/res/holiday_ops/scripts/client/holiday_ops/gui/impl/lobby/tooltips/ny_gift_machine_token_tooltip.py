# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_gift_machine_token_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_gift_machine_token_tooltip_model import HoGiftMachineTokenTooltipModel
from holiday_ops.skeletons.game_control import IHolidayOpsController

class NyGiftMachineTokenTooltip(ViewImpl):
    __slots__ = ()

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip())
        settings.model = HoGiftMachineTokenTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        super(NyGiftMachineTokenTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyGiftMachineTokenTooltip, self).getViewModel()

    def _initialize(self, *args, **kwargs):
        super(NyGiftMachineTokenTooltip, self)._initialize()
        _hoController = dependency.instance(IHolidayOpsController)
        with self.viewModel.transaction() as tx:
            tx.setTokenCount(_hoController.currencies.getCoinsCount())
