# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/tooltips/ho_menu_gift_tooltip_model.py
from frameworks.wulf import ViewModel

class HoMenuGiftTooltipModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=1, commands=0):
        super(HoMenuGiftTooltipModel, self).__init__(properties=properties, commands=commands)

    def getCoinsCount(self):
        return self._getNumber(0)

    def setCoinsCount(self, value):
        self._setNumber(0, value)

    def _initialize(self):
        super(HoMenuGiftTooltipModel, self)._initialize()
        self._addNumberProperty('coinsCount', 0)
