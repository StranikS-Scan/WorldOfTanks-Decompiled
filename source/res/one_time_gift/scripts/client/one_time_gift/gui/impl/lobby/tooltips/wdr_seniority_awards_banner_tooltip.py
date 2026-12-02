# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: one_time_gift/scripts/client/one_time_gift/gui/impl/lobby/tooltips/wdr_seniority_awards_banner_tooltip.py
from __future__ import absolute_import
from gui.impl.gen import R
from gui.impl.lobby.user_missions.tooltips.seniority_awards_banner_tooltip import SeniorityAwardsBannerTooltip
from helpers import dependency, time_utils
from one_time_gift.gui.impl.gen.view_models.views.lobby.wdr_banner_tooltip_model import WdrBannerTooltipModel
from one_time_gift.skeletons.gui.game_control import IOneTimeGiftController

class WDRSeniorityAwardsBannerTooltip(SeniorityAwardsBannerTooltip):
    __oneTimeGiftController = dependency.descriptor(IOneTimeGiftController)

    def _getModel(self):
        return WdrBannerTooltipModel()

    def _getView(self):
        return R.views.one_time_gift.mono.lobby.umg_wdr_one_time_gift_tooltip()

    @property
    def viewModel(self):
        return super(WDRSeniorityAwardsBannerTooltip, self).getViewModel()

    def _getEvents(self):
        otgCtrl = self.__oneTimeGiftController
        return ((otgCtrl.onEntryPointUpdated, self._update), (otgCtrl.onPlayerOTGStatusChanged, self._update), (otgCtrl.onSettingsChanged, self._update))

    def _update(self, *_):
        with self.viewModel.transaction() as tx:
            tx.setIsActive(self.__oneTimeGiftController.isEntryPointActive)
            tx.setTimeLeft(self.__getBranchTimeLeft())
            tx.setIsBranchClaimed(not self.__oneTimeGiftController.canReceiveWDRRewards)
            tx.setIsBranchClaimEnabled(self.__oneTimeGiftController.isEnabled())

    def __getBranchTimeLeft(self):
        return max(self.__oneTimeGiftController.getEndTime() - time_utils.getServerUTCTime(), 0)
