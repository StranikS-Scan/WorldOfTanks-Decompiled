# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/components/ho_resources_balance_model.py
from enum import Enum
from frameworks.wulf import Array, ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resource_model import HoResourceModel

class CollectState(Enum):
    AVAILABLE = 'available'
    AVAILABLEEXTRA = 'availableExtra'
    COLLECTED = 'collected'
    FINISHED = 'finished'
    UNAVAILABLE = 'unavailable'


class HoResourcesBalanceModel(ViewModel):
    __slots__ = ('onCollectResources', 'onGoToResources', 'pollCollectCooldown')

    def __init__(self, properties=7, commands=3):
        super(HoResourcesBalanceModel, self).__init__(properties=properties, commands=commands)

    def getCollectCooldown(self):
        return self._getNumber(0)

    def setCollectCooldown(self, value):
        self._setNumber(0, value)

    def getCollectState(self):
        return CollectState(self._getString(1))

    def setCollectState(self, value):
        self._setString(1, value.value)

    def getIsResourcesTabOpen(self):
        return self._getBool(2)

    def setIsResourcesTabOpen(self, value):
        self._setBool(2, value)

    def getIsWalletAvailable(self):
        return self._getBool(3)

    def setIsWalletAvailable(self, value):
        self._setBool(3, value)

    def getResources(self):
        return self._getArray(4)

    def setResources(self, value):
        self._setArray(4, value)

    @staticmethod
    def getResourcesType():
        return HoResourceModel

    def getIsHintVisible(self):
        return self._getBool(5)

    def setIsHintVisible(self, value):
        self._setBool(5, value)

    def getIsFriendHangar(self):
        return self._getBool(6)

    def setIsFriendHangar(self, value):
        self._setBool(6, value)

    def _initialize(self):
        super(HoResourcesBalanceModel, self)._initialize()
        self._addNumberProperty('collectCooldown', 0)
        self._addStringProperty('collectState')
        self._addBoolProperty('isResourcesTabOpen', False)
        self._addBoolProperty('isWalletAvailable', False)
        self._addArrayProperty('resources', Array())
        self._addBoolProperty('isHintVisible', False)
        self._addBoolProperty('isFriendHangar', False)
        self.onCollectResources = self._addCommand('onCollectResources')
        self.onGoToResources = self._addCommand('onGoToResources')
        self.pollCollectCooldown = self._addCommand('pollCollectCooldown')
