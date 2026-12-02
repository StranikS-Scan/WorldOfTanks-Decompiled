# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/ho_piggy_bank.py
from __future__ import absolute_import
from gui.shared.gui_items import GUI_ITEM_TYPE
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_piggy_bank_multiple_rewards_model import HoPiggyBankMultipleRewardsModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_piggy_bank_single_reward_model import HoPiggyBankSingleRewardModel
from holiday_ops.gui.impl.lobby.gf_notifications.award_notification_base import bonusesSortOrder, splitHugeBonuses, AwardNotificationBase, fromRawBonusesToBonuses
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getPiggyBankBonusPacker
from holiday_ops.gui.impl.lobby.states import FriendsState
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator
from holiday_ops.skeletons.game_control import IFriendServiceController
from skeletons.gui.shared import IItemsCache

class HOPiggyBankSingleReward(AwardNotificationBase):
    __itemsCache = dependency.descriptor(IItemsCache)
    __friendsService = dependency.descriptor(IFriendServiceController)

    def __init__(self, resId, *args, **kwargs):
        model = kwargs.pop('model', HoPiggyBankSingleRewardModel())
        super(HOPiggyBankSingleReward, self).__init__(resId, model, *args, **kwargs)
        self._rewards = []

    @property
    def viewModel(self):
        return super(HOPiggyBankSingleReward, self).getViewModel()

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(HOPiggyBankSingleReward, self).createToolTip(event)

    def _canNavigate(self):
        bonuses = self._rewards
        return super(HOPiggyBankSingleReward, self)._canNavigate() and self._canShowStyle() if self._hasBonusStyle(bonuses) else super(HOPiggyBankSingleReward, self)._canNavigate() and self.__friendsService.isServiceEnabled and self._hoController.isEnabled()

    def _getEvents(self):
        events = super(HOPiggyBankSingleReward, self)._getEvents()
        return events + ((self.viewModel.onStylePreview, self.__onStylePreview), (self.viewModel.onGoToFriends, self.__onGoToFriends))

    def _onLoading(self, *args, **kwargs):
        rawBonuses = self._getPayload().get('bonuses', [])
        for rawBonus in rawBonuses:
            self._rewards += fromRawBonusesToBonuses(rawBonus)

        super(HOPiggyBankSingleReward, self)._onLoading(self)

    def _update(self):
        bonuses = self._rewards
        with self.getViewModel().transaction() as model:
            self._tooltips.clear()
            self._fillRewardsList(rewardsList=model.rewards.getItems(), bonuses=bonuses, sortMethod=bonusesSortOrder, packer=getPiggyBankBonusPacker())
            model.setIsPopUp(self._isPopUp)
            model.setIsButtonDisabled(not self._canNavigate())
            model.setIsStyle(self._hasBonusStyle(bonuses))

    @staticmethod
    def _hasBonusStyle(bonuses):
        for bonus in bonuses:
            if bonus.getName() != 'customizations':
                continue
            for bonusData in bonus.getList():
                if bonusData.get('itemTypeID') == GUI_ITEM_TYPE.STYLE:
                    return True

        return False

    def __onStylePreview(self, intCD):
        styleItem = self.__itemsCache.items.getItemByCD(int(intCD.get('intCD')))
        if styleItem is None:
            return
        else:
            self._showStylePreview(styleItem)
            return

    def __onGoToFriends(self):
        if self._canNavigate():
            if self.__friendsService.isInFriendHangar:
                self.__friendsService.preLeaveFriendHangar()
            FriendsState.goTo(instantly=True)


class HOPiggyBankMultipleRewards(HOPiggyBankSingleReward):

    def __init__(self, resId, *args, **kwargs):
        model = HoPiggyBankMultipleRewardsModel()
        super(HOPiggyBankMultipleRewards, self).__init__(resId, model=model, *args, **kwargs)

    @property
    def viewModel(self):
        return super(HOPiggyBankMultipleRewards, self).getViewModel()

    def _update(self):
        hugeBonuses, otherBonuses = splitHugeBonuses(self._rewards)
        with self.getViewModel().transaction() as model:
            self._tooltips.clear()
            self._fillRewardsList(rewardsList=model.rewards.getItems(), bonuses=hugeBonuses, sortMethod=bonusesSortOrder, packer=getPiggyBankBonusPacker())
            self._fillRewardsList(rewardsList=model.additionalRewards.getItems(), bonuses=otherBonuses, sortMethod=bonusesSortOrder, packer=getPiggyBankBonusPacker())
            model.setIsPopUp(self._isPopUp)
            model.setIsButtonDisabled(not self._canNavigate())
            model.setIsStyle(self._hasBonusStyle(self._rewards))
