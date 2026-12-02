# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: one_time_gift/scripts/client/one_time_gift/gui/impl/lobby/awards/branch_reward_view.py
from __future__ import absolute_import
from helpers import dependency
from gui.impl.gen import R
from gui.impl.lobby.common.view_helpers import packBonusModelAndTooltipData
from gui.Scaleform.daapi.view.lobby.store.browser.shop_helpers import getPlayerSeniorityAwardsUrl
from gui.shared.event_dispatcher import showShop
from skeletons.gui.game_control import ISeniorityAwardsController
from skeletons.gui.shared import IItemsCache
from one_time_gift.gui.impl.lobby.awards.base_reward_view import BaseRewardView
from one_time_gift.gui.impl.lobby.awards.packers import getOTGVehicleRewardsBonusPacker, composeVehicleBonuses
from one_time_gift.skeletons.gui.game_control import IOneTimeGiftController
from one_time_gift.gui.impl.gen.view_models.views.lobby.one_time_gift_reward_view_model import RewardType
from one_time_gift.gui.impl.gen.view_models.views.lobby.one_time_gift_view_model import MainViews
from one_time_gift_common.one_time_gift_constants import BranchListType
_TYPES_ORDER = ('lightTank', 'mediumTank', 'heavyTank', 'AT-SPG', 'SPG')

@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def _vehicleBonusSortKey(vehicleBonus, itemsCache=None):
    for vehCD in vehicleBonus.getValue():
        vehicle = itemsCache.items.getItemByCD(vehCD)
        if vehicle is not None:
            return (vehicle.level, _TYPES_ORDER.index(vehicle.type))

    return (-1, -1)


class BranchRewardView(BaseRewardView):
    _oneTimeGiftController = dependency.descriptor(IOneTimeGiftController)
    _seniorityAwardsCtrl = dependency.descriptor(ISeniorityAwardsController)
    _REWARD_TYPE = RewardType.BRANCH_REWARD

    @property
    def viewId(self):
        return MainViews.BRANCH_REWARD

    def _composeRewards(self, bonuses):
        return composeVehicleBonuses(bonuses)

    def _setResources(self, vm):
        locales = R.strings.one_time_gift.awards.branchReward
        vm.setTitle(locales.title())
        vm.setBackground(R.images.gui.maps.icons.achievements.bg_summary())
        if self._oneTimeGiftController.isSimplifiedOtg():
            coins = self._oneTimeGiftController.getWDRShopCoins()
            if coins > 0:
                vm.setDefaultButtonTitle(locales.button.toStore())
            else:
                vm.setDefaultButtonTitle(locales.button.affirmative())
            vm.setWdrCoinCount(coins)
            return
        if self.__canSelectAnotherBranch():
            vm.setDefaultButtonTitle(locales.button.selectAnotherBranch())
        elif not self._oneTimeGiftController.isAdditionalRewardReceived():
            if self._oneTimeGiftController.isPlayerNewbie():
                vm.setDefaultButtonTitle(locales.button.moreVehicles())
            else:
                vm.setDefaultButtonTitle(locales.button.moreRewards())
        else:
            vm.setDefaultButtonTitle(locales.button.affirmative())

    @classmethod
    def _sortRewards(cls, rewards):
        return sorted(rewards, key=_vehicleBonusSortKey)

    def _setRewards(self, vm, rewards):
        packBonusModelAndTooltipData(self._sortRewards(rewards), vm.vehicleRewards, self._tooltipItems, packer=getOTGVehicleRewardsBonusPacker())

    def _getEvents(self):
        events = super(BranchRewardView, self)._getEvents()
        return events + ((self._seniorityAwardsCtrl.onBalanceUpdated, self.__onWdrCurrencyChange), (self._seniorityAwardsCtrl.onUpdated, self.__onSAUpdated), (self.viewModel.onShopBtnClick, self.__onShopBtnClick))

    def __canSelectAnotherBranch(self):
        otgCtrl = self._oneTimeGiftController
        if otgCtrl.isSimplifiedOtg():
            return False
        if otgCtrl.isCollectorsCompensationReceived():
            return False
        if otgCtrl.isPlayerNewbie() and not otgCtrl.isNewbieBranchReceived() and not otgCtrl.isBranchListPurchased(BranchListType.NEWBIE):
            return True
        return True if not otgCtrl.isFullListBranchReceived() and not otgCtrl.isBranchListPurchased(BranchListType.ALL) else False

    def __update(self):
        with self.getViewModel().transaction() as vm:
            self._setResources(vm)

    def __onWdrCurrencyChange(self, *_):
        self.__update()

    def __onSAUpdated(self):
        self.__update()

    def __onShopBtnClick(self):
        if self._oneTimeGiftController.getWDRShopCoins() > 0:
            showShop(getPlayerSeniorityAwardsUrl())
