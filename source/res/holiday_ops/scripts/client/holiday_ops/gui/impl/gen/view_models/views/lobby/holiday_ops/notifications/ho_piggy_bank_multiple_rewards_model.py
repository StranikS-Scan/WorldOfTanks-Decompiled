# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/notifications/ho_piggy_bank_multiple_rewards_model.py
from gui.impl.wrappers.user_list_model import UserListModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_piggy_bank_single_reward_model import HoPiggyBankSingleRewardModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_reward_notification_model import HoRewardNotificationModel

class HoPiggyBankMultipleRewardsModel(HoPiggyBankSingleRewardModel):
    __slots__ = ()

    def __init__(self, properties=5, commands=2):
        super(HoPiggyBankMultipleRewardsModel, self).__init__(properties=properties, commands=commands)

    @property
    def additionalRewards(self):
        return self._getViewModel(4)

    @staticmethod
    def getAdditionalRewardsType():
        return HoRewardNotificationModel

    def _initialize(self):
        super(HoPiggyBankMultipleRewardsModel, self)._initialize()
        self._addViewModelProperty('additionalRewards', UserListModel())
