# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/ho_sack_owner_reminder.py
from __future__ import absolute_import
from gui.shared import g_eventBus, events as events_constants
from helpers import dependency
from holiday_ops.gui.ho_constants import HOObjects
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_sack_owner_reminder_model import HoSackOwnerReminderModel
from holiday_ops.gui.impl.lobby.gf_notifications.ho_notification import HONotification
from holiday_ops.gui.impl.lobby.gf_notifications.notifications_utils import isAcceptableState
from holiday_ops.skeletons.game_control import IFriendServiceController

class HOSackOwnerReminder(HONotification):
    __friendController = dependency.descriptor(IFriendServiceController)

    def __init__(self, resId, *args, **kwargs):
        model = HoSackOwnerReminderModel()
        super(HOSackOwnerReminder, self).__init__(resId, model, *args, **kwargs)

    @property
    def viewModel(self):
        return super(HOSackOwnerReminder, self).getViewModel()

    def _getEvents(self):
        events = super(HOSackOwnerReminder, self)._getEvents()
        return events + ((self.viewModel.onClick, self.__onClick),)

    def _canNavigate(self):
        return super(HOSackOwnerReminder, self)._canNavigate() and self._hoController.isEnabled()

    def _update(self):
        with self.viewModel.transaction() as model:
            model.setIsPopUp(self._isPopUp)
            model.setIsButtonDisabled(not self._canNavigate() or not isAcceptableState(self.prbEntity))

    def __onClick(self):
        if self._canNavigate():
            g_eventBus.handleEvent(events_constants.HidePopoverEvent(events_constants.HidePopoverEvent.HIDE_POPOVER))
            if self.__friendController.isInFriendHangar:
                self.__friendController.leaveFriendHangar()
            self._navigateToNy(HOObjects.SACK_OWNER)
