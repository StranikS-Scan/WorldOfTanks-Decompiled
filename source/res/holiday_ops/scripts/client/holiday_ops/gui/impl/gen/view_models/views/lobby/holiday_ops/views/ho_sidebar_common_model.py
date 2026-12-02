# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/ho_sidebar_common_model.py
from frameworks.wulf import Array, ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_tab_model import HoTabModel

class HoSidebarCommonModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=2, commands=0):
        super(HoSidebarCommonModel, self).__init__(properties=properties, commands=commands)

    def getItemsTabBar(self):
        return self._getArray(0)

    def setItemsTabBar(self, value):
        self._setArray(0, value)

    @staticmethod
    def getItemsTabBarType():
        return HoTabModel

    def getStartIndex(self):
        return self._getNumber(1)

    def setStartIndex(self, value):
        self._setNumber(1, value)

    def _initialize(self):
        super(HoSidebarCommonModel, self)._initialize()
        self._addArrayProperty('itemsTabBar', Array())
        self._addNumberProperty('startIndex', 0)
