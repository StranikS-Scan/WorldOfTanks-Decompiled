# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/lobby/currency_reserves/notifications/free_xp_vehicle_obtained_notification.py
from __future__ import absolute_import
from gui.impl.gen.view_models.views.lobby.currency_reserves.notifications.free_xp_vehicle_obtained_model import FreeXpVehicleObtainedModel
from gui.impl.lobby.gf_notifications import NotificationBase

class FreeXPVehicleObtainedNotification(NotificationBase):

    def __init__(self, resId, *args, **kwargs):
        super(FreeXPVehicleObtainedNotification, self).__init__(resId, FreeXpVehicleObtainedModel(), *args, **kwargs)

    @property
    def viewModel(self):
        return self.getViewModel()

    def _getEvents(self):
        events = super(FreeXPVehicleObtainedNotification, self)._getEvents()
        return events + ((self.viewModel.onClick, self.__onClick),)

    def _update(self):
        with self.viewModel as tx:
            tx.setIsPopUp(self._isPopUp)

    def __onClick(self):
        from gui.shared.event_dispatcher import showPiggyBankView
        showPiggyBankView()
        self._closeNotificationCenter()
