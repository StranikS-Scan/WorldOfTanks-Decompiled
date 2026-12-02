# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/ui_logging/loggers.py
from __future__ import absolute_import
from uilogging.base.logger import MetricsLogger
from holiday_ops.ui_logging.logging_constants import FEATURE, HOLogActions, HOObjects, HOParentScreens, ENVIRONMENT_STATE_MAPPING
from wotdecorators import noexcept

class HOLogger(MetricsLogger):
    __slots__ = ()

    def __init__(self):
        super(HOLogger, self).__init__(FEATURE)


class HOTowerLogger(HOLogger):
    __slots__ = ()

    @noexcept
    def logClick(self, state):
        self.log(action=HOLogActions.CLICK, item=HOObjects.TOWER, itemState=ENVIRONMENT_STATE_MAPPING[state], parentScreen=HOParentScreens.HANGAR)
