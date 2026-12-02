# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/tooltips/ho_guest_tooltip_model.py
from enum import Enum
from frameworks.wulf import ViewModel

class GuestType(Enum):
    HO_SACK_OWNER = 'ho_sack_owner'


class HoGuestTooltipModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=1, commands=0):
        super(HoGuestTooltipModel, self).__init__(properties=properties, commands=commands)

    def getGuestType(self):
        return GuestType(self._getString(0))

    def setGuestType(self, value):
        self._setString(0, value.value)

    def _initialize(self):
        super(HoGuestTooltipModel, self)._initialize()
        self._addStringProperty('guestType')
