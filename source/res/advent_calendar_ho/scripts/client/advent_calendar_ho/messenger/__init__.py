# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/messenger/__init__.py
from __future__ import absolute_import
from advent_calendar.gui.shared.advent_system_factory import registerQuestRewardFormatter
from advent_calendar_ho.messenger.formatters.service_channel import AdventCalendarHOProgressionAchievesFormatter

def registerAdventCalendarHOQuestRewardFormatter():
    registerQuestRewardFormatter(AdventCalendarHOProgressionAchievesFormatter)
