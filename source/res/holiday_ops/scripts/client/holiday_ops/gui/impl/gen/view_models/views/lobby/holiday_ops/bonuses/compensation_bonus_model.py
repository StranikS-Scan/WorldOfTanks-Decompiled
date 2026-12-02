# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/bonuses/compensation_bonus_model.py
from gui.impl.gen.view_models.common.missions.bonuses.bonus_model import BonusModel

class CompensationBonusModel(BonusModel):
    __slots__ = ()

    def __init__(self, properties=9, commands=0):
        super(CompensationBonusModel, self).__init__(properties=properties, commands=commands)

    @property
    def compensatedItem(self):
        return self._getViewModel(8)

    @staticmethod
    def getCompensatedItemType():
        return BonusModel

    def _initialize(self):
        super(CompensationBonusModel, self)._initialize()
        self._addViewModelProperty('compensatedItem', BonusModel())
