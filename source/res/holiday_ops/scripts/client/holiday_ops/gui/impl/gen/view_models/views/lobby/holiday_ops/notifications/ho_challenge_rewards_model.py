# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/notifications/ho_challenge_rewards_model.py
from enum import Enum
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.receiving_rewards_model import ReceivingRewardsModel

class Type(Enum):
    CHALLENGE = 'challenge'
    QUEST = 'quest'


class HoChallengeRewardsModel(ReceivingRewardsModel):
    __slots__ = ()

    def __init__(self, properties=11, commands=1):
        super(HoChallengeRewardsModel, self).__init__(properties=properties, commands=commands)

    def getCompletedQuestsQuantity(self):
        return self._getNumber(6)

    def setCompletedQuestsQuantity(self, value):
        self._setNumber(6, value)

    def getTotalQuestsQuantity(self):
        return self._getNumber(7)

    def setTotalQuestsQuantity(self, value):
        self._setNumber(7, value)

    def getQuestsQuantity(self):
        return self._getNumber(8)

    def setQuestsQuantity(self, value):
        self._setNumber(8, value)

    def getType(self):
        return Type(self._getString(9))

    def setType(self, value):
        self._setString(9, value.value)

    def getCelebrity(self):
        return self._getString(10)

    def setCelebrity(self, value):
        self._setString(10, value)

    def _initialize(self):
        super(HoChallengeRewardsModel, self)._initialize()
        self._addNumberProperty('completedQuestsQuantity', 0)
        self._addNumberProperty('totalQuestsQuantity', 0)
        self._addNumberProperty('questsQuantity', 0)
        self._addStringProperty('type', Type.CHALLENGE.value)
        self._addStringProperty('celebrity', '')
