# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/glade/ho_resource_collector_model.py
from enum import Enum
from frameworks.wulf import ViewModel

class CollectState(Enum):
    AVAILABLE = 'available'
    AVAILABLEEXTRA = 'availableExtra'
    COLLECTED = 'collected'
    UNAVAILABLE = 'unavailable'
    UNAVAILABLEEXTRA = 'unavailableExtra'
    FINISHED = 'finished'
    FINISHEDHIDDEN = 'finishedHidden'


class HoResourceCollectorModel(ViewModel):
    __slots__ = ('onCollect', 'onHideFinishedStatus', 'pollCollectCooldown')

    def __init__(self, properties=6, commands=3):
        super(HoResourceCollectorModel, self).__init__(properties=properties, commands=commands)

    def getCollectState(self):
        return CollectState(self._getString(0))

    def setCollectState(self, value):
        self._setString(0, value.value)

    def getBaseCollectAmount(self):
        return self._getNumber(1)

    def setBaseCollectAmount(self, value):
        self._setNumber(1, value)

    def getExtraCollectAmount(self):
        return self._getNumber(2)

    def setExtraCollectAmount(self, value):
        self._setNumber(2, value)

    def getCooldown(self):
        return self._getNumber(3)

    def setCooldown(self, value):
        self._setNumber(3, value)

    def getSkippedDays(self):
        return self._getNumber(4)

    def setSkippedDays(self, value):
        self._setNumber(4, value)

    def getIsTriggerHintAnimationShown(self):
        return self._getBool(5)

    def setIsTriggerHintAnimationShown(self, value):
        self._setBool(5, value)

    def _initialize(self):
        super(HoResourceCollectorModel, self)._initialize()
        self._addStringProperty('collectState')
        self._addNumberProperty('baseCollectAmount', 0)
        self._addNumberProperty('extraCollectAmount', 0)
        self._addNumberProperty('cooldown', 0)
        self._addNumberProperty('skippedDays', 0)
        self._addBoolProperty('isTriggerHintAnimationShown', False)
        self.onCollect = self._addCommand('onCollect')
        self.onHideFinishedStatus = self._addCommand('onHideFinishedStatus')
        self.pollCollectCooldown = self._addCommand('pollCollectCooldown')
