# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/gift_machine/ho_gift_machine_display_view_model.py
from frameworks.wulf import ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.gift_machine.gift_machine_reward_item_model import GiftMachineRewardItemModel

class HoGiftMachineDisplayViewModel(ViewModel):
    __slots__ = ('onRewardAnimationEnd',)

    def __init__(self, properties=3, commands=1):
        super(HoGiftMachineDisplayViewModel, self).__init__(properties=properties, commands=commands)

    @property
    def reward(self):
        return self._getViewModel(0)

    @staticmethod
    def getRewardType():
        return GiftMachineRewardItemModel

    def getMachineState(self):
        return self._getString(1)

    def setMachineState(self, value):
        self._setString(1, value)

    def getTokenCount(self):
        return self._getNumber(2)

    def setTokenCount(self, value):
        self._setNumber(2, value)

    def _initialize(self):
        super(HoGiftMachineDisplayViewModel, self)._initialize()
        self._addViewModelProperty('reward', GiftMachineRewardItemModel())
        self._addStringProperty('machineState', '')
        self._addNumberProperty('tokenCount', 0)
        self.onRewardAnimationEnd = self._addCommand('onRewardAnimationEnd')
