# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/friend_glade/ho_friend_glade_view_model.py
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_hangar_name_model import HoHangarNameModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_toy_slots_bar_model import HoToySlotsBarModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_widget_resource_box_model import HoWidgetResourceBoxModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.base.ho_scene_rotatable_view import HoSceneRotatableView
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.friend_glade.ho_resources_view_model import HoResourcesViewModel

class HoFriendGladeViewModel(HoSceneRotatableView):
    __slots__ = ('collect', 'setFavoriteFriend')

    def __init__(self, properties=8, commands=4):
        super(HoFriendGladeViewModel, self).__init__(properties=properties, commands=commands)

    @property
    def resourceBoxModel(self):
        return self._getViewModel(1)

    @staticmethod
    def getResourceBoxModelType():
        return HoWidgetResourceBoxModel

    @property
    def resourcesViewModel(self):
        return self._getViewModel(2)

    @staticmethod
    def getResourcesViewModelType():
        return HoResourcesViewModel

    @property
    def toySlotsBar(self):
        return self._getViewModel(3)

    @staticmethod
    def getToySlotsBarType():
        return HoToySlotsBarModel

    @property
    def hangarName(self):
        return self._getViewModel(4)

    @staticmethod
    def getHangarNameType():
        return HoHangarNameModel

    def getTabName(self):
        return self._getString(5)

    def setTabName(self, value):
        self._setString(5, value)

    def getIsFirstVisit(self):
        return self._getBool(6)

    def setIsFirstVisit(self, value):
        self._setBool(6, value)

    def getFriendName(self):
        return self._getString(7)

    def setFriendName(self, value):
        self._setString(7, value)

    def _initialize(self):
        super(HoFriendGladeViewModel, self)._initialize()
        self._addViewModelProperty('resourceBoxModel', HoWidgetResourceBoxModel())
        self._addViewModelProperty('resourcesViewModel', HoResourcesViewModel())
        self._addViewModelProperty('toySlotsBar', HoToySlotsBarModel())
        self._addViewModelProperty('hangarName', HoHangarNameModel())
        self._addStringProperty('tabName', '')
        self._addBoolProperty('isFirstVisit', False)
        self._addStringProperty('friendName', '')
        self.collect = self._addCommand('collect')
        self.setFavoriteFriend = self._addCommand('setFavoriteFriend')
