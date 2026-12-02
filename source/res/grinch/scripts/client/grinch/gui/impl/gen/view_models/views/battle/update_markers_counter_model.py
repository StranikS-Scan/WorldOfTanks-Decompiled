# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/gui/impl/gen/view_models/views/battle/update_markers_counter_model.py
from frameworks.wulf import ViewModel

class UpdateMarkersCounterModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=1, commands=0):
        super(UpdateMarkersCounterModel, self).__init__(properties=properties, commands=commands)

    def getValue(self):
        return self._getNumber(0)

    def setValue(self, value):
        self._setNumber(0, value)

    def _initialize(self):
        super(UpdateMarkersCounterModel, self)._initialize()
        self._addNumberProperty('value', 0)
