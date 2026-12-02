# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/gen/view_models/views/lobby/purchase_dialog_model.py
from frameworks.wulf import ViewModel
from advent_calendar_ho.gui.impl.gen.view_models.views.lobby.components.advent_calendar_ho_resources import AdventCalendarHoResources

class PurchaseDialogModel(ViewModel):
    __slots__ = ('onAccept', 'onCancel', 'onSwitchToBoxes')

    def __init__(self, properties=4, commands=3):
        super(PurchaseDialogModel, self).__init__(properties=properties, commands=commands)

    @property
    def resources(self):
        return self._getViewModel(0)

    @staticmethod
    def getResourcesType():
        return AdventCalendarHoResources

    def getDayId(self):
        return self._getNumber(1)

    def setDayId(self, value):
        self._setNumber(1, value)

    def getIsWalletAvailable(self):
        return self._getBool(2)

    def setIsWalletAvailable(self, value):
        self._setBool(2, value)

    def getBalancePluginPath(self):
        return self._getString(3)

    def setBalancePluginPath(self, value):
        self._setString(3, value)

    def _initialize(self):
        super(PurchaseDialogModel, self)._initialize()
        self._addViewModelProperty('resources', AdventCalendarHoResources())
        self._addNumberProperty('dayId', 0)
        self._addBoolProperty('isWalletAvailable', True)
        self._addStringProperty('balancePluginPath', '')
        self.onAccept = self._addCommand('onAccept')
        self.onCancel = self._addCommand('onCancel')
        self.onSwitchToBoxes = self._addCommand('onSwitchToBoxes')
