# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/configs/sack_owner_config.py
from __future__ import absolute_import
from typing import Optional, List, Dict, Tuple
from holiday_ops_common.settings import SackOwnerConsts

class SackOwnerConfig(object):
    __slots__ = ('_config',)

    def __init__(self, config):
        self._config = config

    def getTokenName(self):
        return self._config.get(SackOwnerConsts.TOKEN_NAME)

    def getLevels(self):
        return self._config.get(SackOwnerConsts.LEVELS, [])

    def _getLevelOrNone(self, level):
        levels = self.getLevels()
        return None if level < 0 or level >= len(levels) else levels[level]

    def getLevelLootboxCategory(self, level):
        levelConfig = self._getLevelOrNone(level)
        return levelConfig.get(SackOwnerConsts.LEVEL_LOOTBOX) if levelConfig else None

    def getLevelPrice(self, level):
        levelConfig = self._getLevelOrNone(level)
        return levelConfig.get(SackOwnerConsts.LEVEL_PRICE) if levelConfig else None

    def getLevelToys(self, level):
        levelConfig = self._getLevelOrNone(level)
        return levelConfig.get(SackOwnerConsts.LEVEL_TOYS) if levelConfig else None

    def getLevelBonuses(self, level):
        levelConfig = self._getLevelOrNone(level)
        return levelConfig.get(SackOwnerConsts.LEVEL_BONUSES) if levelConfig else None
