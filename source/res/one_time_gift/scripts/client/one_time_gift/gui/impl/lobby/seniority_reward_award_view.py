# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: one_time_gift/scripts/client/one_time_gift/gui/impl/lobby/seniority_reward_award_view.py
from __future__ import absolute_import
from helpers import dependency
from gui.impl.lobby.seniority_awards.seniority_reward_award_view import SeniorityRewardAwardView
from one_time_gift.gui.impl.lobby.awards.packers import packFreeBranchBonus
from one_time_gift.gui.shared.lock_overlays import NotificationsLockedView
from one_time_gift.skeletons.gui.game_control import IOneTimeGiftController

class OTGSeniorityRewardAwardView(NotificationsLockedView, SeniorityRewardAwardView):
    __otgCtrl = dependency.descriptor(IOneTimeGiftController)

    def _onLoading(self, data, *args, **kwargs):
        super(OTGSeniorityRewardAwardView, self)._onLoading(data, *args, **kwargs)
        self.viewModel.setIsOtgRewardsAvailable(self._getIsOtgRewardsAvailable())

    @property
    def _needBlockShopTransition(self):
        return super(OTGSeniorityRewardAwardView, self)._needBlockShopTransition or self._getIsOtgRewardsAvailable()

    def _getIsOtgRewardsAvailable(self):
        return self.__otgCtrl.isEntryPointEnabled

    def _getExtraBonuses(self):
        return [] if not self._getIsOtgRewardsAvailable() else [packFreeBranchBonus()]

    def _onSettingsChange(self):
        with self.viewModel.transaction() as vm:
            vm.setShopOnOpenState(self._getShopOnOpenState())
            vm.setIsOtgRewardsAvailable(self._getIsOtgRewardsAvailable())

    def _getEvents(self):
        return super(OTGSeniorityRewardAwardView, self)._getEvents() + ((self.__otgCtrl.onSettingsChanged, self._onSettingsChange), (self.__otgCtrl.onEntryPointUpdated, self._onSettingsChange), (self.__otgCtrl.onPlayerOTGStatusChanged, self._onSettingsChange))
