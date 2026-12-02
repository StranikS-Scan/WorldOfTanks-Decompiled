# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/components/ho_equipment_statistics_model.py
from frameworks.wulf import ViewModel

class HoEquipmentStatisticsModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=3, commands=0):
        super(HoEquipmentStatisticsModel, self).__init__(properties=properties, commands=commands)

    def getEquipmentName(self):
        return self._getString(0)

    def setEquipmentName(self, value):
        self._setString(0, value)

    def getTier(self):
        return self._getNumber(1)

    def setTier(self, value):
        self._setNumber(1, value)

    def getCount(self):
        return self._getNumber(2)

    def setCount(self, value):
        self._setNumber(2, value)

    def _initialize(self):
        super(HoEquipmentStatisticsModel, self)._initialize()
        self._addStringProperty('equipmentName', '')
        self._addNumberProperty('tier', 1)
        self._addNumberProperty('count', 0)
