# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/notifications/ho_attached_3d_rewards_model.py
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.receiving_rewards_model import ReceivingRewardsModel

class HoAttached3DRewardsModel(ReceivingRewardsModel):
    __slots__ = ('onGoToExterior', 'onGoToGarage')

    def __init__(self, properties=7, commands=3):
        super(HoAttached3DRewardsModel, self).__init__(properties=properties, commands=commands)

    def getIsFirstAttach(self):
        return self._getBool(6)

    def setIsFirstAttach(self, value):
        self._setBool(6, value)

    def _initialize(self):
        super(HoAttached3DRewardsModel, self)._initialize()
        self._addBoolProperty('isFirstAttach', False)
        self.onGoToExterior = self._addCommand('onGoToExterior')
        self.onGoToGarage = self._addCommand('onGoToGarage')
