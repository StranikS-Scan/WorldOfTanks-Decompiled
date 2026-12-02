# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/ho_level_helper.py
from __future__ import absolute_import
import logging
import typing
from builtins import range
from shared_utils import first
from skeletons.gui.server_events import IEventsCache
from helpers import dependency
from holiday_ops.gui.server_events.recruit_helper import getHORecruitInfo
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common import ho_constants
from holiday_ops_common.items import holiday_ops
if typing.TYPE_CHECKING:
    from gui.server_events.bonuses import SimpleBonus
    from gui.server_events.recruit_helper import _BaseRecruitInfo
_logger = logging.getLogger(__name__)

def getLevelIndexes():
    for index in range(holiday_ops.MIN_ATMOSPHERE_LVL, holiday_ops.MAX_ATMOSPHERE_LVL + 1):
        yield index


class HolidayOpsAtmospherePresenter(object):
    __hoController = dependency.descriptor(IHolidayOpsController)

    @classmethod
    def getLevelProgress(cls):
        generalConfig = getHOGeneralConfig()
        levelProgress, levelTotalPoints = generalConfig.getAtmosphereProgress(cls.getTotalAtmospherePoints())
        return (levelProgress, levelTotalPoints)

    @classmethod
    def getAtmosphereLevelLimits(cls):
        generalConfig = getHOGeneralConfig()
        return generalConfig.getAtmosphereLevelLimits()

    @classmethod
    def getAtmosphereMaxLevelLimit(cls):
        return cls.getAtmosphereLevelLimits()[-1]

    @classmethod
    def getPointsLimitByLevel(cls, level):
        limits = cls.getAtmosphereLevelLimits()
        return limits[level - 1] if level <= len(limits) else 0

    @classmethod
    def getTotalAtmospherePoints(cls):
        return cls.__hoController.requester.getAtmPoints()

    @classmethod
    def getLevel(cls):
        generalConfig = getHOGeneralConfig()
        return generalConfig.calculateLevelByPoints(cls.getTotalAtmospherePoints())

    @classmethod
    def getNextLevel(cls):
        level = cls.getLevel()
        return level + 1 if level < cls.getMaxLevel() else level

    @classmethod
    def getReachedLevel(cls):
        return cls.__hoController.requester.getMaxLevel()

    @classmethod
    def getMaxLevel(cls):
        return holiday_ops.MAX_ATMOSPHERE_LVL

    @classmethod
    def isMaxLevel(cls):
        return cls.getMaxLevel() == cls.getLevel()


class LevelInfo(object):
    __slots__ = ('__level', '__bonuses', '__questID', '__tankmanToken', '__tankmanInfo')
    __hoController = dependency.descriptor(IHolidayOpsController)
    __eventsCache = dependency.descriptor(IEventsCache)

    def __init__(self, level, quest):
        self.__level = level
        self.__tankmanToken = None
        self.__tankmanInfo = None
        self.__bonuses = []
        self.__questID = quest.getID()
        self.__bonusProcessing(quest)
        return

    def isCurrent(self):
        return self.__level == HolidayOpsAtmospherePresenter.getLevel()

    def isAchieved(self):
        return self.__level <= self.__hoController.requester.getMaxLevel()

    def isLastLevel(self):
        return self.__level == holiday_ops.MAX_ATMOSPHERE_LVL

    def isQuestCompleted(self):
        levelQuest = self.__eventsCache.getQuestByID(self.__questID)
        return False if levelQuest is None else levelQuest.isCompleted()

    def hasTankSlot(self):
        return self.__level >= ho_constants.MIN_TANK_SLOTS_LVL

    def level(self):
        return self.__level

    def hasTankman(self):
        return self.__tankmanToken is not None

    def getTankmanInfo(self):
        return getHORecruitInfo(self.__tankmanToken) if self.__tankmanToken is not None else None

    def getBonuses(self):
        return self.__bonuses

    def updateBonuses(self):
        if self.__bonuses:
            self.__bonuses[:] = []
        self.__bonusProcessing()

    def __bonusProcessing(self, quest=None):
        if quest is None:
            quest = self.__eventsCache.getQuestByID(self.__questID)
        if quest is None:
            return
        else:
            for bonus in quest.getBonuses():
                self.__bonuses.append(bonus)
                if bonus.getName() == 'tmanToken':
                    self.__tankmanToken = first(bonus.getValue())

            return
