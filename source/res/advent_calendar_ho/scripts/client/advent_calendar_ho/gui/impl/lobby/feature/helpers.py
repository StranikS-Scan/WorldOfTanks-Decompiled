# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/helpers.py
from __future__ import absolute_import
from helpers import dependency
from holiday_ops.skeletons.game_control import IHolidayOpsController

@dependency.replace_none_kwargs(hoCtrl=IHolidayOpsController)
def isHolidayOpsActive(hoCtrl=None):
    return hoCtrl.isEnabled() or hoCtrl.isSuspended()
