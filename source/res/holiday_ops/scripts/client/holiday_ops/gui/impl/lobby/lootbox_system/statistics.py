# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/lootbox_system/statistics.py
from __future__ import absolute_import
import logging
from enum import Enum
from typing import TYPE_CHECKING
from future.utils import viewvalues
from gui.impl.gen.view_models.views.lobby.lootbox_system.submodels.rewards_categories_model import RewardsCategoriesModel, Type
from gui.impl.gen.view_models.views.lobby.lootbox_system.submodels.statistics_model import StatisticsModel
from gui.impl.lobby.lootbox_system.base.submodels.statistics import Statistics as BaseStatistics
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import LootboxSystemReward, Resource, PluginPath
if TYPE_CHECKING:
    from typing import Dict, Callable
_logger = logging.getLogger(__name__)
_REWARD_ORDER = (Type.VEHICLES,
 Type.STYLE3D,
 Type.ATTACHMENT,
 Type.STYLE,
 Type.CREWMEMBER,
 Type.PREMIUMPLUS,
 Type.GOLD,
 Type.CRYSTAL,
 Type.CREDITS,
 LootboxSystemReward.HOTOYS,
 Type.FREEXP,
 Type.CUSTOMIZATIONS,
 Type.EXPERIMENTALEQUIPMENT,
 Type.COMPONENTS,
 Type.IMPROVEDEQUIPMENT,
 Type.BOUNTYEQUIPMENT,
 Type.STANDARDEQUIPMENT,
 Type.DIRECTIVES,
 Type.CREWBOOK,
 Type.GUIDE,
 Type.BROCHURE,
 Type.MENTORINGLICENSE,
 Type.RECERTIFICATIONFORM,
 Type.BLUEPRINTS,
 Type.BATTLEBONUSX5,
 Type.CREWBONUSX3,
 Type.PERSONALRESERVES,
 Type.CONSUMABLES,
 Type.RATIONS,
 Resource.CRYSTAL,
 Resource.EMERALD,
 Resource.AMBER,
 Resource.IRON)
_HO_RESOURCES = (Resource.CRYSTAL,
 Resource.EMERALD,
 Resource.AMBER,
 Resource.IRON)
_UNCOUNTABLE = _HO_RESOURCES

class Statistics(BaseStatistics):
    REWARD_ORDER = _REWARD_ORDER

    def update(self, model, lootBoxID, isResetCompleted, eventName):
        model.setPluginPath(PluginPath.LOOTBOXSYSTEM.value)
        super(Statistics, self).update(model, lootBoxID, isResetCompleted, eventName)

    @classmethod
    def _prepareRewardModel(cls, rewardType, rewardsData):
        if rewardType in _HO_RESOURCES:
            rewardData = rewardsData.get('currencies', {}).get(rewardType.value, {}).get('count', 0)
            return cls._getRewardModel(rewardType, rewardData)
        return super(Statistics, Statistics)._prepareRewardModel(rewardType, rewardsData)

    @classmethod
    def _getRewardModel(cls, rewardType, rewardData):
        if not rewardData:
            return
        else:
            extractor = _COUNT_REWARDS.get(rewardType)
            if extractor is not None:
                count = extractor(rewardData)
                return _makeRewardModel(rewardType.value, count)
            return super(Statistics, Statistics)._getRewardModel(rewardType, rewardData)


def _countToys(rewardData):
    return sum((sum(viewvalues(toys)) for toys in viewvalues(rewardData)))


def _makeRewardModel(rewardType, rewardsCount):
    model = RewardsCategoriesModel()
    model.setType(rewardType)
    model.setCount(rewardsCount)
    return model


_COUNT_REWARDS = {LootboxSystemReward.HOTOYS: _countToys}
_COUNT_REWARDS.update({rewardType:(lambda rewardData: rewardData) for rewardType in _UNCOUNTABLE})
