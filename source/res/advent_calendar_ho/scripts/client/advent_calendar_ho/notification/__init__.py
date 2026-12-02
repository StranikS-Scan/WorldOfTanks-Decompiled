# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/notification/__init__.py
from __future__ import absolute_import
from advent_calendar_ho.gui.feature.constants import DOORS_AVAILABLE_NOTIFICATION_NAME
from advent_calendar_ho.gui.impl.lobby.feature.notifications.available_doors_view import AvailableDoorsView
from advent_calendar.gui.shared.advent_system_factory import registerDoorsAvailableListener
from advent_calendar_ho.notification.listeners import DoorsAvailableListener
from gui.impl.gen import R
from gui.shared.system_factory import registerGamefaceNotifications

def registerAdventNotifications():
    registerDoorsAvailableListener(DoorsAvailableListener)
    registerGamefaceNotifications({DOORS_AVAILABLE_NOTIFICATION_NAME: (R.views.advent_calendar.mono.lobby.notification_view(), AvailableDoorsView)})
