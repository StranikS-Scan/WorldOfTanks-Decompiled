# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/dialogs/hangar_name/name_change_dialog_model.py
from frameworks.wulf import ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_hangar_name_model import HoHangarNameModel

class NameChangeDialogModel(ViewModel):
    __slots__ = ('onAccept', 'onCancel')

    def __init__(self, properties=2, commands=2):
        super(NameChangeDialogModel, self).__init__(properties=properties, commands=commands)

    @property
    def hangarName(self):
        return self._getViewModel(0)

    @staticmethod
    def getHangarNameType():
        return HoHangarNameModel

    def getHasChanges(self):
        return self._getBool(1)

    def setHasChanges(self, value):
        self._setBool(1, value)

    def _initialize(self):
        super(NameChangeDialogModel, self)._initialize()
        self._addViewModelProperty('hangarName', HoHangarNameModel())
        self._addBoolProperty('hasChanges', False)
        self.onAccept = self._addCommand('onAccept')
        self.onCancel = self._addCommand('onCancel')
