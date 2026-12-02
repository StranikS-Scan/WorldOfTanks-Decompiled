# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/ui_logging/logging_constants.py
from __future__ import absolute_import
from enum import Enum
from holiday_ops.gui.ho_constants import EnvironmentState
FEATURE = 'holiday_ops_2027'

class HOObjects(str, Enum):
    TOWER = 'tower'


class HOLogActions(str, Enum):
    CLICK = 'click'


class HOEnvironmentStates(str, Enum):
    DAY = 'day'
    NIGHT = 'night'


class HOParentScreens(str, Enum):
    HANGAR = 'hangar'


ENVIRONMENT_STATE_MAPPING = {EnvironmentState.DAY: HOEnvironmentStates.DAY,
 EnvironmentState.NIGHT: HOEnvironmentStates.NIGHT}
