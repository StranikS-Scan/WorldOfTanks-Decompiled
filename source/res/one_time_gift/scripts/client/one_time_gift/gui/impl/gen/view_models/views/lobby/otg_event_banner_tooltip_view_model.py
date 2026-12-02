# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: one_time_gift/scripts/client/one_time_gift/gui/impl/gen/view_models/views/lobby/otg_event_banner_tooltip_view_model.py
from frameworks.wulf import ViewModel

class OtgEventBannerTooltipViewModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=2, commands=0):
        super(OtgEventBannerTooltipViewModel, self).__init__(properties=properties, commands=commands)

    def getTimeLeft(self):
        return self._getNumber(0)

    def setTimeLeft(self, value):
        self._setNumber(0, value)

    def getIsActive(self):
        return self._getBool(1)

    def setIsActive(self, value):
        self._setBool(1, value)

    def _initialize(self):
        super(OtgEventBannerTooltipViewModel, self)._initialize()
        self._addNumberProperty('timeLeft', 0)
        self._addBoolProperty('isActive', True)
