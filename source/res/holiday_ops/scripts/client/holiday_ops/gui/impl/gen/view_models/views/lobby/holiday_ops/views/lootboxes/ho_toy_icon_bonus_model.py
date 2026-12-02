# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/lootboxes/ho_toy_icon_bonus_model.py
from gui.impl.gen.view_models.common.missions.bonuses.icon_bonus_model import IconBonusModel

class HoToyIconBonusModel(IconBonusModel):
    __slots__ = ()

    def __init__(self, properties=12, commands=0):
        super(HoToyIconBonusModel, self).__init__(properties=properties, commands=commands)

    def getBigIcon(self):
        return self._getString(9)

    def setBigIcon(self, value):
        self._setString(9, value)

    def getToyID(self):
        return self._getNumber(10)

    def setToyID(self, value):
        self._setNumber(10, value)

    def getIsNew(self):
        return self._getBool(11)

    def setIsNew(self, value):
        self._setBool(11, value)

    def _initialize(self):
        super(HoToyIconBonusModel, self)._initialize()
        self._addStringProperty('bigIcon', '')
        self._addNumberProperty('toyID', 0)
        self._addBoolProperty('isNew', False)
