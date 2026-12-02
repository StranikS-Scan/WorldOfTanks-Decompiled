# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/AdventCalendarHOPersonality.py
from __future__ import absolute_import
from advent_calendar.gui.shared.advent_system_factory import registerCalendarWindow, registerPurchaseDialogView, registerRewardWindow
from advent_calendar_ho.gui.impl.lobby.feature.calendar_view import CalendarWindow
from advent_calendar_ho.gui.impl.lobby.feature.helpers import isHolidayOpsActive
from advent_calendar_ho.gui.impl.lobby.feature.purchase_dialog_view import PurchaseDialogView
from advent_calendar_ho.gui.impl.lobby.feature.reward_view import RewardWindow
from advent_calendar_ho.messenger import registerAdventCalendarHOQuestRewardFormatter
from advent_calendar_ho.notification import registerAdventNotifications

def preInit():
    registerAdventNotifications()
    registerRewardWindow(isHolidayOpsActive, RewardWindow)
    registerCalendarWindow(isHolidayOpsActive, CalendarWindow)
    registerPurchaseDialogView(isHolidayOpsActive, PurchaseDialogView)
    registerAdventCalendarHOQuestRewardFormatter()


def init():
    pass


def start():
    pass


def fini():
    pass
