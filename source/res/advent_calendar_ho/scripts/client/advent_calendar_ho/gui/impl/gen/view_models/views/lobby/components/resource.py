# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/gen/view_models/views/lobby/components/resource.py
from frameworks.wulf import ViewModel

class Resource(ViewModel):
    __slots__ = ()

    def __init__(self, properties=2, commands=0):
        super(Resource, self).__init__(properties=properties, commands=commands)

    def getType(self):
        return self._getString(0)

    def setType(self, value):
        self._setString(0, value)

    def getTooltipContentId(self):
        return self._getNumber(1)

    def setTooltipContentId(self, value):
        self._setNumber(1, value)

    def _initialize(self):
        super(Resource, self)._initialize()
        self._addStringProperty('type', '')
        self._addNumberProperty('tooltipContentId', 0)
