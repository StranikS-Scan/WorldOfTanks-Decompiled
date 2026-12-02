# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/challenge/sack_reward_model.py
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.reward_item_model import RewardItemModel

class SackRewardModel(RewardItemModel):
    __slots__ = ()

    def __init__(self, properties=17, commands=0):
        super(SackRewardModel, self).__init__(properties=properties, commands=commands)

    def getItemType(self):
        return self._getString(16)

    def setItemType(self, value):
        self._setString(16, value)

    def _initialize(self):
        super(SackRewardModel, self)._initialize()
        self._addStringProperty('itemType', 'style')
