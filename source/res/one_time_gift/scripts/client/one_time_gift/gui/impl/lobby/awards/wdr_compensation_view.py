# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: one_time_gift/scripts/client/one_time_gift/gui/impl/lobby/awards/wdr_compensation_view.py
from __future__ import absolute_import
import SoundGroups
from gui.impl.lobby.common.view_helpers import packBonusModelAndTooltipData
from gui.Scaleform.daapi.view.lobby.store.browser.shop_helpers import getPlayerSeniorityAwardsUrl
from gui.shared.event_dispatcher import showShop
from helpers import dependency
from skeletons.gui.game_control import ISeniorityAwardsController
from one_time_gift.gui.impl.gen.view_models.views.lobby.one_time_gift_reward_view_model import RewardType
from one_time_gift.gui.impl.gen.view_models.views.lobby.one_time_gift_view_model import MainViews
from one_time_gift.gui.impl.lobby.awards.base_reward_view import BaseRewardView
from one_time_gift.gui.impl.lobby.awards.packers import composeBonuses, getOTGMixedRewardsBonusPacker
from one_time_gift.skeletons.gui.game_control import IOneTimeGiftController
_START_SOUND_EVENT = 'gui_reward_screen_compensation'
_AMBIENCE_START_EVENT = 'wdr_award_amb'
_AMBIENCE_STOP_EVENT = 'wdr_award_amb_stop'

class WDRCompensationView(BaseRewardView):
    _oneTimeGiftController = dependency.descriptor(IOneTimeGiftController)
    _seniorityAwardsCtrl = dependency.descriptor(ISeniorityAwardsController)
    _REWARD_TYPE = RewardType.WDR_COMPENSATION

    @property
    def viewId(self):
        return MainViews.WDR_REWARD_COMPENSATION

    def initialize(self, bonuses=None, onConfirmCallback=None, onCloseCallback=None):
        super(WDRCompensationView, self).initialize(bonuses or (), onConfirmCallback, onCloseCallback)
        SoundGroups.g_instance.playSound2D(_START_SOUND_EVENT)
        SoundGroups.g_instance.playSound2D(_AMBIENCE_START_EVENT)

    def finalize(self):
        SoundGroups.g_instance.playSound2D(_AMBIENCE_STOP_EVENT)
        super(WDRCompensationView, self).finalize()

    def _composeRewards(self, bonuses):
        return composeBonuses(bonuses)

    def _setResources(self, vm):
        vm.setWdrCoinCount(self._oneTimeGiftController.getWDRShopCoins())

    def _setRewards(self, vm, rewards):
        packBonusModelAndTooltipData(rewards, vm.mainRewards, self._tooltipItems, packer=getOTGMixedRewardsBonusPacker())

    def _getEvents(self):
        return super(WDRCompensationView, self)._getEvents() + ((self.viewModel.onShopBtnClick, self.__onShopBtnClick), (self._seniorityAwardsCtrl.onBalanceUpdated, self.__onSAUpdated), (self._seniorityAwardsCtrl.onUpdated, self.__onSAUpdated))

    def __onSAUpdated(self, *_):
        with self.getViewModel().transaction() as vm:
            self._setResources(vm)

    def __onShopBtnClick(self):
        if self._oneTimeGiftController.getWDRShopCoins() > 0:
            showShop(getPlayerSeniorityAwardsUrl())
