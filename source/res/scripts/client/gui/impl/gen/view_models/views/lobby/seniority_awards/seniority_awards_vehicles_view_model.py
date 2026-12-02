# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/gen/view_models/views/lobby/seniority_awards/seniority_awards_vehicles_view_model.py
from enum import Enum
from gui.impl.gen.view_models.views.lobby.seniority_awards.enums import ShopOnOpenState
from frameworks.wulf import Array, ViewModel
from gui.impl.gen.view_models.views.lobby.seniority_awards.seniority_awards_vehicle_model import SeniorityAwardsVehicleModel

class ViewState(Enum):
    SELECTION = 'selection'
    VIEW_REWARD_AFTER_SELECTION = 'viewRewardAfterSelection'
    VIEW_REWARD = 'viewReward'


class SeniorityAwardsVehiclesViewModel(ViewModel):
    __slots__ = ('onMoreRewards', 'onGoToHangar', 'onClose', 'onSelectVehicleReward', 'onShopBtnClick')

    def __init__(self, properties=11, commands=5):
        super(SeniorityAwardsVehiclesViewModel, self).__init__(properties=properties, commands=commands)

    def getCategory(self):
        return self._getString(0)

    def setCategory(self, value):
        self._setString(0, value)

    def getMaxCategory(self):
        return self._getString(1)

    def setMaxCategory(self, value):
        self._setString(1, value)

    def getShowWelcomeScreen(self):
        return self._getBool(2)

    def setShowWelcomeScreen(self, value):
        self._setBool(2, value)

    def getYears(self):
        return self._getNumber(3)

    def setYears(self, value):
        self._setNumber(3, value)

    def getVehicles(self):
        return self._getArray(4)

    def setVehicles(self, value):
        self._setArray(4, value)

    @staticmethod
    def getVehiclesType():
        return SeniorityAwardsVehicleModel

    def getViewState(self):
        return ViewState(self._getString(5))

    def setViewState(self, value):
        self._setString(5, value.value)

    def getAvailableRewardsCount(self):
        return self._getNumber(6)

    def setAvailableRewardsCount(self, value):
        self._setNumber(6, value)

    def getSpecialCurrencyCount(self):
        return self._getNumber(7)

    def setSpecialCurrencyCount(self, value):
        self._setNumber(7, value)

    def getShopOnOpenState(self):
        return ShopOnOpenState(self._getString(8))

    def setShopOnOpenState(self, value):
        self._setString(8, value.value)

    def getIsInitialFlow(self):
        return self._getBool(9)

    def setIsInitialFlow(self, value):
        self._setBool(9, value)

    def getIsOtgRewardsAvailable(self):
        return self._getBool(10)

    def setIsOtgRewardsAvailable(self, value):
        self._setBool(10, value)

    def _initialize(self):
        super(SeniorityAwardsVehiclesViewModel, self)._initialize()
        self._addStringProperty('category', '')
        self._addStringProperty('maxCategory', '')
        self._addBoolProperty('showWelcomeScreen', False)
        self._addNumberProperty('years', 0)
        self._addArrayProperty('vehicles', Array())
        self._addStringProperty('viewState', ViewState.VIEW_REWARD.value)
        self._addNumberProperty('availableRewardsCount', 0)
        self._addNumberProperty('specialCurrencyCount', -1)
        self._addStringProperty('shopOnOpenState', ShopOnOpenState.DISABLED.value)
        self._addBoolProperty('isInitialFlow', False)
        self._addBoolProperty('isOtgRewardsAvailable', False)
        self.onMoreRewards = self._addCommand('onMoreRewards')
        self.onGoToHangar = self._addCommand('onGoToHangar')
        self.onClose = self._addCommand('onClose')
        self.onSelectVehicleReward = self._addCommand('onSelectVehicleReward')
        self.onShopBtnClick = self._addCommand('onShopBtnClick')
