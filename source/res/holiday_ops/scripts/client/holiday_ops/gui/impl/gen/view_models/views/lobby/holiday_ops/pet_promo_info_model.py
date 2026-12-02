# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/pet_promo_info_model.py
from frameworks.wulf import ViewModel

class PetPromoInfoModel(ViewModel):
    __slots__ = ('onChallengeSelect', 'onPurchaseSelect')
    PATH = 'coui://holiday_ops/gui/gameface/_dist/production/mono/plugins/holiday_ops/pet_promo_info/pet_promo_info.js'

    def __init__(self, properties=0, commands=2):
        super(PetPromoInfoModel, self).__init__(properties=properties, commands=commands)

    def _initialize(self):
        super(PetPromoInfoModel, self)._initialize()
        self.onChallengeSelect = self._addCommand('onChallengeSelect')
        self.onPurchaseSelect = self._addCommand('onPurchaseSelect')
