# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/challenge/ho_challenge_sack_owner_model.py
from enum import Enum, IntEnum
from frameworks.wulf import ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_toy_slots_bar_model import HoToySlotsBarModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_sacks_model import HoSacksModel

class ViewState(IntEnum):
    EMPTY = 0
    ACTIVE = 1


class WidgetState(Enum):
    UNAVAILABLE = 'unavailable'
    ALLPURCHASED = 'allPurchased'
    LEVEL2 = 'level2'
    LEVEL3 = 'level3'
    LEVEL4 = 'level4'
    LEVEL5 = 'level5'


class HoChallengeSackOwnerModel(ViewModel):
    __slots__ = ('onOpenBuySacksScreen',)

    def __init__(self, properties=6, commands=1):
        super(HoChallengeSackOwnerModel, self).__init__(properties=properties, commands=commands)

    @property
    def toySlotsBar(self):
        return self._getViewModel(0)

    @staticmethod
    def getToySlotsBarType():
        return HoToySlotsBarModel

    @property
    def sacksModel(self):
        return self._getViewModel(1)

    @staticmethod
    def getSacksModelType():
        return HoSacksModel

    def getState(self):
        return ViewState(self._getNumber(2))

    def setState(self, value):
        self._setNumber(2, value.value)

    def getWidgetState(self):
        return WidgetState(self._getString(3))

    def setWidgetState(self, value):
        self._setString(3, value.value)

    def getHasWidgetMarker(self):
        return self._getBool(4)

    def setHasWidgetMarker(self, value):
        self._setBool(4, value)

    def getIsExtraBreedPurchased(self):
        return self._getBool(5)

    def setIsExtraBreedPurchased(self, value):
        self._setBool(5, value)

    def _initialize(self):
        super(HoChallengeSackOwnerModel, self)._initialize()
        self._addViewModelProperty('toySlotsBar', HoToySlotsBarModel())
        self._addViewModelProperty('sacksModel', HoSacksModel())
        self._addNumberProperty('state')
        self._addStringProperty('widgetState')
        self._addBoolProperty('hasWidgetMarker', False)
        self._addBoolProperty('isExtraBreedPurchased', False)
        self.onOpenBuySacksScreen = self._addCommand('onOpenBuySacksScreen')
