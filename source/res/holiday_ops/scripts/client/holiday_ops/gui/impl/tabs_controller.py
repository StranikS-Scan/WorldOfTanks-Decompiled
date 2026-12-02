# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/tabs_controller.py
from __future__ import absolute_import
from account_helpers.AccountSettings import HolidayOps
from gui.impl.common.tabs_controller import TabsController, tabUpdateFunc
from gui.shared.utils import decorators
from helpers import dependency, time_utils
from holiday_ops.gui.ho_constants import HOWidgetTopMenu, DAYS_BETWEEN_FRIEND_TAB_REMINDER, NyTabBarMainView, NyTabBarFriendGladeView, HOTabBarChallengeView, NyTabBarMarketplaceView
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_main_menu_tab_model import HoMainMenuTabModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_tab_model import HoTabModel
from holiday_ops.helpers.celebrity_quests_helpers import hasCelebrityBubble, isUnseenCelebrityQuestsAvailable, checkIsAllAvailableDiscountApplied, getTotalSacksCount, isSackOwnerPageVisited
from holiday_ops.helpers.ho_piggy_bank_helper import getPiggyBankStatus
from holiday_ops.helpers.ho_resource_collecting_helper import isCollectingAvailable
from holiday_ops.helpers.holiday_ops_helper import getHolidayOpsSetting, setHolidayOpsSetting
from holiday_ops.skeletons.game_control import IHolidayOpsController, IGiftMachineController, IHolidayOpsTriggerHintsController, IFriendServiceController
from holiday_ops_common.ho_constants import HOATMReward
from skeletons.gui.game_control import IWalletController
from skeletons.gui.shared import IItemsCache

class HOTabsController(TabsController):
    __slots__ = ('_iconNamePostfix', '_selectedTabIdx')

    def __init__(self, autoCreating=True, iconNamePostfix=''):
        super(HOTabsController, self).__init__(autoCreating)
        self._iconNamePostfix = iconNamePostfix
        self._selectedTabIdx = 0

    @property
    def tabs(self):
        return self._getTabs()

    def getSelectedTabIdx(self):
        return self._selectedTabIdx

    def setSelectedTabIdx(self, idx):
        if 0 <= idx < len(self._getTabs()):
            self._selectedTabIdx = idx

    def selectTab(self, tabName):
        tabs = self._getTabs()
        self._selectedTabIdx = tabs.index(tabName) if tabName in tabs else 0

    def getSelectedName(self, tabsArray):
        return tabsArray[self._selectedTabIdx].getName() if self._selectedTabIdx < len(tabsArray) else None

    def getCurrentTabName(self):
        tabsArray = self._getTabs()
        return tabsArray[self._selectedTabIdx] if self._selectedTabIdx < len(tabsArray) else None

    def isTabActive(self, tabName):
        return tabName in self._getTabs()

    def updateTabModels(self, tabsArray):
        self._autoCreating = len(tabsArray) != len(self._getTabs())
        super(HOTabsController, self).updateTabModels(tabsArray)

    def updateTabsModel(self, tabsName, tabsArray):
        for viewModel in tabsArray:
            name = viewModel.getName()
            if name in tabsName:
                self._tabs[name](self, viewModel)

    def getCustomTabsKeyUpdate(self):
        return {}

    def getDefaultTab(self):
        tabs = self._getTabs()
        return tabs[0] if tabs else super(HOTabsController, self).getDefaultTab()

    def getSettingKeysForUpdate(self):
        return set()

    def clearData(self):
        pass

    def _createViewModel(self, name):
        modelCls = self._getModelCls()
        viewModel = modelCls()
        viewModel.setIconName(name + self._iconNamePostfix)
        return viewModel

    def _getModelCls(self):
        return HoTabModel

    def _getTabs(self, **kwargs):
        tabs = super(HOTabsController, self)._getTabs(**kwargs)
        return [ tab for tab in tabs if self._tabActive(tab) ]

    @staticmethod
    def _tabActive(_):
        return True


