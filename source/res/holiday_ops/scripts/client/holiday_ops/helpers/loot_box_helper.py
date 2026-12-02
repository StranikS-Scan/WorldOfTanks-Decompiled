# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/loot_box_helper.py
from __future__ import absolute_import
from builtins import object
from collections import namedtuple, defaultdict
from copy import copy
from future.utils import viewitems, viewvalues
from gui.server_events.bonuses import getNonQuestBonuses, CrewBooksBonus, ItemsBonus, SimpleBonus
from holiday_ops.constants import HO_RANDOM_RESOURCE
from holiday_ops.toy_info import CurrentToyInfo
from holiday_ops_common.ho_constants import CurrentHOConstants, HOCurrency, ToyTypes
Slot = namedtuple('Slot', ('name', 'probability', 'bonuses'))
GUARANTEED_REWARD_GROUP_NAME = 'guaranteed'
HO_TOYS = 'hoToys'
HO_TREE_COLORS = 'hoTreeColors'
HO_COIN_TOKEN = 'hoCoinToken'

class LootBoxHelper(object):

    @staticmethod
    def getLootBoxBonuses(data, convertToNyRandom=False):
        bonuses = []
        bonuses.extend(LootBoxHelper.__parseAllOfSection(data.pop('allof', [])))
        _, guaranteedBonuses = LootBoxHelper.__parseRawData(data)
        if guaranteedBonuses:
            bonuses.append(Slot(name=GUARANTEED_REWARD_GROUP_NAME, bonuses=guaranteedBonuses, probability=1.0))
        LootBoxHelper._plainSlots(bonuses, convertToNyRandom)
        return bonuses

    @staticmethod
    def __parseAllOfSection(data):
        slots = []
        for slotsData in data:
            slots.append(LootBoxHelper.__parseSlotSection(slotsData))

        return slots

    @staticmethod
    def __parseSlotSection(data):
        probability, slotName, bonuses = 0, '', []
        if isinstance(data, tuple) and len(data) == 4:
            probability, _, _, rawData = data
            properties, bonuses = LootBoxHelper.__parseRawData(rawData)
            slotName = _stripSlotName(properties.get('name', ''))
            probability = probability[0]
        return Slot(name=slotName, bonuses=bonuses, probability=probability)

    @staticmethod
    def __parseOneOfSection(data):
        bonuses = []
        if data and len(data) == 2:
            _, items = data
            for item in items:
                slot = LootBoxHelper.__parseSlotSection(item)
                if slot.name:
                    bonuses.append(slot)
                bonuses.extend(slot.bonuses)

        return bonuses

    @staticmethod
    def __parseRawData(rawData):
        bonuses = []
        properties = {}
        for k, v in viewitems(rawData):
            if k == 'properties':
                properties.update(v)
            for b in getNonQuestBonuses(k, v):
                name = b.getName()
                if name == 'oneof':
                    bonuses.extend(LootBoxHelper.__parseOneOfSection(b.getValue()))
                if name == CurrentHOConstants.TOYS:
                    bonuses.extend(_extractRandomToy(b.getValue()))
                bonuses.append(b)

        return (properties, bonuses)

    @staticmethod
    def _plainSlots(slots, convertToNyRandom):
        for slot in copy(slots):
            innerSlots = []
            for b in copy(slot.bonuses):
                if isinstance(b, Slot):
                    if convertToNyRandom and b.name == 'nyRandom':
                        slot.bonuses.remove(b)
                        slot.bonuses.extend(_convertToHORandom(b.bonuses[0]))
                    else:
                        slot.bonuses.remove(b)
                        innerSlots.append(b)

            LootBoxHelper._plainSlots(innerSlots, convertToNyRandom)
            slots.extend(innerSlots)
            if not slot.bonuses:
                slots.remove(slot)


def _extractRandomToy(rawData):
    bonuses = []
    for bonusValue in viewvalues(rawData):
        for toyId, count in viewitems(bonusValue):
            bonuses.extend(getNonQuestBonuses('randomHOToy', count, ctx={'toyId': toyId}))

    return bonuses


def _convertToHORandom(bonus):
    if isinstance(bonus, CrewBooksBonus):
        for bonusItem in bonus.getItems():
            crewBook, count = bonusItem
            if crewBook.isCommon():
                return getNonQuestBonuses('randomHOBooklet', count)
            return getNonQuestBonuses('randomHOGuide', count)

    if isinstance(bonus, ItemsBonus):
        for item, count in viewitems(bonus.getItems()):
            if item.isCrewBooster():
                return getNonQuestBonuses('randomHOCrewInstruction', count)
            return getNonQuestBonuses('randomHOInstruction', count)

    return []


def _stripSlotName(name):
    return name.replace('slot_', '')


def parseHORewards(bonuses):
    bonusMap = {HO_RANDOM_RESOURCE: SimpleBonus,
     HO_TOYS: SimpleBonus,
     HO_TREE_COLORS: SimpleBonus}
    filteredBonuses = []
    randomToy = False
    randomTreeColor = False
    resourceDict = defaultdict(list)
    for bonus in bonuses:
        if bonus.getName() == CurrentHOConstants.TOYS:
            randomToy = True
            for data in viewvalues(bonus.getValue()):
                for id in data:
                    if CurrentToyInfo(id).getToyType() == ToyTypes.COLOR_FIR:
                        randomTreeColor = True

        if bonus.getName() == 'currencies' and bonus.getCode() in HOCurrency.ALL:
            resourceDict[bonus.getValue()].append(bonus)
        filteredBonuses.append(bonus)

    for value in viewvalues(resourceDict):
        if len(value) == len(HOCurrency.ALL):
            resourceValue = value[0].getValue()
            filteredBonuses.extend(getNonQuestBonuses(HO_RANDOM_RESOURCE, resourceValue, bonusesDict=bonusMap))
        filteredBonuses.extend(value)

    if randomToy:
        filteredBonuses.extend(getNonQuestBonuses(HO_TOYS, 0, bonusesDict=bonusMap))
    if randomTreeColor:
        filteredBonuses.extend(getNonQuestBonuses(HO_TREE_COLORS, 0, bonusesDict=bonusMap))
    return filteredBonuses
