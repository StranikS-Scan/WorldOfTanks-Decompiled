# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/challenge/economic_bonus_model.py
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_economic_bonus_model import HoEconomicBonusModel

class EconomicBonusModel(HoEconomicBonusModel):
    __slots__ = ()

    def __init__(self, properties=3, commands=0):
        super(EconomicBonusModel, self).__init__(properties=properties, commands=commands)

    def getMaxBonus(self):
        return self._getReal(2)

    def setMaxBonus(self, value):
        self._setReal(2, value)

    def _initialize(self):
        super(EconomicBonusModel, self)._initialize()
        self._addRealProperty('maxBonus', 0.0)
