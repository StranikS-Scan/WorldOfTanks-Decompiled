# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/markers/ho_sack_owner_marker_model.py
from frameworks.wulf import ViewModel

class HoSackOwnerMarkerModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=2, commands=0):
        super(HoSackOwnerMarkerModel, self).__init__(properties=properties, commands=commands)

    def getSacksCount(self):
        return self._getNumber(0)

    def setSacksCount(self, value):
        self._setNumber(0, value)

    def getIsVisible(self):
        return self._getBool(1)

    def setIsVisible(self, value):
        self._setBool(1, value)

    def _initialize(self):
        super(HoSackOwnerMarkerModel, self)._initialize()
        self._addNumberProperty('sacksCount', 0)
        self._addBoolProperty('isVisible', True)
