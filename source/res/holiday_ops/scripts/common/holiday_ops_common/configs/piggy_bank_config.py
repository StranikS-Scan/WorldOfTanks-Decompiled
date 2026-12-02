# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/configs/piggy_bank_config.py
from __future__ import absolute_import
from future.utils import lmap
from typing import Dict, List, Optional, Callable
from holiday_ops_common.settings import PiggyBankConsts

class PiggyBankConfig(object):
    __slots__ = ('_config',)

    def __init__(self, config):
        self._config = config

    def getItems(self):
        return lmap(PiggyBankItem, self._config)

    def getItemByIndex(self, idx):
        return PiggyBankItem(self._config[idx]) if 0 <= idx < len(self._config) else None


class PiggyBankItem(object):
    __slots__ = ('_config',)

    def __init__(self, config):
        self._config = config

    def getID(self):
        return self._config.get(PiggyBankConsts.ID, None)

    def getDependencies(self):
        return self._config.get(PiggyBankConsts.DEPENDENCIES, None)

    def getRewards(self):
        return self._config.get(PiggyBankConsts.REWARDS, None)

    def isActiveItem(self, dependenciesChecker=None):
        dependencies = self.getDependencies()
        return True if dependenciesChecker is None or dependencies is None else dependenciesChecker(dependencies)
