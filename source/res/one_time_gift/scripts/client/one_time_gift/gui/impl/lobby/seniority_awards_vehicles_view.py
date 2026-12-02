# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: one_time_gift/scripts/client/one_time_gift/gui/impl/lobby/seniority_awards_vehicles_view.py
from __future__ import absolute_import
from gui.impl.lobby.seniority_awards.seniority_awards_vehicles_view import SeniorityRewardVehiclesView
from helpers import dependency
from one_time_gift.gui.shared.lock_overlays import NotificationsLockedView
from one_time_gift.skeletons.gui.game_control import IOneTimeGiftController

class OTGSeniorityRewardVehiclesView(NotificationsLockedView, SeniorityRewardVehiclesView):
    __otgCtrl = dependency.descriptor(IOneTimeGiftController)

    def _getIsOtgRewardsAvailable(self):
        return self.__otgCtrl.isEntryPointEnabled

    def _getEvents(self):
        return super(OTGSeniorityRewardVehiclesView, self)._getEvents() + ((self.__otgCtrl.onSettingsChanged, self._onSettingsChange), (self.__otgCtrl.onEntryPointUpdated, self._onSettingsChange), (self.__otgCtrl.onPlayerOTGStatusChanged, self._onSettingsChange))

    def _onSettingsChange(self):
        with self.viewModel.transaction() as vm:
            vm.setIsOtgRewardsAvailable(self._getIsOtgRewardsAvailable())
