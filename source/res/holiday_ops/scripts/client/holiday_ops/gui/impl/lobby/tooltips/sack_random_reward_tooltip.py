# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/sack_random_reward_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_sack_random_reward_tooltip_model import HoSackRandomRewardTooltipModel

class SackRandomRewardTooltip(ViewImpl):
    __slots__ = ('__resourceType',)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_sack_random_reward_tooltip(), model=HoSackRandomRewardTooltipModel(), args=args, kwargs=kwargs)
        super(SackRandomRewardTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(SackRandomRewardTooltip, self).getViewModel()

    def _onLoading(self, resourceType):
        with self.viewModel.transaction() as model:
            model.setResourceType(resourceType)
