# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/progression_reward_packers.py
from __future__ import absolute_import
import typing
from advent_calendar.gui.impl.lobby.feature.progression_reward_packers import LootboxTokensPacker as BaseLootboxTokensPacker, ProgressionBonusUIPacker, getProgressionBonusMapping
from constants import LOOTBOX_TOKEN_PREFIX
from gui.impl.backport import TooltipData
from gui.impl.gen import R
if typing.TYPE_CHECKING:
    from typing import List
    from gui.server_events.bonuses import TokensBonus

def getProgressionBonusPacker():
    mapping = getProgressionBonusMapping()
    mapping.update({'lootBox': LootboxTokensPacker()})
    return ProgressionBonusUIPacker(mapping)


class LootboxTokensPacker(BaseLootboxTokensPacker):

    @classmethod
    def _getContentId(cls, bonus):
        return [ R.views.advent_calendar_ho.mono.lobby.tooltips.advent_calendar_big_loot_box_tooltip() for tokenID in bonus.getTokens() if tokenID.startswith(LOOTBOX_TOKEN_PREFIX) ]

    @classmethod
    def getCustomToolTip(cls, bonus, questID):
        return [ TooltipData(specialArgs=(questID,)) for tokenID in bonus.getTokens() if tokenID.startswith(LOOTBOX_TOKEN_PREFIX) ]