class HOMainTabsController(HOTabsController):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __triggerHintsController = dependency.descriptor(IHolidayOpsTriggerHintsController)
    __giftMachineCtrl = dependency.descriptor(IGiftMachineController)
    __friendsService = dependency.descriptor(IFriendServiceController)
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, autoCreating=True):
        super(HOMainTabsController, self).__init__(autoCreating)
        self.__isFriendHangar = False

    def getIsFriendHangar(self):
        return self.__isFriendHangar

    def updateIsFriendHangar(self, isFriendHangar):
        self.__isFriendHangar = isFriendHangar

    def selectTab(self, tabName):
        super(HOMainTabsController, self).selectTab(tabName)
        if tabName == HOATMReward.ShortName.MARKETPLACE:
            if not getHolidayOpsSetting(HolidayOps.HO_MARKET_PLACE_PAGE_VISITED):
                setHolidayOpsSetting(HolidayOps.HO_MARKET_PLACE_PAGE_VISITED, True)

    def _getModelCls(self):
        return HoMainMenuTabModel

    @tabUpdateFunc(HOWidgetTopMenu.GLADE)
    def _updateGlade(self, viewModel, _=False):
        viewModel.setUnseenCount(self.__hoController.checkForNewToys())

    @tabUpdateFunc(HOWidgetTopMenu.REWARDS)
    def _updateRewards(self, viewModel, _=False):
        pass

    @tabUpdateFunc(HOWidgetTopMenu.MARKETPLACE)
    def _updateMarketplace(self, viewModel, _=False):
        flag = getHolidayOpsSetting(HolidayOps.HO_MARKET_PLACE_PAGE_VISITED)
        if flag is not None:
            if flag is False and self._getTabs()[self.getSelectedTabIdx()] == HOATMReward.ShortName.MARKETPLACE:
                setHolidayOpsSetting(HolidayOps.HO_MARKET_PLACE_PAGE_VISITED, True)
                flag = True
            viewModel.setUnseenCount(not flag)
        return

    @tabUpdateFunc(HOWidgetTopMenu.FRIENDS)
    @decorators.adisp_process()
    def _updateFriends(self, viewModel, _=False):
        isFriendServiceEnabled = self.__friendsService.isServiceEnabled
        viewModel.setIsEnabled(isFriendServiceEnabled)
        if not isFriendServiceEnabled:
            return
        currentTime = time_utils.getServerUTCTime()
        lastSeenTime = getHolidayOpsSetting(HolidayOps.HO_NO_FRIENDS_PAGE_RESET_TIME)
        resetTimeDelta = DAYS_BETWEEN_FRIEND_TAB_REMINDER * time_utils.ONE_DAY
        friendsListUpdated = self.__friendsService.hasBeenUpdatedOnce
        if not friendsListUpdated:
            friendsListUpdated = yield self.__friendsService.updateFriendList()
        if friendsListUpdated:
            friendList = self.__friendsService.friendList
            if not friendList and (lastSeenTime == 0 or currentTime >= lastSeenTime + resetTimeDelta):
                viewModel.setUnseenCount(True)
                return
        _, completedQuestsCount, receivedRewardsCount, _ = getPiggyBankStatus()
        if receivedRewardsCount < completedQuestsCount:
            viewModel.setUnseenCount(True)
            return
        viewModel.setUnseenCount(False)

    @tabUpdateFunc(HOWidgetTopMenu.CHALLENGE)
    def _updateChallenge(self, viewModel, _=False):
        viewModel.setUnseenCount(hasCelebrityBubble())

    @tabUpdateFunc(HOWidgetTopMenu.GIFT_MACHINE)
    def _updateGiftMachine(self, viewModel, _=False):
        viewModel.setInfoCount(self.__hoController.currencies.getCoinsCount())
        viewModel.setUnseenCount(not self.__giftMachineCtrl.isBuyCoinVisited)

    @tabUpdateFunc(HOWidgetTopMenu.FRIEND_GLADE)
    def _updateFriendGlade(self, viewModel, _=False):
        pass

    @tabUpdateFunc(HOWidgetTopMenu.FRIEND_CHALLENGE)
    def _updateFriendChallenge(self, viewModel, _=False):
        pass

    def tabOrderKey(self, tabName):
        return self._getTabs().index(tabName)

    def _getTabs(self, **kwargs):
        return HOWidgetTopMenu.ALL_FRIEND_HANGAR if self.__isFriendHangar else HOWidgetTopMenu.ALL_PLAYER_HANGAR


class GladeTabsController(HOTabsController):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __triggerHintsController = dependency.descriptor(IHolidayOpsTriggerHintsController)

    @tabUpdateFunc(NyTabBarMainView.TOWN)
    def _updateTown(self, viewModel, _=False):
        pass

    @tabUpdateFunc(NyTabBarMainView.FIR)
    def _updateFir(self, viewModel, _=False):
        viewModel.setUnseenCount(self.__hoController.checkForNewToysByType(NyTabBarMainView.FIR))

    @tabUpdateFunc(NyTabBarMainView.FAIR)
    def _updateFair(self, viewModel, _=False):
        viewModel.setUnseenCount(self.__hoController.checkForNewToysByType(NyTabBarMainView.FAIR))

    @tabUpdateFunc(NyTabBarMainView.INSTALLATION)
    def _updateInstallation(self, viewModel, _=False):
        viewModel.setUnseenCount(self.__hoController.checkForNewToysByType(NyTabBarMainView.INSTALLATION))

    @tabUpdateFunc(NyTabBarMainView.RESOURCES)
    def _updateResources(self, viewModel, _=False):
        collectingAvailable = isCollectingAvailable()
        __wallet = dependency.instance(IWalletController)
        viewModel.setUnseenCount(collectingAvailable and __wallet.isAvailable)
        viewModel.setIsCompleted(not collectingAvailable and __wallet.isAvailable)

    def tabOrderKey(self, tabName):
        return NyTabBarMainView.ALL.index(tabName)


