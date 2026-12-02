# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/challenge/ho_challenge_bonuses_helpers.py
from __future__ import absolute_import
from future.utils import viewitems
from constants import PREMIUM_ENTITLEMENTS
from gui.impl.auxiliary.rewards_helper import CrewBonusTypes, preparationRewardsCurrency, checkAndFillItems
from gui.server_events.bonuses import getNonQuestBonuses, SimpleBonus, splitBonuses
from gui.shared.money import Currency
from holiday_ops_common.ho_constants import CurrentHOConstants
_BONUSES_ORDER = (Currency.GOLD,
 Currency.CREDITS,
 Currency.CRYSTAL,
 'tankmen',
 PREMIUM_ENTITLEMENTS.PLUS,
 PREMIUM_ENTITLEMENTS.BASIC,
 'freeXP',
 'freeXPFactor',
 'creditsFactor',
 'items',
 'berths',
 'dossier',
 'goodies',
 'tokens',
 'blueprints',
 'crewSkins',
 CrewBonusTypes.CREW_BOOK_BONUSES,
 CrewBonusTypes.CREW_SKIN_BONUSES,
 'finalBlueprints',
 'attachment',
 'vehicle',
 'attachmentWithEffect',
 'customizations',
 'vehicleWithVideo',
 'vehicles',
 'slots',
 'modernizedEquipment',
 CurrentHOConstants.TOYS)

def getLootboxBonuses(rewards, maxAwardCount=None, sortKey=None):
    bonuses, alwaysVisibleBonuses = __getLootboxBonusesData(rewards)
    if maxAwardCount is not None:
        bonuses = __composeBonuses(bonuses, alwaysVisibleBonuses, maxAwardCount)
    else:
        bonuses += alwaysVisibleBonuses
    __preformatBonuses(bonuses, sortKey=sortKey)
    return bonuses


def __getLootboxBonusesData(rewards):
    preparationRewardsCurrency(rewards)
    bonuses = []
    alwaysVisibleBonuses = []
    for rewardType, rewardValue in viewitems(rewards):
        if rewardType == 'blueprints':
            bonuses += getNonQuestBonuses(rewardType, rewardValue, ctx={'isPacked': True})
        if rewardType == 'slots' and 'vehicles' in rewards:
            alwaysVisibleBonuses += getNonQuestBonuses(rewardType, rewardValue)
        if rewardType == 'items':
            bonus = getNonQuestBonuses(rewardType, rewardValue)
            checkAndFillItems(bonus, alwaysVisibleBonuses, bonuses)
        bonuses += getNonQuestBonuses(rewardType, rewardValue)

    return (bonuses, alwaysVisibleBonuses)


def __bonusesOrderKey(bonus):
    name = bonus.getName()
    key = _BONUSES_ORDER.index(name) if name in _BONUSES_ORDER else len(_BONUSES_ORDER)
    return key


def __composeBonuses(bonuses, alwaysVisibleBonuses, maxAwardCount):
    bonuses = splitBonuses(bonuses)
    alwaysVisibleBonuses = splitBonuses(alwaysVisibleBonuses)
    if len(bonuses) + len(alwaysVisibleBonuses) > maxAwardCount:
        bonusesLimit = max(0, maxAwardCount - len(alwaysVisibleBonuses) - 1)
        mergedBonus = SimpleBonus('mergedBonus', bonuses[bonusesLimit:])
        return bonuses[:bonusesLimit] + alwaysVisibleBonuses + [mergedBonus]
    return bonuses + alwaysVisibleBonuses


def __preformatBonuses(bonuses, sortKey=None):
    sortKey = sortKey or __bonusesOrderKey
    bonuses.sort(key=sortKey)
