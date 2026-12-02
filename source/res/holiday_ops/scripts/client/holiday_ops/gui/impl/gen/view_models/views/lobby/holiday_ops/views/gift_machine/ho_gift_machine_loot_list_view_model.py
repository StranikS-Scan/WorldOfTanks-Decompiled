# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/gift_machine/ho_gift_machine_loot_list_view_model.py
from frameworks.wulf import Array, ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.gift_machine.reward_group_model import RewardGroupModel

class HoGiftMachineLootListViewModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=1, commands=0):
        super(HoGiftMachineLootListViewModel, self).__init__(properties=properties, commands=commands)

    def getRewardGroups(self):
        return self._getArray(0)

    def setRewardGroups(self, value):
        self._setArray(0, value)

    @staticmethod
    def getRewardGroupsType():
        return RewardGroupModel

    def _initialize(self):
        super(HoGiftMachineLootListViewModel, self)._initialize()
        self._addArrayProperty('rewardGroups', Array())
