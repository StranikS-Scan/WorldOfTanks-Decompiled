# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/challenge/ho_mastery_progression_model.py
from enum import Enum
from frameworks.wulf import Array, ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.mastery_progression_reward_level_model import MasteryProgressionRewardLevelModel

class RewardState(Enum):
    AVAILABLE = 'available'
    OBTAINED = 'obtained'


class HoMasteryProgressionModel(ViewModel):
    __slots__ = ('onGoToDetails',)

    def __init__(self, properties=4, commands=1):
        super(HoMasteryProgressionModel, self).__init__(properties=properties, commands=commands)

    def getCurrentProgress(self):
        return self._getNumber(0)

    def setCurrentProgress(self, value):
        self._setNumber(0, value)

    def getRewardState(self):
        return RewardState(self._getString(1))

    def setRewardState(self, value):
        self._setString(1, value.value)

    def getHasOverlay(self):
        return self._getBool(2)

    def setHasOverlay(self, value):
        self._setBool(2, value)

    def getRewardsLevels(self):
        return self._getArray(3)

    def setRewardsLevels(self, value):
        self._setArray(3, value)

    @staticmethod
    def getRewardsLevelsType():
        return MasteryProgressionRewardLevelModel

    def _initialize(self):
        super(HoMasteryProgressionModel, self)._initialize()
        self._addNumberProperty('currentProgress', 0)
        self._addStringProperty('rewardState')
        self._addBoolProperty('hasOverlay', False)
        self._addArrayProperty('rewardsLevels', Array())
        self.onGoToDetails = self._addCommand('onGoToDetails')
