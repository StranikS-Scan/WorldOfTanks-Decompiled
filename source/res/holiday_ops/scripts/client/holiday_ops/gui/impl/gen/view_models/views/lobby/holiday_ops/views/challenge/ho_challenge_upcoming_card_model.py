# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/challenge/ho_challenge_upcoming_card_model.py
from frameworks.wulf import Array, ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.challenge_reward_item_model import ChallengeRewardItemModel

class HoChallengeUpcomingCardModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=2, commands=0):
        super(HoChallengeUpcomingCardModel, self).__init__(properties=properties, commands=commands)

    def getSingleMissionRewards(self):
        return self._getArray(0)

    def setSingleMissionRewards(self, value):
        self._setArray(0, value)

    @staticmethod
    def getSingleMissionRewardsType():
        return ChallengeRewardItemModel

    def getFullMissionRewards(self):
        return self._getArray(1)

    def setFullMissionRewards(self, value):
        self._setArray(1, value)

    @staticmethod
    def getFullMissionRewardsType():
        return ChallengeRewardItemModel

    def _initialize(self):
        super(HoChallengeUpcomingCardModel, self)._initialize()
        self._addArrayProperty('singleMissionRewards', Array())
        self._addArrayProperty('fullMissionRewards', Array())
