# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/challenge/bundle_reward_item_model.py
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.reward_item_model import RewardItemModel

class BundleRewardItemModel(RewardItemModel):
    __slots__ = ()

    def __init__(self, properties=17, commands=0):
        super(BundleRewardItemModel, self).__init__(properties=properties, commands=commands)

    def getIntCD(self):
        return self._getNumber(16)

    def setIntCD(self, value):
        self._setNumber(16, value)

    def _initialize(self):
        super(BundleRewardItemModel, self)._initialize()
        self._addNumberProperty('intCD', 0)
