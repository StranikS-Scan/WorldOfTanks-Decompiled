# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/tooltips/discount_vehicle_card.py
from frameworks.wulf import ViewModel

class DiscountVehicleCard(ViewModel):
    __slots__ = ()

    def __init__(self, properties=3, commands=0):
        super(DiscountVehicleCard, self).__init__(properties=properties, commands=commands)

    def getLevel(self):
        return self._getNumber(0)

    def setLevel(self, value):
        self._setNumber(0, value)

    def getType(self):
        return self._getString(1)

    def setType(self, value):
        self._setString(1, value)

    def getName(self):
        return self._getString(2)

    def setName(self, value):
        self._setString(2, value)

    def _initialize(self):
        super(DiscountVehicleCard, self)._initialize()
        self._addNumberProperty('level', 0)
        self._addStringProperty('type', '')
        self._addStringProperty('name', '')
