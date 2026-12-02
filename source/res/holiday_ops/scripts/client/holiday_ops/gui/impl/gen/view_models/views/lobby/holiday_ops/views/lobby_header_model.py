# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/lobby_header_model.py
from gui.impl.gen.view_models.views.lobby.page.header.default_model import DefaultModel

class LobbyHeaderModel(DefaultModel):
    __slots__ = ()

    def __init__(self, properties=3, commands=0):
        super(LobbyHeaderModel, self).__init__(properties=properties, commands=commands)

    def getIsHOPanelVisible(self):
        return self._getBool(1)

    def setIsHOPanelVisible(self, value):
        self._setBool(1, value)

    def getIsHOEventEnabled(self):
        return self._getBool(2)

    def setIsHOEventEnabled(self, value):
        self._setBool(2, value)

    def _initialize(self):
        super(LobbyHeaderModel, self)._initialize()
        self._addBoolProperty('isHOPanelVisible', False)
        self._addBoolProperty('isHOEventEnabled', False)
