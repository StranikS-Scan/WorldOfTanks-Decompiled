# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/main_view_model.py
from enum import IntEnum
from frameworks.wulf import ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_model import HoChallengeModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.friend_challenge.ho_friend_challenge_view_model import HoFriendChallengeViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.friend_glade.ho_friend_glade_view_model import HoFriendGladeViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.friends.ho_friends_view_model import HoFriendsViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.gift_machine.ho_gift_machine_view_model import HoGiftMachineViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.glade.ho_glade_view_model import HoGladeViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.ho_back_button_model import HoBackButtonModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.ho_main_menu_model import HoMainMenuModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.ho_sidebar_model import HoSidebarModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.marketplace.ho_marketplace_view_model import HoMarketplaceViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.rewards_info.ho_levels_rewards_model import HoLevelsRewardsModel
from gui.impl.gen.view_models.views.lobby.common.router_model import RouterModel

class MainViews(IntEnum):
    GLADE = 0
    FRIENDS = 1
    CHALLENGE = 2
    MARKETPLACE = 3
    GIFT_MACHINE = 4
    REWARDS = 5
    FRIEND_GLADE = 6
    FRIEND_CHALLENGE = 7


class SwitchStates(IntEnum):
    DONE = 0
    DEFAULT = 1
    WITH_SWITCHING_OBJS = 2


class MainViewModel(ViewModel):
    __slots__ = ('onClose', 'onStartClose', 'onFadeInDone', 'onGlobalFadeIn', 'onGlobalFadeOut')

    def __init__(self, properties=16, commands=5):
        super(MainViewModel, self).__init__(properties=properties, commands=commands)

    @property
    def backButton(self):
        return self._getViewModel(0)

    @staticmethod
    def getBackButtonType():
        return HoBackButtonModel

    @property
    def gladeModel(self):
        return self._getViewModel(1)

    @staticmethod
    def getGladeModelType():
        return HoGladeViewModel

    @property
    def mainMenu(self):
        return self._getViewModel(2)

    @staticmethod
    def getMainMenuType():
        return HoMainMenuModel

    @property
    def sidebar(self):
        return self._getViewModel(3)

    @staticmethod
    def getSidebarType():
        return HoSidebarModel

    @property
    def marketplaceModel(self):
        return self._getViewModel(4)

    @staticmethod
    def getMarketplaceModelType():
        return HoMarketplaceViewModel

    @property
    def friendsModel(self):
        return self._getViewModel(5)

    @staticmethod
    def getFriendsModelType():
        return HoFriendsViewModel

    @property
    def rewardsModel(self):
        return self._getViewModel(6)

    @staticmethod
    def getRewardsModelType():
        return HoLevelsRewardsModel

    @property
    def challengeModel(self):
        return self._getViewModel(7)

    @staticmethod
    def getChallengeModelType():
        return HoChallengeModel

    @property
    def friendGladeModel(self):
        return self._getViewModel(8)

    @staticmethod
    def getFriendGladeModelType():
        return HoFriendGladeViewModel

    @property
    def friendChallengeModel(self):
        return self._getViewModel(9)

    @staticmethod
    def getFriendChallengeModelType():
        return HoFriendChallengeViewModel

    @property
    def giftMachineModel(self):
        return self._getViewModel(10)

    @staticmethod
    def getGiftMachineModelType():
        return HoGiftMachineViewModel

    @property
    def router(self):
        return self._getViewModel(11)

    @staticmethod
    def getRouterType():
        return RouterModel

    def getViewType(self):
        return MainViews(self._getNumber(12))

    def setViewType(self, value):
        self._setNumber(12, value.value)

    def getSwitchState(self):
        return SwitchStates(self._getNumber(13))

    def setSwitchState(self, value):
        self._setNumber(13, value.value)

    def getIsWaitingShown(self):
        return self._getBool(14)

    def setIsWaitingShown(self, value):
        self._setBool(14, value)

    def getIsGlobalFaded(self):
        return self._getBool(15)

    def setIsGlobalFaded(self, value):
        self._setBool(15, value)

    def _initialize(self):
        super(MainViewModel, self)._initialize()
        self._addViewModelProperty('backButton', HoBackButtonModel())
        self._addViewModelProperty('gladeModel', HoGladeViewModel())
        self._addViewModelProperty('mainMenu', HoMainMenuModel())
        self._addViewModelProperty('sidebar', HoSidebarModel())
        self._addViewModelProperty('marketplaceModel', HoMarketplaceViewModel())
        self._addViewModelProperty('friendsModel', HoFriendsViewModel())
        self._addViewModelProperty('rewardsModel', HoLevelsRewardsModel())
        self._addViewModelProperty('challengeModel', HoChallengeModel())
        self._addViewModelProperty('friendGladeModel', HoFriendGladeViewModel())
        self._addViewModelProperty('friendChallengeModel', HoFriendChallengeViewModel())
        self._addViewModelProperty('giftMachineModel', HoGiftMachineViewModel())
        self._addViewModelProperty('router', RouterModel())
        self._addNumberProperty('viewType')
        self._addNumberProperty('switchState')
        self._addBoolProperty('isWaitingShown', False)
        self._addBoolProperty('isGlobalFaded', False)
        self.onClose = self._addCommand('onClose')
        self.onStartClose = self._addCommand('onStartClose')
        self.onFadeInDone = self._addCommand('onFadeInDone')
        self.onGlobalFadeIn = self._addCommand('onGlobalFadeIn')
        self.onGlobalFadeOut = self._addCommand('onGlobalFadeOut')
