# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/components/ho_main_menu_tab_model.py
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_tab_model import HoTabModel

class HoMainMenuTabModel(HoTabModel):
    __slots__ = ()

    def __init__(self, properties=6, commands=0):
        super(HoMainMenuTabModel, self).__init__(properties=properties, commands=commands)

    def getIsEnabled(self):
        return self._getBool(5)

    def setIsEnabled(self, value):
        self._setBool(5, value)

    def _initialize(self):
        super(HoMainMenuTabModel, self)._initialize()
        self._addBoolProperty('isEnabled', True)
