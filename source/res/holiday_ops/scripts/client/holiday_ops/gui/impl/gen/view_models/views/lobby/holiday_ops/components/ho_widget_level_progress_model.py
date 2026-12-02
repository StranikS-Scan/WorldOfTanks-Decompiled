# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/components/ho_widget_level_progress_model.py
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_hangar_name_model import HoHangarNameModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_with_roman_numbers_model import HoWithRomanNumbersModel

class HoWidgetLevelProgressModel(HoWithRomanNumbersModel):
    __slots__ = ('onAnimationEnd',)

    def __init__(self, properties=7, commands=1):
        super(HoWidgetLevelProgressModel, self).__init__(properties=properties, commands=commands)

    @property
    def hangarName(self):
        return self._getViewModel(1)

    @staticmethod
    def getHangarNameType():
        return HoHangarNameModel

    def getUserLanguage(self):
        return self._getString(2)

    def setUserLanguage(self, value):
        self._setString(2, value)

    def getLevel(self):
        return self._getNumber(3)

    def setLevel(self, value):
        self._setNumber(3, value)

    def getMaxLevel(self):
        return self._getNumber(4)

    def setMaxLevel(self, value):
        self._setNumber(4, value)

    def getCurrentPoints(self):
        return self._getNumber(5)

    def setCurrentPoints(self, value):
        self._setNumber(5, value)

    def getMaxPoints(self):
        return self._getNumber(6)

    def setMaxPoints(self, value):
        self._setNumber(6, value)

    def _initialize(self):
        super(HoWidgetLevelProgressModel, self)._initialize()
        self._addViewModelProperty('hangarName', HoHangarNameModel())
        self._addStringProperty('userLanguage', '')
        self._addNumberProperty('level', 1)
        self._addNumberProperty('maxLevel', 1)
        self._addNumberProperty('currentPoints', 0)
        self._addNumberProperty('maxPoints', 1)
        self.onAnimationEnd = self._addCommand('onAnimationEnd')
