# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/ho_mastery_rewards.py
from __future__ import absolute_import
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.receiving_rewards_model import ReceivingRewardsModel
from holiday_ops.gui.impl.lobby.gf_notifications.award_notification_base import AwardNotificationBase, fromRawBonusesToBonuses
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import packBonusModelAndTooltipData, getMasteryProgressionBonusPacker
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator

class HOMasteryRewards(AwardNotificationBase):

    def __init__(self, resId, *args, **kwargs):
        model = ReceivingRewardsModel()
        super(HOMasteryRewards, self).__init__(resId, model, *args, **kwargs)
        self.__rewards = []

    @property
    def viewModel(self):
        return super(HOMasteryRewards, self).getViewModel()

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(HOMasteryRewards, self).createToolTip(event)

    def _onLoading(self, *args, **kwargs):
        data = self._getPayload()
        self.__rewards = fromRawBonusesToBonuses(data.get('bonuses', {}))
        super(HOMasteryRewards, self)._onLoading(*args, **kwargs)

    def _finalize(self):
        self.__rewards = []
        super(HOMasteryRewards, self)._finalize()

    def _update(self):
        self.__setRewards()

    def __setRewards(self):
        with self.getViewModel().transaction() as model:
            rewardsList = model.hugeRewards.getItems()
            rewardsList.clear()
            self._tooltips.clear()
            packBonusModelAndTooltipData(self.__rewards, rewardsList, getMasteryProgressionBonusPacker(), self._tooltips)
            model.setIsPopUp(self._isPopUp)
