# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/gen/view_models/views/lobby/common/dynamic_economics_model.py
from frameworks.wulf import ViewModel

class DynamicEconomicsModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=4, commands=0):
        super(DynamicEconomicsModel, self).__init__(properties=properties, commands=commands)

    def getIsCrystalEarnEnabled(self):
        return self._getBool(0)

    def setIsCrystalEarnEnabled(self, value):
        self._setBool(0, value)

    def getIsDailyMultipliedXpEnabled(self):
        return self._getBool(1)

    def setIsDailyMultipliedXpEnabled(self, value):
        self._setBool(1, value)

    def getIsInfiniteAmmo(self):
        return self._getBool(2)

    def setIsInfiniteAmmo(self, value):
        self._setBool(2, value)

    def getIsFreeXpReserveEnabled(self):
        return self._getBool(3)

    def setIsFreeXpReserveEnabled(self, value):
        self._setBool(3, value)

    def _initialize(self):
        super(DynamicEconomicsModel, self)._initialize()
        self._addBoolProperty('isCrystalEarnEnabled', True)
        self._addBoolProperty('isDailyMultipliedXpEnabled', True)
        self._addBoolProperty('isInfiniteAmmo', False)
        self._addBoolProperty('isFreeXpReserveEnabled', False)
