# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/challenge/progress_reward_item_model.py
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.bonuses.discount_bonus_model import DiscountBonusModel

class ProgressRewardItemModel(DiscountBonusModel):
    __slots__ = ()

    def __init__(self, properties=16, commands=0):
        super(ProgressRewardItemModel, self).__init__(properties=properties, commands=commands)

    def getIntCD(self):
        return self._getNumber(12)

    def setIntCD(self, value):
        self._setNumber(12, value)

    def getIcon(self):
        return self._getString(13)

    def setIcon(self, value):
        self._setString(13, value)

    def getIconName(self):
        return self._getString(14)

    def setIconName(self, value):
        self._setString(14, value)

    def getRarity(self):
        return self._getString(15)

    def setRarity(self, value):
        self._setString(15, value)

    def _initialize(self):
        super(ProgressRewardItemModel, self)._initialize()
        self._addNumberProperty('intCD', 0)
        self._addStringProperty('icon', '')
        self._addStringProperty('iconName', '')
        self._addStringProperty('rarity', '')
