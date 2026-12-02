# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/friend_challenge/ho_friend_challenge_view_model.py
from frameworks.wulf import Array
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.base.ho_scene_rotatable_view import HoSceneRotatableView
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.friend_challenge.friend_challenge_card_model import FriendChallengeCardModel

class HoFriendChallengeViewModel(HoSceneRotatableView):
    __slots__ = ()

    def __init__(self, properties=3, commands=2):
        super(HoFriendChallengeViewModel, self).__init__(properties=properties, commands=commands)

    def getChallengeList(self):
        return self._getArray(1)

    def setChallengeList(self, value):
        self._setArray(1, value)

    @staticmethod
    def getChallengeListType():
        return FriendChallengeCardModel

    def getFriendName(self):
        return self._getString(2)

    def setFriendName(self, value):
        self._setString(2, value)

    def _initialize(self):
        super(HoFriendChallengeViewModel, self)._initialize()
        self._addArrayProperty('challengeList', Array())
        self._addStringProperty('friendName', '')
