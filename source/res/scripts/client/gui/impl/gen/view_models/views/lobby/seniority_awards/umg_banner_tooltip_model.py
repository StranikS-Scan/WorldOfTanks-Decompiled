# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/gen/view_models/views/lobby/seniority_awards/umg_banner_tooltip_model.py
from frameworks.wulf import ViewModel

class UmgBannerTooltipModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=1, commands=0):
        super(UmgBannerTooltipModel, self).__init__(properties=properties, commands=commands)

    def getIsActive(self):
        return self._getBool(0)

    def setIsActive(self, value):
        self._setBool(0, value)

    def _initialize(self):
        super(UmgBannerTooltipModel, self)._initialize()
        self._addBoolProperty('isActive', True)
