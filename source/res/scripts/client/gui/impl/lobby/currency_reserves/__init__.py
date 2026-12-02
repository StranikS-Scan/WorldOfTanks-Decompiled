# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/lobby/currency_reserves/__init__.py
from __future__ import absolute_import
from gui.impl.gen import R
from gui.impl.lobby.currency_reserves.notifications.free_xp_vehicle_obtained_notification import FreeXPVehicleObtainedNotification
from gui.impl.lobby.gf_notifications import GFNotificationTemplates
from gui.shared.system_factory import registerGamefaceNotifications

def getStateMachineRegistrators():
    from gui.impl.lobby.currency_reserves.states import registerStates, registerTransitions
    return (registerStates, registerTransitions)


def getViewSettings():
    pass


def getBusinessHandlers():
    pass


def getContextMenuHandlers():
    pass


registerGamefaceNotifications({GFNotificationTemplates.FREE_XP_VEHICLE_OBTAINED_NOTIFICATION: (R.views.mono.reserves.notifications.freexp_reserve(), FreeXPVehicleObtainedNotification)})
