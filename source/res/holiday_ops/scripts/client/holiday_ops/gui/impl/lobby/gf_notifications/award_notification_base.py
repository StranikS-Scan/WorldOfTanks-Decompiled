# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/award_notification_base.py
from __future__ import absolute_import
import typing
from gui.server_events.bonuses import getSplitBonusFunction, VehiclesBonus, getNonQuestBonuses
from holiday_ops.gui.impl.lobby.gf_notifications.ho_notification import HONotification
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import packBonusModelAndTooltipData
from holiday_ops.helpers.holiday_ops_helper import BLUEPRINT_NATION_ORDER, CREEBOOK_NATION_ORDER, CREW_BOOK_TYPES, getAdvancedBonusName
from holiday_ops_common.ho_constants import HOATMReward
from items.components.crew_books_constants import CREW_BOOK_RARITY
if typing.TYPE_CHECKING:
    from frameworks.wulf import Array
    from gui.shared.missions.packers.bonus import BonusUIPacker
    from gui.server_events.bonuses import SimpleBonus
MAX_HUGE_REWARDS = 1
MAX_ADD_REWARDS = 3
HUGE_BONUSES = ('customizations_style_3d',
 'customizations_style',
 HOATMReward.SACK_OWNER,
 'tmanToken',
 'vehicles',
 'attachment',
 'hoCoin',
 CREW_BOOK_RARITY.PERSONAL,
 CREW_BOOK_RARITY.UNIVERSAL)
BONUSES_ORDER = ('vehicles',
 HOATMReward.SACK_OWNER,
 HOATMReward.MARKETPLACE,
 'tmanToken',
 'customizations_style_3d',
 'customizations_style',
 'attachment',
 'playerBadges',
 'singleAchievements',
 'hoCoin') + CREW_BOOK_TYPES + CREEBOOK_NATION_ORDER + ('booster_credits', 'booster_xp') + BLUEPRINT_NATION_ORDER + ('BlueprintNationFragmentCongrats', 'booster_crew_xp', 'BlueprintUniversalFragmentCongrats', 'slots')

def bonusesSortOrder(bonus):
    bonusName = getAdvancedBonusName(bonus)
    return BONUSES_ORDER.index(bonusName) if bonusName in BONUSES_ORDER else len(BONUSES_ORDER)


def splitHugeBonuses(bonuses):
    hugeBonuses = []
    otherBonuses = []
    for bonus in bonuses:
        bonusName = getAdvancedBonusName(bonus)
        if bonusName in HUGE_BONUSES:
            hugeBonuses.append(bonus)
        otherBonuses.append(bonus)

    if hugeBonuses:
        hugeBonuses.sort(key=bonusesSortOrder)
        if len(hugeBonuses) > MAX_HUGE_REWARDS:
            otherBonuses.extend(hugeBonuses[MAX_HUGE_REWARDS:])
            hugeBonuses = hugeBonuses[:MAX_HUGE_REWARDS]
    else:
        otherBonuses.sort(key=bonusesSortOrder)
        delimiter = MAX_HUGE_REWARDS if len(otherBonuses) >= MAX_HUGE_REWARDS else len(otherBonuses)
        hugeBonuses.extend(otherBonuses[:delimiter])
        otherBonuses = otherBonuses[delimiter:]
    return (hugeBonuses, otherBonuses)


def customSplitBonuses(bonuses):
    split = []
    for bonus in bonuses:
        splitFunc = getSplitBonusFunction(bonus)
        if bonus.getName() == VehiclesBonus.VEHICLES_BONUS:
            split.extend(bonus.getVehiclesCrewBonuses())
            split.append(bonus)
        if splitFunc:
            split.extend(splitFunc(bonus))
        split.append(bonus)

    return split


def fromRawBonusesToBonuses(rawBonuses):
    bonuses = []
    for bonusType, bonusData in rawBonuses.items():
        if bonusType in (VehiclesBonus.VEHICLES_BONUS, 'items', 'blueprints'):
            tempBonusData = {}
            if isinstance(bonusData, list):
                tempBonusDict = {}
                for item in bonusData:
                    tempBonusDict.update(item)

                bonusData = tempBonusDict
            for idx, data in bonusData.items():
                tempBonusData[int(idx)] = data

            bonuses += getNonQuestBonuses(bonusType, tempBonusData)
        if bonusType == 'dossier':
            tempBonusData = {}
            for idx, data in bonusData.items():
                tempDosierBonusData = {}
                for key, item in data.items():
                    tempDosierBonusData[key] = item

                tempBonusData[int(idx)] = tempDosierBonusData

            bonuses += getNonQuestBonuses(bonusType, tempBonusData)
        bonuses += getNonQuestBonuses(bonusType, bonusData)

    return bonuses


class AwardNotificationBase(HONotification):

    def __init__(self, resId, *args, **kwargs):
        super(AwardNotificationBase, self).__init__(resId, *args, **kwargs)
        self._tooltips = {}

    def _fillRewardsList(self, rewardsList, bonuses, sortMethod, packer):
        rewardsList.clear()
        bonuses.sort(key=sortMethod)
        packBonusModelAndTooltipData(bonuses, rewardsList, packer, self._tooltips)

    def _onClick(self):
        pass
