# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/gen/view_models/views/lobby/account_dashboard/reserve_stock_model.py
from frameworks.wulf import ViewModel

class ReserveStockModel(ViewModel):
    __slots__ = ('onClick',)

    def __init__(self, properties=14, commands=1):
        super(ReserveStockModel, self).__init__(properties=properties, commands=commands)

    def getIsCreditReserveEnabled(self):
        return self._getBool(0)

    def setIsCreditReserveEnabled(self, value):
        self._setBool(0, value)

    def getIsGoldReserveEnabled(self):
        return self._getBool(1)

    def setIsGoldReserveEnabled(self, value):
        self._setBool(1, value)

    def getIsFreeXPReserveEnabled(self):
        return self._getBool(2)

    def setIsFreeXPReserveEnabled(self, value):
        self._setBool(2, value)

    def getCreditCurrentAmount(self):
        return self._getNumber(3)

    def setCreditCurrentAmount(self, value):
        self._setNumber(3, value)

    def getCreditMaxAmount(self):
        return self._getNumber(4)

    def setCreditMaxAmount(self, value):
        self._setNumber(4, value)

    def getGoldCurrentAmount(self):
        return self._getNumber(5)

    def setGoldCurrentAmount(self, value):
        self._setNumber(5, value)

    def getGoldMaxAmount(self):
        return self._getNumber(6)

    def setGoldMaxAmount(self, value):
        self._setNumber(6, value)

    def getFreeXPCurrentAmount(self):
        return self._getNumber(7)

    def setFreeXPCurrentAmount(self, value):
        self._setNumber(7, value)

    def getFreeXPMaxAmount(self):
        return self._getNumber(8)

    def setFreeXPMaxAmount(self, value):
        self._setNumber(8, value)

    def getOpeningTime(self):
        return self._getNumber(9)

    def setOpeningTime(self, value):
        self._setNumber(9, value)

    def getOpeningSoonThreshold(self):
        return self._getNumber(10)

    def setOpeningSoonThreshold(self, value):
        self._setNumber(10, value)

    def getIsPremiumActive(self):
        return self._getBool(11)

    def setIsPremiumActive(self, value):
        self._setBool(11, value)

    def getIsWotPlusActive(self):
        return self._getBool(12)

    def setIsWotPlusActive(self, value):
        self._setBool(12, value)

    def getIsFreeXPActive(self):
        return self._getBool(13)

    def setIsFreeXPActive(self, value):
        self._setBool(13, value)

    def _initialize(self):
        super(ReserveStockModel, self)._initialize()
        self._addBoolProperty('isCreditReserveEnabled', True)
        self._addBoolProperty('isGoldReserveEnabled', True)
        self._addBoolProperty('isFreeXPReserveEnabled', True)
        self._addNumberProperty('creditCurrentAmount', 0)
        self._addNumberProperty('creditMaxAmount', 0)
        self._addNumberProperty('goldCurrentAmount', 0)
        self._addNumberProperty('goldMaxAmount', 0)
        self._addNumberProperty('freeXPCurrentAmount', 0)
        self._addNumberProperty('freeXPMaxAmount', 0)
        self._addNumberProperty('openingTime', 0)
        self._addNumberProperty('openingSoonThreshold', 0)
        self._addBoolProperty('isPremiumActive', False)
        self._addBoolProperty('isWotPlusActive', False)
        self._addBoolProperty('isFreeXPActive', False)
        self.onClick = self._addCommand('onClick')
