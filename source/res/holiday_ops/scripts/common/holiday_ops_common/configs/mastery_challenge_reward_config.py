# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/configs/mastery_challenge_reward_config.py
from __future__ import absolute_import
import typing
from holiday_ops_common.settings import MasteryChallengeRewardConsts
if typing.TYPE_CHECKING:
    from typing import Dict

class MasteryChallengeRewardConfig(object):
    __slots__ = ('_config',)

    def __init__(self, config):
        self._config = config

    def getPrice(self):
        return self._config.get(MasteryChallengeRewardConsts.PRICE, {})

    def isPurchasable(self):
        return self._config.get(MasteryChallengeRewardConsts.PURCHASABLE, False)
