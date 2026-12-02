# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/friends/ho_friends_view_model.py
from enum import IntEnum
from frameworks.wulf import Array, ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_widget_resource_box_model import HoWidgetResourceBoxModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.friends.friend_model import FriendModel

class LoadingState(IntEnum):
    PENDING = 1
    LOADED = 2
    FAILURE = 3


class HoFriendsViewModel(ViewModel):
    __slots__ = ('onGoToCollect', 'onGoToFriend', 'onChooseBestFriend', 'onDeleteBestFriend', 'onBannerChangeDisplay', 'pollCollectCooldown')

    def __init__(self, properties=10, commands=6):
        super(HoFriendsViewModel, self).__init__(properties=properties, commands=commands)

    @property
    def resourceBoxModel(self):
        return self._getViewModel(0)

    @staticmethod
    def getResourceBoxModelType():
        return HoWidgetResourceBoxModel

    def getFriends(self):
        return self._getArray(1)

    def setFriends(self, value):
        self._setArray(1, value)

    @staticmethod
    def getFriendsType():
        return FriendModel

    def getBestFriends(self):
        return self._getArray(2)

    def setBestFriends(self, value):
        self._setArray(2, value)

    @staticmethod
    def getBestFriendsType():
        return int

    def getTotalFriendsCount(self):
        return self._getNumber(3)

    def setTotalFriendsCount(self, value):
        self._setNumber(3, value)

    def getMaxBestFriendsCount(self):
        return self._getNumber(4)

    def setMaxBestFriendsCount(self, value):
        self._setNumber(4, value)

    def getShowBanner(self):
        return self._getBool(5)

    def setShowBanner(self, value):
        self._setBool(5, value)

    def getFriendListLoadingState(self):
        return LoadingState(self._getNumber(6))

    def setFriendListLoadingState(self, value):
        self._setNumber(6, value.value)

    def getRealm(self):
        return self._getString(7)

    def setRealm(self, value):
        self._setString(7, value)

    def getPossibleCollectAmount(self):
        return self._getNumber(8)

    def setPossibleCollectAmount(self, value):
        self._setNumber(8, value)

    def getIsFinished(self):
        return self._getBool(9)

    def setIsFinished(self, value):
        self._setBool(9, value)

    def _initialize(self):
        super(HoFriendsViewModel, self)._initialize()
        self._addViewModelProperty('resourceBoxModel', HoWidgetResourceBoxModel())
        self._addArrayProperty('friends', Array())
        self._addArrayProperty('bestFriends', Array())
        self._addNumberProperty('totalFriendsCount', 0)
        self._addNumberProperty('maxBestFriendsCount', 0)
        self._addBoolProperty('showBanner', False)
        self._addNumberProperty('friendListLoadingState')
        self._addStringProperty('realm', '')
        self._addNumberProperty('possibleCollectAmount', 0)
        self._addBoolProperty('isFinished', False)
        self.onGoToCollect = self._addCommand('onGoToCollect')
        self.onGoToFriend = self._addCommand('onGoToFriend')
        self.onChooseBestFriend = self._addCommand('onChooseBestFriend')
        self.onDeleteBestFriend = self._addCommand('onDeleteBestFriend')
        self.onBannerChangeDisplay = self._addCommand('onBannerChangeDisplay')
        self.pollCollectCooldown = self._addCommand('pollCollectCooldown')
