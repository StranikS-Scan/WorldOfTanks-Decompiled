# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/ho_back_button_model.py
from frameworks.wulf import ViewModel

class HoBackButtonModel(ViewModel):
    __slots__ = ('onBack',)

    def __init__(self, properties=3, commands=1):
        super(HoBackButtonModel, self).__init__(properties=properties, commands=commands)

    def getIsVisible(self):
        return self._getBool(0)

    def setIsVisible(self, value):
        self._setBool(0, value)

    def getCaption(self):
        return self._getString(1)

    def setCaption(self, value):
        self._setString(1, value)

    def getGoTo(self):
        return self._getString(2)

    def setGoTo(self, value):
        self._setString(2, value)

    def _initialize(self):
        super(HoBackButtonModel, self)._initialize()
        self._addBoolProperty('isVisible', False)
        self._addStringProperty('caption', '')
        self._addStringProperty('goTo', '')
        self.onBack = self._addCommand('onBack')
