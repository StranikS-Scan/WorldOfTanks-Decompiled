# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/ho_time_utils.py
from __future__ import absolute_import
import BigWorld
from helpers.time_utils import getServerUTCTime, ONE_DAY

def getServerGameDay():
    return int(getServerUTCTime() - getStartOfNewGameDayOffset()) // ONE_DAY


def getStartOfNewGameDayOffset():
    regionalSettings = BigWorld.player().serverSettings['regional_settings']
    dayStartOffset = 0
    if 'starting_time_of_a_new_game_day' in regionalSettings:
        dayStartOffset = regionalSettings['starting_time_of_a_new_game_day']
    return dayStartOffset
