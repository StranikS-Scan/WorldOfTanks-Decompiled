# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/notifications/ho_piggy_bank_single_reward_model.py
from gui.impl.wrappers.user_list_model import UserListModel
from gui.impl.gen.view_models.common.notification_base_model import NotificationBaseModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_reward_notification_model import HoRewardNotificationModel

class HoPiggyBankSingleRewardModel(NotificationBaseModel):
    __slots__ = ('onStylePreview', 'onGoToFriends')

    def __init__(self, properties=4, commands=2):
        super(HoPiggyBankSingleRewardModel, self).__init__(properties=properties, commands=commands)

    @property
    def rewards(self):
        return self._getViewModel(1)

    @staticmethod
    def getRewardsType():
        return HoRewardNotificationModel

    def getIsButtonDisabled(self):
        return self._getBool(2)

    def setIsButtonDisabled(self, value):
        self._setBool(2, value)

    def getIsStyle(self):
        return self._getBool(3)

    def setIsStyle(self, value):
        self._setBool(3, value)

    def _initialize(self):
        super(HoPiggyBankSingleRewardModel, self)._initialize()
        self._addViewModelProperty('rewards', UserListModel())
        self._addBoolProperty('isButtonDisabled', False)
        self._addBoolProperty('isStyle', False)
        self.onStylePreview = self._addCommand('onStylePreview')
        self.onGoToFriends = self._addCommand('onGoToFriends')
