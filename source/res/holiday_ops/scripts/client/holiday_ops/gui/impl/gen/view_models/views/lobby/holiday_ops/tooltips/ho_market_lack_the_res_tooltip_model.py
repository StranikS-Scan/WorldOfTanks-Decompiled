# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/tooltips/ho_market_lack_the_res_tooltip_model.py
from frameworks.wulf import ViewModel

class HoMarketLackTheResTooltipModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=2, commands=0):
        super(HoMarketLackTheResTooltipModel, self).__init__(properties=properties, commands=commands)

    def getResourceType(self):
        return self._getString(0)

    def setResourceType(self, value):
        self._setString(0, value)

    def getShortageValue(self):
        return self._getNumber(1)

    def setShortageValue(self, value):
        self._setNumber(1, value)

    def _initialize(self):
        super(HoMarketLackTheResTooltipModel, self)._initialize()
        self._addStringProperty('resourceType', '')
        self._addNumberProperty('shortageValue', 0)
