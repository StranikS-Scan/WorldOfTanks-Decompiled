# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/dialogs/resources_converter/resources_convert_dialog_model.py
from frameworks.wulf import Array, ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resource_model import HoResourceModel

class ResourcesConvertDialogModel(ViewModel):
    __slots__ = ('onAccept', 'onCancel')

    def __init__(self, properties=4, commands=2):
        super(ResourcesConvertDialogModel, self).__init__(properties=properties, commands=commands)

    @property
    def resourceFrom(self):
        return self._getViewModel(0)

    @staticmethod
    def getResourceFromType():
        return HoResourceModel

    @property
    def resourceTo(self):
        return self._getViewModel(1)

    @staticmethod
    def getResourceToType():
        return HoResourceModel

    def getResources(self):
        return self._getArray(2)

    def setResources(self, value):
        self._setArray(2, value)

    @staticmethod
    def getResourcesType():
        return HoResourceModel

    def getIsWalletAvailable(self):
        return self._getBool(3)

    def setIsWalletAvailable(self, value):
        self._setBool(3, value)

    def _initialize(self):
        super(ResourcesConvertDialogModel, self)._initialize()
        self._addViewModelProperty('resourceFrom', HoResourceModel())
        self._addViewModelProperty('resourceTo', HoResourceModel())
        self._addArrayProperty('resources', Array())
        self._addBoolProperty('isWalletAvailable', True)
        self.onAccept = self._addCommand('onAccept')
        self.onCancel = self._addCommand('onCancel')
