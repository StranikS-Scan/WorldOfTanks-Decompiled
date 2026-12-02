# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/notification/listeners.py
from __future__ import absolute_import
from advent_calendar.notification import DoorsAvailableListener as BaseDoorsAvailableListener
from advent_calendar_ho.gui.feature.constants import DOORS_AVAILABLE_NOTIFICATION_NAME
from advent_calendar_ho.gui.impl.lobby.feature.helpers import isHolidayOpsActive
from gui.shared import EVENT_BUS_SCOPE
from helpers.events_handler import EventsHandler
from holiday_ops.gui.shared.events import InitialNotificationEvent

class DoorsAvailableListener(BaseDoorsAvailableListener, EventsHandler):
    _POPUP_NOTIFICATION_DELAY_WITH_HO = 90

    def _getListeners(self):
        return super(DoorsAvailableListener, self)._getListeners() + ((InitialNotificationEvent.INITIAL_NOTIFICATION_SHOWN, self.__onNotificationShown, EVENT_BUS_SCOPE.LOBBY),)

    def _getDelay(self):
        return self._POPUP_NOTIFICATION_DELAY_WITH_HO if isHolidayOpsActive() else super(DoorsAvailableListener, self)._getDelay()

    def _getNotificationName(self):
        return DOORS_AVAILABLE_NOTIFICATION_NAME if isHolidayOpsActive() else super(DoorsAvailableListener, self)._getNotificationName()

    def __onNotificationShown(self, _):
        self._tryNotify()
