# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/tooltips/ho_gift_machine_token_tooltip_model.py
from frameworks.wulf import ViewModel

class HoGiftMachineTokenTooltipModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=1, commands=0):
        super(HoGiftMachineTokenTooltipModel, self).__init__(properties=properties, commands=commands)

    def getTokenCount(self):
        return self._getNumber(0)

    def setTokenCount(self, value):
        self._setNumber(0, value)

    def _initialize(self):
        super(HoGiftMachineTokenTooltipModel, self)._initialize()
        self._addNumberProperty('tokenCount', 0)
