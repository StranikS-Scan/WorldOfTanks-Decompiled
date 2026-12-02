# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/bonus_grouper.py
from __future__ import absolute_import
from enum import Enum
from skeletons.gui.shared import IItemsCache
from advent_calendar.gui.impl.lobby.feature.bonus_grouper import RewardBonusGrouper as BaseRewardBonusGrouper
from helpers import dependency
from holiday_ops_common.ho_constants import CurrentHOConstants, HOCurrency

class RewardsBonusGroups(Enum):
    HO_COIN = 'hoCoin'
    NY_CURRENCY = 'ny_currency'
    NY_TOY = 'ny_toy'
    NY_GP_TOKEN = 'ny_gp'
    CREW_MEMBER = 'crewMember'
    LOOTBOX = 'lootbox'
    PREMIUM = 'premium_plus'
    STYLE_2D = 'style'
    DECAL = 'projection_decal'
    RESERVE_CREDITS = 'booster_credits'
    RESERVE_EXP = 'booster_xp'
    RESERVE_COMBINED_EXP = 'booster_free_xp_and_crew_xp'
    CREW_BONUSES = 'booklet'
    RECERTIFICATION_FORM = 'recertificationForm'
    MENTORING_LICENSE = 'mentoringLicense'
    BATTLE_BONUS_5X = 'battleBonus5X'
    EXPERIMENTAL_EQUIPMENT = 'experimental_equipment'
    CREDITS = 'credits'
    COMPONENTS = 'equipCoin'
    FREEXP = 'freeXP'
    NONE = 'none'


class RewardBonusGrouper(BaseRewardBonusGrouper):
    _itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, rewardsBonusGroup, groupAndValueExtractorMapping=None):
        super(RewardBonusGrouper, self).__init__(rewardsBonusGroup, groupAndValueExtractorMapping)
        self._groupAndValueExtractors.update({'battleToken': self._extractBattleTokens,
         CurrentHOConstants.TOYS: self._extractToy})

    def _extractToy(self, _):
        return self._rewardsBonuses.NY_TOY

    def _extractBattleTokens(self, bonus):
        if self._rewardsBonuses.NY_GP_TOKEN.value in bonus.getValue():
            return self._rewardsBonuses.NY_GP_TOKEN
        else:
            lootBox = self._itemsCache.items.tokens.getLootBoxByTokenID(bonus.getTokens().keys()[0])
            return self._rewardsBonuses.HO_COIN if lootBox and self._rewardsBonuses.HO_COIN.value in lootBox.getType() else None

    def _extractCurrencies(self, bonus):
        return RewardsBonusGroups.NY_CURRENCY if bonus.getCode() in HOCurrency.ALL else super(RewardBonusGrouper, self)._extractCurrencies(bonus)
