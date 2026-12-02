# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/gen/view_models/views/lobby/currency_reserves/reserves_award_view_model.py
from frameworks.wulf import Array, ViewModel
from gui.impl.gen.view_models.common.missions.bonuses.icon_bonus_model import IconBonusModel

class ReservesAwardViewModel(ViewModel):
    __slots__ = ('onClose', 'onPremiumAccountExtend', 'onSubscriptionExtend')

    def __init__(self, properties=3, commands=3):
        super(ReservesAwardViewModel, self).__init__(properties=properties, commands=commands)

    def getRewards(self):
        return self._getArray(0)

    def setRewards(self, value):
        self._setArray(0, value)

    @staticmethod
    def getRewardsType():
        return IconBonusModel

    def getShowCreditWarning(self):
        return self._getBool(1)

    def setShowCreditWarning(self, value):
        self._setBool(1, value)

    def getShowGoldWarning(self):
        return self._getBool(2)

    def setShowGoldWarning(self, value):
        self._setBool(2, value)

    def _initialize(self):
        super(ReservesAwardViewModel, self)._initialize()
        self._addArrayProperty('rewards', Array())
        self._addBoolProperty('showCreditWarning', False)
        self._addBoolProperty('showGoldWarning', False)
        self.onClose = self._addCommand('onClose')
        self.onPremiumAccountExtend = self._addCommand('onPremiumAccountExtend')
        self.onSubscriptionExtend = self._addCommand('onSubscriptionExtend')
