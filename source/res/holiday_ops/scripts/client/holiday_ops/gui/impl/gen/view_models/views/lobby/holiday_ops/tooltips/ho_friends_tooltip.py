# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/tooltips/ho_friends_tooltip.py
from frameworks.wulf import ViewModel

class HoFriendsTooltip(ViewModel):
    __slots__ = ()

    def __init__(self, properties=3, commands=0):
        super(HoFriendsTooltip, self).__init__(properties=properties, commands=commands)

    def getType(self):
        return self._getString(0)

    def setType(self, value):
        self._setString(0, value)

    def getPayload(self):
        return self._getString(1)

    def setPayload(self, value):
        self._setString(1, value)

    def getCooldown(self):
        return self._getNumber(2)

    def setCooldown(self, value):
        self._setNumber(2, value)

    def _initialize(self):
        super(HoFriendsTooltip, self)._initialize()
        self._addStringProperty('type', '')
        self._addStringProperty('payload', '')
        self._addNumberProperty('cooldown', 0)
