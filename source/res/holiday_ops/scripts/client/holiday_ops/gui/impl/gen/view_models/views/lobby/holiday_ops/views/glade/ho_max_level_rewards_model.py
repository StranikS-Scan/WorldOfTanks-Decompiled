# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/glade/ho_max_level_rewards_model.py
from frameworks.wulf import ViewModel

class HoMaxLevelRewardsModel(ViewModel):
    __slots__ = ('onAccept',)

    def __init__(self, properties=4, commands=1):
        super(HoMaxLevelRewardsModel, self).__init__(properties=properties, commands=commands)

    def getObjectType(self):
        return self._getString(0)

    def setObjectType(self, value):
        self._setString(0, value)

    def getLevel(self):
        return self._getNumber(1)

    def setLevel(self, value):
        self._setNumber(1, value)

    def getToysCount(self):
        return self._getNumber(2)

    def setToysCount(self, value):
        self._setNumber(2, value)

    def getIsVisible(self):
        return self._getBool(3)

    def setIsVisible(self, value):
        self._setBool(3, value)

    def _initialize(self):
        super(HoMaxLevelRewardsModel, self)._initialize()
        self._addStringProperty('objectType', '')
        self._addNumberProperty('level', 0)
        self._addNumberProperty('toysCount', 0)
        self._addBoolProperty('isVisible', False)
        self.onAccept = self._addCommand('onAccept')
