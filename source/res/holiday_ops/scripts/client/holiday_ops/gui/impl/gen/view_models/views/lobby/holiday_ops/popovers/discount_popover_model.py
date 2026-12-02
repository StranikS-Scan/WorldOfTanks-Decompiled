# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/popovers/discount_popover_model.py
from frameworks.wulf import Array, Map, ViewModel

class DiscountPopoverModel(ViewModel):
    __slots__ = ('onSelectVehicle', 'onSetVariadicID')

    def __init__(self, properties=4, commands=2):
        super(DiscountPopoverModel, self).__init__(properties=properties, commands=commands)

    def getLevel(self):
        return self._getNumber(0)

    def setLevel(self, value):
        self._setNumber(0, value)

    def getDiscount(self):
        return self._getNumber(1)

    def setDiscount(self, value):
        self._setNumber(1, value)

    def getVehicles(self):
        return self._getMap(2)

    def setVehicles(self, value):
        self._setMap(2, value)

    @staticmethod
    def getVehiclesType():
        return (unicode, unicode)

    def getNationsOrder(self):
        return self._getArray(3)

    def setNationsOrder(self, value):
        self._setArray(3, value)

    @staticmethod
    def getNationsOrderType():
        return unicode

    def _initialize(self):
        super(DiscountPopoverModel, self)._initialize()
        self._addNumberProperty('level', 1)
        self._addNumberProperty('discount', 0)
        self._addMapProperty('vehicles', Map(unicode, unicode))
        self._addArrayProperty('nationsOrder', Array())
        self.onSelectVehicle = self._addCommand('onSelectVehicle')
        self.onSetVariadicID = self._addCommand('onSetVariadicID')
