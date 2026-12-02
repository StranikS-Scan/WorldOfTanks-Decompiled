# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/ho_sidebar_model.py
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_trigger_hint_tabs_model import HoTriggerHintTabsModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.ho_sidebar_common_model import HoSidebarCommonModel

class HoSidebarModel(HoSidebarCommonModel):
    __slots__ = ()
    VIEW_NAME_GLADE = 'glade'
    VIEW_NAME_FRIEND_GLADE = 'friendGlade'
    VIEW_NAME_CHALLENGE = 'challenge'
    VIEW_NAME_MARKETPLACE = 'marketplace'

    def __init__(self, properties=3, commands=0):
        super(HoSidebarModel, self).__init__(properties=properties, commands=commands)

    @property
    def triggerHintTabs(self):
        return self._getViewModel(2)

    @staticmethod
    def getTriggerHintTabsType():
        return HoTriggerHintTabsModel

    def _initialize(self):
        super(HoSidebarModel, self)._initialize()
        self._addViewModelProperty('triggerHintTabs', HoTriggerHintTabsModel())
