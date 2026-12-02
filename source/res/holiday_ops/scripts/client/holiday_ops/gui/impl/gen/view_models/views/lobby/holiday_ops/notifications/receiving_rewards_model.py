# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/notifications/receiving_rewards_model.py
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import ButtonActionType
from gui.impl.wrappers.user_list_model import UserListModel
from gui.impl.gen.view_models.common.notification_base_model import NotificationBaseModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_reward_notification_model import HoRewardNotificationModel

class ReceivingRewardsModel(NotificationBaseModel):
    __slots__ = ('onClick',)

    def __init__(self, properties=6, commands=1):
        super(ReceivingRewardsModel, self).__init__(properties=properties, commands=commands)

    @property
    def rewards(self):
        return self._getViewModel(1)

    @staticmethod
    def getRewardsType():
        return HoRewardNotificationModel

    @property
    def hugeRewards(self):
        return self._getViewModel(2)

    @staticmethod
    def getHugeRewardsType():
        return HoRewardNotificationModel

    def getIsButtonDisabled(self):
        return self._getBool(3)

    def setIsButtonDisabled(self, value):
        self._setBool(3, value)

    def getLevel(self):
        return self._getNumber(4)

    def setLevel(self, value):
        self._setNumber(4, value)

    def getButtonAction(self):
        return ButtonActionType(self._getString(5))

    def setButtonAction(self, value):
        self._setString(5, value.value)

    def _initialize(self):
        super(ReceivingRewardsModel, self)._initialize()
        self._addViewModelProperty('rewards', UserListModel())
        self._addViewModelProperty('hugeRewards', UserListModel())
        self._addBoolProperty('isButtonDisabled', False)
        self._addNumberProperty('level', 0)
        self._addStringProperty('buttonAction')
        self.onClick = self._addCommand('onClick')
