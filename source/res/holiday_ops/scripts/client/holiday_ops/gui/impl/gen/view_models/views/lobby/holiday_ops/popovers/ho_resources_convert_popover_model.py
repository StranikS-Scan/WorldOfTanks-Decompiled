# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/popovers/ho_resources_convert_popover_model.py
from frameworks.wulf import Array, ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resource_model import HoResourceModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.popovers.ho_resources_convert_rate import HoResourcesConvertRate

class HoResourcesConvertPopoverModel(ViewModel):
    __slots__ = ('onConvertClick', 'onGoToRewardKits', 'onGoToQuests', 'onChangeResourcesType')

    def __init__(self, properties=7, commands=4):
        super(HoResourcesConvertPopoverModel, self).__init__(properties=properties, commands=commands)

    @property
    def convertRate(self):
        return self._getViewModel(0)

    @staticmethod
    def getConvertRateType():
        return HoResourcesConvertRate

    def getIsWalletAvailable(self):
        return self._getBool(1)

    def setIsWalletAvailable(self, value):
        self._setBool(1, value)

    def getResourceTypeFrom(self):
        return self._getString(2)

    def setResourceTypeFrom(self, value):
        self._setString(2, value)

    def getResourceTypeTo(self):
        return self._getString(3)

    def setResourceTypeTo(self, value):
        self._setString(3, value)

    def getIsBoxesAvailable(self):
        return self._getBool(4)

    def setIsBoxesAvailable(self, value):
        self._setBool(4, value)

    def getIsExternal(self):
        return self._getBool(5)

    def setIsExternal(self, value):
        self._setBool(5, value)

    def getAvailableResources(self):
        return self._getArray(6)

    def setAvailableResources(self, value):
        self._setArray(6, value)

    @staticmethod
    def getAvailableResourcesType():
        return HoResourceModel

    def _initialize(self):
        super(HoResourcesConvertPopoverModel, self)._initialize()
        self._addViewModelProperty('convertRate', HoResourcesConvertRate())
        self._addBoolProperty('isWalletAvailable', False)
        self._addStringProperty('resourceTypeFrom', '')
        self._addStringProperty('resourceTypeTo', '')
        self._addBoolProperty('isBoxesAvailable', False)
        self._addBoolProperty('isExternal', False)
        self._addArrayProperty('availableResources', Array())
        self.onConvertClick = self._addCommand('onConvertClick')
        self.onGoToRewardKits = self._addCommand('onGoToRewardKits')
        self.onGoToQuests = self._addCommand('onGoToQuests')
        self.onChangeResourcesType = self._addCommand('onChangeResourcesType')
