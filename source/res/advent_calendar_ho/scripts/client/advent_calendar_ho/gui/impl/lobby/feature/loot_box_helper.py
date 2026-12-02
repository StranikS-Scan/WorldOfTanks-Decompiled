# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/loot_box_helper.py
from __future__ import absolute_import
import logging
import typing
from collections import namedtuple
from advent_calendar.gui.feature.constants import GUARANTEED_REWARD_GROUP_NAME
from advent_calendar.skeletons import IAdventCalendarController
from helpers import dependency, int2roman
from holiday_ops.helpers.loot_box_helper import LootBoxHelper, parseHORewards
from holiday_ops.toy_info import CurrentToyInfo
from holiday_ops_common.ho_constants import ToyTypes
if typing.TYPE_CHECKING:
    from typing import Dict, List, Optional
    from gui.server_events.bonuses import SimpleBonus
_logger = logging.getLogger(__name__)
LootBoxInfo = namedtuple('LootBoxInfo', ('id', 'name', 'category', 'bonuses'))
_VEHICLES_TIER_THRESHOLD = 8
_HO_TOY_BONUS = 'randomHOToy'
_STYLE_3D_BONUS = 'style_3d'

def isHighTierBonusVehicle(bonus):
    return any((vehicle.level >= _VEHICLES_TIER_THRESHOLD for vehicle, _ in bonus.getVehicles()))


def extractCustomizationBonus(bonus):
    value = bonus.getValue()
    if isinstance(value, list):
        value = value[0]
    return bonus.getC11nItem(value)


def extractVehicleBonus(bonus):
    for vehicle, _ in bonus.getVehicles():
        return '{vehName} ({vehLevel})'.format(vehName=vehicle.userName, vehLevel=int2roman(vehicle.level))


def processProbabilityBonuses(probabilityGroups):
    processedBonuses = {}
    for probabilityGroup in probabilityGroups:
        groupName = GUARANTEED_REWARD_GROUP_NAME if probabilityGroup.probability == 1.0 else probabilityGroup.name
        bonusItems = processedBonuses.setdefault(groupName, {}).setdefault(probabilityGroup.probability, {})
        for bonus in parseHORewards(probabilityGroup.bonuses):
            bonusType = _getBonusType(bonus)
            if bonusType == 'customizations':
                item = extractCustomizationBonus(bonus)
                if item is None:
                    continue
                bonusType = item.itemTypeName
                if bonusType == 'style' and item.is3D:
                    bonusType = _STYLE_3D_BONUS
                bonusItem = item.userName
            elif bonus.getName() == 'vehicles':
                bonusItem = extractVehicleBonus(bonus)
            else:
                bonusItem = str(bonus.getValue())
            bonusItems.setdefault(bonusType, set()).add(bonusItem)

    return processedBonuses


def _getBonusType(bonus):
    bonusType = bonus.getName()
    if bonusType == 'currencies':
        return bonus.getCode()
    elif bonusType == 'vehicles':
        if isHighTierBonusVehicle(bonus):
            return 'highTierVehicles'
        return 'lowTierVehicles'
    else:
        if bonusType == _HO_TOY_BONUS:
            toyId = bonus.getContext().get('toyId')
            if toyId is not None and CurrentToyInfo(toyId).getToyType() == ToyTypes.COLOR_FIR:
                return ToyTypes.COLOR_FIR
        return bonusType


@dependency.replace_none_kwargs(adventController=IAdventCalendarController)
def getLootBoxInfo(adventController=None):
    box = adventController.getRewardsLootBox()
    if not box:
        _logger.warning('No LootBox bonuses for progression quests')
        return
    else:
        rawBonuses = adventController.lootBoxesTooltipConfig.boxes.get(box.getID())
        if rawBonuses is None:
            _logger.warning('No bonuses for lootbox %d were found', box.getID())
            return
        bonuses = LootBoxHelper.getLootBoxBonuses(rawBonuses.copy(), convertToNyRandom=True)
        return None if not bonuses else LootBoxInfo(id=box.getID(), name=box.getUserName(), category=box.getCategory(), bonuses=processProbabilityBonuses(bonuses))
