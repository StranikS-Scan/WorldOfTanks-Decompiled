# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/lootbox_system/submodels/multiple_boxes_rewards.py
from __future__ import absolute_import
from gui.impl.lobby.lootbox_system.base.submodels.multiple_boxes_rewards import MultipleBoxesRewards as BaseMultipleBoxesRewards
from holiday_ops.gui.impl.lobby.lootbox_system.bonus_packers import getHolidayOpsLootBoxesBonusPacker
from holiday_ops.gui.impl.lobby.lootbox_system.decorators import createHOTooltipContentDecorator

class MultipleBoxesRewards(BaseMultipleBoxesRewards):

    def _getBonusPacker(self):
        return getHolidayOpsLootBoxesBonusPacker(self.__eventName)

    @createHOTooltipContentDecorator()
    def createToolTipContent(self, event, contentID):
        return super(MultipleBoxesRewards, self).createToolTipContent(event, contentID)
