# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: one_time_gift/scripts/client/one_time_gift/gui/impl/lobby/reward_available_notification_view.py
from __future__ import absolute_import
from helpers import dependency, time_utils
from gui.impl.lobby.gf_notifications import NotificationBase
from one_time_gift.gui.impl.gen.view_models.views.lobby.reward_available_notification_view_model import RewardAvailableNotificationViewModel
from one_time_gift.skeletons.gui.game_control import IOneTimeGiftController

class RewardAvailableNotificationView(NotificationBase):
    __oneTimeGiftController = dependency.descriptor(IOneTimeGiftController)

    def __init__(self, resId, *args, **kwargs):
        model = RewardAvailableNotificationViewModel()
        super(RewardAvailableNotificationView, self).__init__(resId, model, *args, **kwargs)

    @property
    def viewModel(self):
        return super(RewardAvailableNotificationView, self).getViewModel()

    def _getEvents(self):
        return super(RewardAvailableNotificationView, self)._getEvents() + ((self.viewModel.onClose, self.__onClose),
         (self.viewModel.onClaimReward, self.__onClaimReward),
         (self.__oneTimeGiftController.onSettingsChanged, self._update),
         (self.__oneTimeGiftController.onEntryPointUpdated, self._update))

    def _update(self):
        model = self.getViewModel()
        if model is None:
            return
        else:
            with model.transaction() as vm:
                vm.setIsPopUp(self._isPopUp)
                currentTime = time_utils.getServerUTCTime()
                if currentTime >= self.__oneTimeGiftController.getNotificationReminderTimerStart():
                    vm.setTimeLeft(self.__oneTimeGiftController.getEndTime() - currentTime)
                self.viewModel.setIsDisabled(not self.__oneTimeGiftController.isEntryPointActive)
            return

    def __onClose(self):
        self.destroyWindow()

    def __onClaimReward(self):
        if not self.__oneTimeGiftController.isEntryPointActive:
            return
        self.__oneTimeGiftController.onEntryPointClicked()
