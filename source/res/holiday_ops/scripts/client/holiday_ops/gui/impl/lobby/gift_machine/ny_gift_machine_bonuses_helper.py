# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gift_machine/ny_gift_machine_bonuses_helper.py
from __future__ import absolute_import
from future.utils import viewitems
from constants import PREMIUM_ENTITLEMENTS
from gui.Scaleform.daapi.view.lobby.missions.awards_formatters import PackRentVehiclesAwardComposer
from gui.impl.auxiliary.rewards_helper import preparationRewardsCurrency, CrewBonusTypes
from gui.server_events.awards_formatters import EPIC_AWARD_SIZE
from gui.server_events.bonuses import getNonQuestBonuses
from gui.shared.money import Currency
from holiday_ops.gui.server_events.awards_formatters import getHOGiftAwardsPacker
_BONUSES_ORDER = (Currency.CREDITS,
 Currency.GOLD,
 Currency.CRYSTAL,
 'customizations',
 'vehicles',
 'slots',
 'tankmen',
 PREMIUM_ENTITLEMENTS.PLUS,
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
 'finalBlueprints')

class GiftBonusComposer(PackRentVehiclesAwardComposer):

    def _packBonus(self, bonus, size=EPIC_AWARD_SIZE):
        packBonus = super(GiftBonusComposer, self)._packBonus(bonus, size)
        packBonus['bonusName'] = bonus.bonusName
        packBonus['userName'] = bonus.userName
        return packBonus


def getFormattedGiftBonuses(rewards, exclude=None):
    bonuses = __getGiftBonusesData(rewards, exclude)
    __preformatBonuses(bonuses)
    maxAwardCount = 9
    formatter = GiftBonusComposer(maxAwardCount, getHOGiftAwardsPacker())
    formattedBonuses = formatter.getFormattedBonuses(bonuses, size=EPIC_AWARD_SIZE)
    return formattedBonuses


def __getGiftBonusesData(rewards, exclude):
    preparationRewardsCurrency(rewards)
    bonuses = []
    exclude = exclude or []
    for rewardType, rewardValue in viewitems(rewards):
        if rewardType in exclude:
            continue
        if rewardType == 'vehicles' and isinstance(rewardValue, list):
            for vehicleData in rewardValue:
                bonuses += getNonQuestBonuses(rewardType, vehicleData)

        if rewardType == 'blueprints':
            bonuses += getNonQuestBonuses(rewardType, rewardValue, ctx={'isPacked': True})
        if rewardType == 'slots' and 'vehicles' in rewards:
            continue
        bonuses += getNonQuestBonuses(rewardType, rewardValue)

    return bonuses


def __bonusesOrderKey(bonus):
    name = bonus.getName()
    key = _BONUSES_ORDER.index(name) if name in _BONUSES_ORDER else len(_BONUSES_ORDER)
    return key


def __preformatBonuses(bonuses):
    bonuses.sort(key=__bonusesOrderKey)
