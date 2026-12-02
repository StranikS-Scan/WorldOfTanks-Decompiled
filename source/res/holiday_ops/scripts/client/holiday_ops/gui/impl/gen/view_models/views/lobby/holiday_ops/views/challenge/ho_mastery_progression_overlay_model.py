# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/challenge/ho_mastery_progression_overlay_model.py
from frameworks.wulf import Array
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_purchase_model import HoPurchaseModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_mastery_progression_model import HoMasteryProgressionModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.mastery_reward_item_model import MasteryRewardItemModel

class HoMasteryProgressionOverlayModel(HoPurchaseModel):
    __slots__ = ('onGoToPetDen', 'onPreviewShow')

    def __init__(self, properties=12, commands=4):
        super(HoMasteryProgressionOverlayModel, self).__init__(properties=properties, commands=commands)

    @property
    def masteryProgression(self):
        return self._getViewModel(5)

    @staticmethod
    def getMasteryProgressionType():
        return HoMasteryProgressionModel

    def getIsPetSystemEnabled(self):
        return self._getBool(6)

    def setIsPetSystemEnabled(self, value):
        self._setBool(6, value)

    def getPriceWithDiscount(self):
        return self._getNumber(7)

    def setPriceWithDiscount(self, value):
        self._setNumber(7, value)

    def getDiscountPercent(self):
        return self._getNumber(8)

    def setDiscountPercent(self, value):
        self._setNumber(8, value)

    def getIsPurchasableReward(self):
        return self._getBool(9)

    def setIsPurchasableReward(self, value):
        self._setBool(9, value)

    def getAdditionalRewards(self):
        return self._getArray(10)

    def setAdditionalRewards(self, value):
        self._setArray(10, value)

    @staticmethod
    def getAdditionalRewardsType():
        return MasteryRewardItemModel

    def getMainReward(self):
        return self._getArray(11)

    def setMainReward(self, value):
        self._setArray(11, value)

    @staticmethod
    def getMainRewardType():
        return MasteryRewardItemModel

    def _initialize(self):
        super(HoMasteryProgressionOverlayModel, self)._initialize()
        self._addViewModelProperty('masteryProgression', HoMasteryProgressionModel())
        self._addBoolProperty('isPetSystemEnabled', True)
        self._addNumberProperty('priceWithDiscount', 0)
        self._addNumberProperty('discountPercent', 0)
        self._addBoolProperty('isPurchasableReward', False)
        self._addArrayProperty('additionalRewards', Array())
        self._addArrayProperty('mainReward', Array())
        self.onGoToPetDen = self._addCommand('onGoToPetDen')
        self.onPreviewShow = self._addCommand('onPreviewShow')
