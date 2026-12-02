# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/gift_machine/gift_machine_reward_item_model.py
from gui.impl.gen.view_models.common.vehicle_info_model import VehicleInfoModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.reward_item_model import RewardItemModel

class GiftMachineRewardItemModel(RewardItemModel):
    __slots__ = ()

    def __init__(self, properties=19, commands=0):
        super(GiftMachineRewardItemModel, self).__init__(properties=properties, commands=commands)

    @property
    def vehicleInfo(self):
        return self._getViewModel(16)

    @staticmethod
    def getVehicleInfoType():
        return VehicleInfoModel

    def getRentDays(self):
        return self._getNumber(17)

    def setRentDays(self, value):
        self._setNumber(17, value)

    def getRentBattles(self):
        return self._getNumber(18)

    def setRentBattles(self, value):
        self._setNumber(18, value)

    def _initialize(self):
        super(GiftMachineRewardItemModel, self)._initialize()
        self._addViewModelProperty('vehicleInfo', VehicleInfoModel())
        self._addNumberProperty('rentDays', 0)
        self._addNumberProperty('rentBattles', 0)
