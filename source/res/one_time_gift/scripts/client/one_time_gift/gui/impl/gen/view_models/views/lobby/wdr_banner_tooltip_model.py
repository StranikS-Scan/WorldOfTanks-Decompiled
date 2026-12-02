# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: one_time_gift/scripts/client/one_time_gift/gui/impl/gen/view_models/views/lobby/wdr_banner_tooltip_model.py
from frameworks.wulf import ViewModel

class WdrBannerTooltipModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=4, commands=0):
        super(WdrBannerTooltipModel, self).__init__(properties=properties, commands=commands)

    def getIsActive(self):
        return self._getBool(0)

    def setIsActive(self, value):
        self._setBool(0, value)

    def getTimeLeft(self):
        return self._getNumber(1)

    def setTimeLeft(self, value):
        self._setNumber(1, value)

    def getIsBranchClaimEnabled(self):
        return self._getBool(2)

    def setIsBranchClaimEnabled(self, value):
        self._setBool(2, value)

    def getIsBranchClaimed(self):
        return self._getBool(3)

    def setIsBranchClaimed(self, value):
        self._setBool(3, value)

    def _initialize(self):
        super(WdrBannerTooltipModel, self)._initialize()
        self._addBoolProperty('isActive', True)
        self._addNumberProperty('timeLeft', 0)
        self._addBoolProperty('isBranchClaimEnabled', True)
        self._addBoolProperty('isBranchClaimed', False)
