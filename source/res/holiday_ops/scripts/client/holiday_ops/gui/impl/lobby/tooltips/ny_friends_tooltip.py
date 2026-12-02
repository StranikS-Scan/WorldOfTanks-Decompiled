# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_friends_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency, time_utils
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_friends_tooltip import HoFriendsTooltip as HoFriendsTooltipModel
from holiday_ops.gui.game_control.friend_service_controller import BestFriendsDataKeys
from holiday_ops.skeletons.game_control import IFriendServiceController

class NyFriendsTooltip(ViewImpl):
    __friendsService = dependency.descriptor(IFriendServiceController)

    def __init__(self, kind, payload, friendId='', *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_friends_tooltips())
        settings.model = HoFriendsTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        self.__type = kind
        self.__payload = payload
        self.__friendId = friendId
        super(NyFriendsTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyFriendsTooltip, self).getViewModel()

    def _initialize(self, *args, **kwargs):
        super(NyFriendsTooltip, self)._initialize()
        with self.viewModel.transaction() as model:
            model.setType(self.__type)
            model.setPayload(self.__payload)
            if self.__friendId:
                cooldown = self.__getCooldown(self.__friendId)
                if cooldown > 0:
                    model.setCooldown(cooldown)

    def __getCooldown(self, friendId):
        bestFriendInfo = self.__friendsService.bestFriendList.get(friendId, None)
        if bestFriendInfo is not None:
            cooldown = self.__cooldown(bestFriendInfo[BestFriendsDataKeys.RESOURCES_COOLDOWN])
            return cooldown
        else:
            return 0

    @staticmethod
    def __cooldown(timeTill):
        cd = timeTill - time_utils.getServerUTCTime()
        return 0 if cd <= 0 else cd + time_utils.ONE_MINUTE
