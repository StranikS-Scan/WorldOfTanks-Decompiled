# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/tooltips/ho_economic_bonus_simple_tooltip_model.py
from frameworks.wulf import ViewModel

class HoEconomicBonusSimpleTooltipModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=2, commands=0):
        super(HoEconomicBonusSimpleTooltipModel, self).__init__(properties=properties, commands=commands)

    def getHeader(self):
        return self._getString(0)

    def setHeader(self, value):
        self._setString(0, value)

    def getBody(self):
        return self._getString(1)

    def setBody(self, value):
        self._setString(1, value)

    def _initialize(self):
        super(HoEconomicBonusSimpleTooltipModel, self)._initialize()
        self._addStringProperty('header', '')
        self._addStringProperty('body', '')
