# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/tooltips/ho_entry_point_banner_tooltip_model.py
from frameworks.wulf import ViewModel
from gui.impl.wrappers.user_list_model import UserListModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.reward_item_model import RewardItemModel

class HoEntryPointBannerTooltipModel(ViewModel):
    __slots__ = ()
    STATE_INTRO = 'intro'
    STATE_IN_PROGRESS = 'inProgress'
    STATE_MAXED = 'maxed'

    def __init__(self, properties=7, commands=0):
        super(HoEntryPointBannerTooltipModel, self).__init__(properties=properties, commands=commands)

    @property
    def rewards(self):
        return self._getViewModel(0)

    @staticmethod
    def getRewardsType():
        return RewardItemModel

    def getLevel(self):
        return self._getNumber(1)

    def setLevel(self, value):
        self._setNumber(1, value)

    def getCurrentPoints(self):
        return self._getNumber(2)

    def setCurrentPoints(self, value):
        self._setNumber(2, value)

    def getMaxPoints(self):
        return self._getNumber(3)

    def setMaxPoints(self, value):
        self._setNumber(3, value)

    def getIsRomanNumbersAllowed(self):
        return self._getBool(4)

    def setIsRomanNumbersAllowed(self, value):
        self._setBool(4, value)

    def getTimeLeft(self):
        return self._getNumber(5)

    def setTimeLeft(self, value):
        self._setNumber(5, value)

    def getProgressionState(self):
        return self._getString(6)

    def setProgressionState(self, value):
        self._setString(6, value)

    def _initialize(self):
        super(HoEntryPointBannerTooltipModel, self)._initialize()
        self._addViewModelProperty('rewards', UserListModel())
        self._addNumberProperty('level', 1)
        self._addNumberProperty('currentPoints', 0)
        self._addNumberProperty('maxPoints', 1)
        self._addBoolProperty('isRomanNumbersAllowed', False)
        self._addNumberProperty('timeLeft', 0)
        self._addStringProperty('progressionState', '')
