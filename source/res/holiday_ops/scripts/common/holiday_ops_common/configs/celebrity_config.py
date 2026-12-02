# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/configs/celebrity_config.py
from __future__ import absolute_import
from typing import Dict
from holiday_ops_common.settings import CelebrityConsts

class CelebrityConfig(object):
    __slots__ = ('_config',)

    def __init__(self, config):
        self._config = config

    def getQuestCount(self):
        return self._config.get(CelebrityConsts.QUEST_COUNT, 0)
