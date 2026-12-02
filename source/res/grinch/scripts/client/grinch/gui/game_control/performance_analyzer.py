# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/gui/game_control/performance_analyzer.py
from __future__ import absolute_import
import logging
import typing
import BigWorld
from account_helpers.settings_core.settings_constants import GRAPHICS
from grinch.skeletons.performance_analyzer import IPerformanceAnalyzer, PerformanceGroup, LimitType, DEFAULT_PERFORMANCE_GROUP_LIMITS
from helpers import dependency
from skeletons.account_helpers.settings_core import ISettingsCore
if typing.TYPE_CHECKING:
    from typing import Optional, Dict
_logger = logging.getLogger(__name__)

class PerformanceAnalyzer(IPerformanceAnalyzer):
    __settingsCore = dependency.descriptor(ISettingsCore)

    def __init__(self, *args, **kwargs):
        super(PerformanceAnalyzer, self).__init__(*args, **kwargs)
        self.__performanceGroup = PerformanceGroup.LOW_RISK
        self.__lastLimitMap = None
        return

    def __analyzeClientSystem(self, groupLimitMap, defaultGroup):
        stats = BigWorld.wg_getClientStatistics()
        stats['graphicsEngine'] = self.__settingsCore.getSetting(GRAPHICS.RENDER_PIPELINE)
        self.__performanceGroup = defaultGroup
        for groupName, conditions in groupLimitMap.items():
            for currentLimit in conditions:
                condValid = True
                systemStats = currentLimit.get(LimitType.SYSTEM_DATA, {})
                for key, limit in systemStats.items():
                    currValue = stats.get(key, None)
                    if currValue is None or currValue != limit:
                        condValid = False

                hardwareParams = currentLimit.get(LimitType.HARDWARE_PARAMS, {})
                for key, limit in hardwareParams.items():
                    currValue = BigWorld.getAutoDetectGraphicsSettingsScore(key)
                    if currValue >= limit:
                        condValid = False

                if condValid:
                    self.__performanceGroup = groupName

        return

    def getPerformanceGroup(self, groupLimitMap=None, defaultGroup=PerformanceGroup.LOW_RISK):
        limitMap = groupLimitMap or DEFAULT_PERFORMANCE_GROUP_LIMITS
        if limitMap != self.__lastLimitMap:
            self.__lastLimitMap = limitMap
            self.__performanceGroup = PerformanceGroup.LOW_RISK
        if not self.__performanceGroup:
            self.__analyzeClientSystem(limitMap, defaultGroup)
            _logger.debug('Current performance group %s, self=%s', self.__performanceGroup, self)
        return self.__performanceGroup
