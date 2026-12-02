# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/atmosphere_level_up_model.py
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import ButtonActionType
from frameworks.wulf import ViewModel
from gui.impl.wrappers.user_list_model import UserListModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.reward_item_model import RewardItemModel

class AtmosphereLevelUpModel(ViewModel):
    __slots__ = ('onClose', 'onAction', 'onStylePreview', 'onGoToHangar')

    def __init__(self, properties=5, commands=4):
        super(AtmosphereLevelUpModel, self).__init__(properties=properties, commands=commands)

    @property
    def rewards(self):
        return self._getViewModel(0)

    @staticmethod
    def getRewardsType():
        return RewardItemModel

    @property
    def hugeRewards(self):
        return self._getViewModel(1)

    @staticmethod
    def getHugeRewardsType():
        return RewardItemModel

    def getLevel(self):
        return self._getNumber(2)

    def setLevel(self, value):
        self._setNumber(2, value)

    def getIsViewReady(self):
        return self._getBool(3)

    def setIsViewReady(self, value):
        self._setBool(3, value)

    def getButtonAction(self):
        return ButtonActionType(self._getString(4))

    def setButtonAction(self, value):
        self._setString(4, value.value)

    def _initialize(self):
        super(AtmosphereLevelUpModel, self)._initialize()
        self._addViewModelProperty('rewards', UserListModel())
        self._addViewModelProperty('hugeRewards', UserListModel())
        self._addNumberProperty('level', 0)
        self._addBoolProperty('isViewReady', False)
        self._addStringProperty('buttonAction')
        self.onClose = self._addCommand('onClose')
        self.onAction = self._addCommand('onAction')
        self.onStylePreview = self._addCommand('onStylePreview')
        self.onGoToHangar = self._addCommand('onGoToHangar')
