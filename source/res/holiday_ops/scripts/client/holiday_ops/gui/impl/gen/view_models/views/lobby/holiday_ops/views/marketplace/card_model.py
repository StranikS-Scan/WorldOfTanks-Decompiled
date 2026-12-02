# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/marketplace/card_model.py
from frameworks.wulf import ViewModel

class CardModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=7, commands=0):
        super(CardModel, self).__init__(properties=properties, commands=commands)

    def getKitIndex(self):
        return self._getNumber(0)

    def setKitIndex(self, value):
        self._setNumber(0, value)

    def getKitState(self):
        return self._getString(1)

    def setKitState(self, value):
        self._setString(1, value)

    def getKitName(self):
        return self._getString(2)

    def setKitName(self, value):
        self._setString(2, value)

    def getDiscount(self):
        return self._getNumber(3)

    def setDiscount(self, value):
        self._setNumber(3, value)

    def getCurrentToysCount(self):
        return self._getNumber(4)

    def setCurrentToysCount(self, value):
        self._setNumber(4, value)

    def getTotalToysCount(self):
        return self._getNumber(5)

    def setTotalToysCount(self, value):
        self._setNumber(5, value)

    def getInDepotCount(self):
        return self._getNumber(6)

    def setInDepotCount(self, value):
        self._setNumber(6, value)

    def _initialize(self):
        super(CardModel, self)._initialize()
        self._addNumberProperty('kitIndex', 0)
        self._addStringProperty('kitState', '')
        self._addStringProperty('kitName', '')
        self._addNumberProperty('discount', 0)
        self._addNumberProperty('currentToysCount', 0)
        self._addNumberProperty('totalToysCount', 0)
        self._addNumberProperty('inDepotCount', 0)
