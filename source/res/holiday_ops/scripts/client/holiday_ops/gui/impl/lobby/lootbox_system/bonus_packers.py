# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/lootbox_system/bonus_packers.py
from __future__ import absolute_import
from collections import defaultdict
from gui.impl import backport
from gui.impl.backport import TooltipData, createTooltipData
from gui.impl.gen import R
from gui.lootbox_system.base.bonuses_packers import getLootBoxesBonusPackerMap, getPreparedBonusModel, LootBoxSimpleBonusUIPacker, LootBoxCurrenciesBonusUIPacker
from gui.shared.missions.packers.bonus import getDefaultBonusPackersMap, BonusUIPacker, BaseBonusUIPacker, SimpleBonusUIPacker
from gui.shared.utils.functions import makeTooltip
from holiday_ops.helpers.loot_box_helper import HO_RANDOM_RESOURCE, HO_TOYS, HO_TREE_COLORS
from holiday_ops.toy_info import CurrentToyInfo
from holiday_ops_common.ho_constants import CurrentHOConstants, HOCurrency

def getHolidayOpsLootBoxesBonusPacker(eventName):
    simplePacker = HOLootBoxSimpleBonusUIPacker()
    mapping = getDefaultBonusPackersMap()
    lootBoxPackersMap = getLootBoxesBonusPackerMap()
    lootBoxPackersMap.update({'currencies': HOLootBoxCurrenciesBonusUIPacker(),
     CurrentHOConstants.TOYS: HOToyBonusUIPacker(),
     HO_RANDOM_RESOURCE: simplePacker,
     HO_TOYS: RandomHOToysPacker(),
     HO_TREE_COLORS: RandomHOToysPacker()})
    for packer in lootBoxPackersMap.values():
        packer.init(eventName)

    mapping.update(lootBoxPackersMap)
    return BonusUIPacker(mapping)


class HOToyBonusUIPacker(BaseBonusUIPacker):
    __eventName = ''

    @classmethod
    def init(cls, eventName):
        cls.__eventName = eventName

    @classmethod
    def _pack(cls, bonus):
        result = []
        toys = cls.__mergeToys(bonus.getValue())
        for toyId, count in toys.items():
            result.append(cls._packSingleBonus(bonus, toyId, count))

        return result

    @classmethod
    def __mergeToys(cls, toys):
        result = defaultdict(int)
        for toysData in toys.values():
            for toyId in toysData:
                result[toyId] += toysData[toyId]

        return result

    @classmethod
    def _packSingleBonus(cls, bonus, toyId, count):
        model = getPreparedBonusModel(bonus, cls.__eventName)
        toyInfo = CurrentToyInfo(toyId)
        model.setIcon(toyInfo.getIconName())
        model.setValue(str(count))
        return model

    @classmethod
    def _getToolTip(cls, bonus):
        return [ TooltipData(tooltip=None, isSpecial=True, specialAlias=None, specialArgs=[toyId]) for toyId in cls.__mergeToys(bonus.getValue()) ]

    @classmethod
    def _getContentId(cls, bonus):
        toys = cls.__mergeToys(bonus.getValue())
        return [R.views.holiday_ops.mono.holiday_ops.tooltips.ho_decoration_tooltip()] * len(toys)


class RandomHOToysPacker(SimpleBonusUIPacker):
    __eventName = ''

    @classmethod
    def init(cls, eventName):
        cls.__eventName = eventName

    @classmethod
    def _packSingleBonus(cls, bonus, label):
        model = getPreparedBonusModel(bonus, cls.__eventName)
        model.setIcon(bonus.getName())
        model.setLabel(label)
        return model

    @classmethod
    def _getToolTip(cls, bonus):
        if bonus.getName() == HO_TREE_COLORS:
            return [createTooltipData(makeTooltip(header=backport.text(R.strings.holiday_ops.tooltip.randomHOTreeColor.title()), body=backport.text(R.strings.holiday_ops.tooltip.randomHOTreeColor.description())))]
        return [createTooltipData(makeTooltip(header=backport.text(R.strings.holiday_ops.tooltip.randomHOToy.title()), body=backport.text(R.strings.holiday_ops.tooltip.randomHOToy.description())))] if bonus.getName() == HO_TOYS else super(RandomHOToysPacker, cls)._getToolTip(bonus)


class HOLootBoxSimpleBonusUIPacker(LootBoxSimpleBonusUIPacker):

    @classmethod
    def _getToolTip(cls, bonus):
        return [createTooltipData(isSpecial=True, specialArgs=[bonus.getValue(), False])] if bonus.getName() == HO_RANDOM_RESOURCE else super(HOLootBoxSimpleBonusUIPacker, cls)._getToolTip(bonus)

    @classmethod
    def _getContentId(cls, bonus):
        return [R.views.holiday_ops.mono.holiday_ops.tooltips.ho_random_resource_tooltip()] if bonus.getName() == HO_RANDOM_RESOURCE else super(HOLootBoxSimpleBonusUIPacker, cls)._getContentId(bonus)


class HOLootBoxCurrenciesBonusUIPacker(LootBoxCurrenciesBonusUIPacker):

    @classmethod
    def _getToolTip(cls, bonus):
        return [TooltipData(tooltip=None, isSpecial=True, specialAlias=None, specialArgs=[bonus.getCode()])] if bonus.getCode() in HOCurrency.ALL else super(HOLootBoxCurrenciesBonusUIPacker, cls)._getToolTip(bonus)

    @classmethod
    def _getContentId(cls, bonus):
        return [R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_tooltip()] if bonus.getCode() in HOCurrency.ALL else super(HOLootBoxCurrenciesBonusUIPacker, cls)._getContentId(bonus)
