# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/popovers/ho_resources_convert_rate.py
from frameworks.wulf import ViewModel

class HoResourcesConvertRate(ViewModel):
    __slots__ = ()

    def __init__(self, properties=2, commands=0):
        super(HoResourcesConvertRate, self).__init__(properties=properties, commands=commands)

    def getFrom(self):
        return self._getNumber(0)

    def setFrom(self, value):
        self._setNumber(0, value)

    def getTo(self):
        return self._getNumber(1)

    def setTo(self, value):
        self._setNumber(1, value)

    def _initialize(self):
        super(HoResourcesConvertRate, self)._initialize()
        self._addNumberProperty('from', 0)
        self._addNumberProperty('to', 0)
