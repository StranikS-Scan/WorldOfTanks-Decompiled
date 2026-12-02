# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/ho_piggy_bank_helper.py
from __future__ import absolute_import
import typing
from typing import List, Set
from future.utils import listvalues, viewkeys
from helpers import dependency
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common.settings import GuestsQuestsConsts
from skeletons.gui.server_events import IEventsCache
from skeletons.gui.shared import IItemsCache
from shared_utils import first
if typing.TYPE_CHECKING:
    from holiday_ops_common.configs.piggy_bank_config import PiggyBankConfig, PiggyBankItem
_COLLECTION_TOKEN = 'ho_piggy_bank_resource_collecting'

@dependency.replace_none_kwargs(hoCtrl=IHolidayOpsController, itemsCache=IItemsCache, eventsCache=IEventsCache)
def getPiggyBankStatus(hoCtrl=None, itemsCache=None, eventsCache=None):
    config = hoCtrl.serverSettings.getPiggyBank()
    configItem = config.getItemByIndex(0)
    piggyBankProgressToken = first(configItem.getDependencies().get('token', {}))
    if not piggyBankProgressToken:
        return (None, None, None, None)
    else:
        hiddenQuests = eventsCache.getHiddenQuests()
        completedQuestsCount = 0
        maxProgressValue = 0
        receivedRewardsCount = 0
        tokenCount = itemsCache.items.tokens.getTokenCount(piggyBankProgressToken)
        for configItem in config.getItems():
            conditions = listvalues(configItem.getDependencies().get('token', {}))
            rewardsTokenQuest = None
            if conditions:
                maxProgressValue = max(maxProgressValue, first(conditions))
                rewardTokens = configItem.getRewards().get('tokens', {})
                if rewardTokens:
                    rewardsTokenQuest = hiddenQuests.get(first(rewardTokens))
            if rewardsTokenQuest and rewardsTokenQuest.isCompleted():
                receivedRewardsCount += 1
            if tokenCount >= conditions[0]:
                completedQuestsCount += 1

        return (tokenCount,
         completedQuestsCount,
         receivedRewardsCount,
         maxProgressValue)


class PiggyBankConfigHelper(object):
    __slots__ = ()

    @staticmethod
    @dependency.replace_none_kwargs(hoCtrl=IHolidayOpsController)
    def getHOGuestsQuestsConfig(hoCtrl=None):
        return hoCtrl.serverSettings.getPiggyBank()

    @classmethod
    def getTokensRewardsIDs(cls):
        tokens = []
        config = cls.getHOGuestsQuestsConfig()
        for item in config.getItems():
            rewards = item.getRewards() or {}
            tokens.extend(rewards.get(GuestsQuestsConsts.TOKENS, {}))

        return tokens

    @classmethod
    def questsFilter(cls, quests):
        return quests & set(cls.getTokensRewardsIDs())

    @classmethod
    def getMaxCollectingResources(cls, questsTokens):
        collectings = []
        config = cls.getHOGuestsQuestsConfig()
        for item in config.getItems():
            rewards = item.getRewards() or {}
            tokens = viewkeys(rewards.get(GuestsQuestsConsts.TOKENS, {})) & questsTokens
            if not tokens:
                continue
            dependencies = item.getDependencies() or {}
            dependenciesTokens = dependencies.get(GuestsQuestsConsts.TOKEN, {})
            collectings.append(dependenciesTokens.get(_COLLECTION_TOKEN, 0))

        return max(collectings)
