# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/glade/group_slots_model.py
from frameworks.wulf import ViewModel
from gui.impl.wrappers.user_list_model import UserListModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.glade.slot_model import SlotModel

class GroupSlotsModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=1, commands=0):
        super(GroupSlotsModel, self).__init__(properties=properties, commands=commands)

    @property
    def slots(self):
        return self._getViewModel(0)

    @staticmethod
    def getSlotsType():
        return SlotModel

    def _initialize(self):
        super(GroupSlotsModel, self)._initialize()
        self._addViewModelProperty('slots', UserListModel())