class FriendGladeTabsController(HOTabsController):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __friendsService = dependency.descriptor(IFriendServiceController)

    def clearData(self):
        self._selectedTabIdx = 0

    @tabUpdateFunc(NyTabBarFriendGladeView.TOWN)
    def _updateTown(self, viewModel, _=False):
        pass

    @tabUpdateFunc(NyTabBarFriendGladeView.FIR)
    def _updateFir(self, viewModel, _=False):
        pass

    @tabUpdateFunc(NyTabBarFriendGladeView.FAIR)
    def _updateFair(self, viewModel, _=False):
        pass

    @tabUpdateFunc(NyTabBarFriendGladeView.INSTALLATION)
    def _updateInstallation(self, viewModel, _=False):
        pass

    @tabUpdateFunc(NyTabBarFriendGladeView.RESOURCES)
    def _updateResources(self, viewModel, _=False):
        hasCooldown = bool(self.__friendsService.getFriendCollectingCooldownTime())
        isBestFriend = self.__friendsService.friendHangarSpaId in self.__friendsService.bestFriendList
        viewModel.setUnseenCount(isBestFriend and not hasCooldown)
        viewModel.setIsCompleted(hasCooldown)

    def tabOrderKey(self, tabName):
        return NyTabBarFriendGladeView.ALL.index(tabName)


class ChallengeTabsController(HOTabsController):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __triggerHintsController = dependency.descriptor(IHolidayOpsTriggerHintsController)

    def __init__(self, autoCreating=True):
        super(ChallengeTabsController, self).__init__(autoCreating, iconNamePostfix='Challenge')

    def getSettingKeysForUpdate(self):
        return {HolidayOps.HO_SACK_OWNER_PAGE_VISITED, HolidayOps.HO_CELEBRITY_DAY_QUESTS_VISITED_MASK, HolidayOps.HO_CELEBRITY_ADV_QUESTS_VISITED_MASK}

    @tabUpdateFunc(HOTabBarChallengeView.TOURNAMENT)
    def _updateTournament(self, viewModel, _=False):
        viewModel.setUnseenCount(isUnseenCelebrityQuestsAvailable() or not checkIsAllAvailableDiscountApplied())

    @tabUpdateFunc(HOTabBarChallengeView.GUEST_A)
    def _updateCelebrityA(self, viewModel, _=False):
        pass

    @tabUpdateFunc(HOTabBarChallengeView.SACK_OWNER)
    def _updateSackOwner(self, viewModel, _=False):
        if self.__hoController.isSackOwnerTokenReceived():
            sacksCount = getTotalSacksCount()
            viewModel.setUnseenCount(not isSackOwnerPageVisited() or sacksCount > 0)

    @tabUpdateFunc(HOTabBarChallengeView.HEADQUARTERS)
    def _updateStaff(self, viewModel, _=False):
        pass

    def tabOrderKey(self, tabName):
        return HOTabBarChallengeView.ALL.index(tabName)


class MarketplaceTabsController(HOTabsController):

    def __init__(self, autoCreating=True):
        super(MarketplaceTabsController, self).__init__(autoCreating, iconNamePostfix='Reward')

    @tabUpdateFunc(NyTabBarMarketplaceView.VISIBLE_CATEGORIES[0])
    def _updateCategory1(self, viewModel, _=False):
        pass

    @tabUpdateFunc(NyTabBarMarketplaceView.VISIBLE_CATEGORIES[1])
    def _updateCategory2(self, viewModel, _=False):
        pass

    @tabUpdateFunc(NyTabBarMarketplaceView.VISIBLE_CATEGORIES[2])
    def _updateCategory3(self, viewModel, _=False):
        pass

    @tabUpdateFunc(NyTabBarMarketplaceView.VISIBLE_CATEGORIES[3])
    def _updateCategory4(self, viewModel, _=False):
        pass

    @tabUpdateFunc(NyTabBarMarketplaceView.VISIBLE_CATEGORIES[4])
    def _updateCategory5(self, viewModel, _=False):
        pass

    @tabUpdateFunc(NyTabBarMarketplaceView.VISIBLE_CATEGORIES[5])
    def _updatePreviousCategory(self, viewModel, _=False):
        pass

    def tabOrderKey(self, tabName):
        return NyTabBarMarketplaceView.VISIBLE_CATEGORIES.index(tabName)
