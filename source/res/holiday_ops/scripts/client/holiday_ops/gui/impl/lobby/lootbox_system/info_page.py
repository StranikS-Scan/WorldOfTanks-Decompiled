# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/lootbox_system/info_page.py
from __future__ import absolute_import
import typing
from collections import defaultdict
from frameworks.wulf import WindowFlags
from gui.impl.gen.view_models.views.lobby.lootbox_system.box_model import BoxModel
from gui.impl.lobby.lootbox_system.base.info_page import InfoPage as BaseInfoPage
from gui.impl.pub import WindowImpl
from helpers import dependency
from holiday_ops.gui.impl.lobby.lootbox_system.bonus_packers import getHolidayOpsLootBoxesBonusPacker
from holiday_ops.gui.impl.lobby.lootbox_system.decorators import createHOTooltipContentDecorator
from holiday_ops.helpers.loot_box_helper import parseHORewards
from holiday_ops.skeletons.game_control import IHolidayOpsController
if typing.TYPE_CHECKING:
    from gui.shared.gui_items.loot_box import LootBox

class InfoPage(BaseInfoPage):
    __hoController = dependency.descriptor(IHolidayOpsController)

    @createHOTooltipContentDecorator()
    def createToolTipContent(self, event, contentID):
        return super(InfoPage, self).createToolTipContent(event, contentID)

    def _setLootBoxSlot(self, probability, bonuses):
        bonuses = parseHORewards(bonuses)
        return super(InfoPage, self)._setLootBoxSlot(probability, bonuses)

    def _setLootBox(self, box):
        if not self.__hoController.isEnabled():
            return super(InfoPage, self)._setLootBox(box)
        boxInfo = self.__lootBoxes.getBoxInfo(box.getID())
        boxModel = BoxModel()
        boxModel.setCategory(box.getCategory())
        boxModel.setGuaranteedLimit(boxInfo.get('limit', 0))
        boxModel.setCount(box.getInventoryCount())
        boxModel.setCountToGuaranteed(boxInfo.get('boxCountToGuaranteedBonus', 0))
        slotsModel = boxModel.getSlots()
        slotsModel.clear()
        slotsInfo = boxInfo.get('slots') or {}
        mergedSlots = defaultdict(list)
        for slotID in self.__sortedSlotsIDs(slotsInfo):
            slot = slotsInfo.get(slotID, {})
            probability = slot.get('probability', [0])[0]
            mergedSlots[probability].extend(slot.get('bonuses', []))

        for probability, bonuses in sorted(mergedSlots.items(), reverse=True):
            lbSlot = self._setLootBoxSlot(probability, bonuses)
            slotsModel.addViewModel(lbSlot)

        slotsModel.invalidate()
        return boxModel

    def _getBonusPacker(self):
        return getHolidayOpsLootBoxesBonusPacker(self.__eventName)


class InfoPageWindow(WindowImpl):

    def __init__(self, layer, ctx, **kwargs):
        super(InfoPageWindow, self).__init__(WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN, content=InfoPage(ctx=ctx), layer=layer)
