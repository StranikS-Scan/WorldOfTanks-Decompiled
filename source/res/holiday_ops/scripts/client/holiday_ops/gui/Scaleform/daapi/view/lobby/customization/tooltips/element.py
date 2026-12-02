# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/Scaleform/daapi/view/lobby/customization/tooltips/element.py
from __future__ import absolute_import
import nations
from CurrentVehicle import g_currentPreviewVehicle, g_currentVehicle
from gui import GUI_NATIONS_ORDER_INDICES
from gui.Scaleform.daapi.view.lobby.customization.tooltips import ElementTooltip
from gui.impl import backport
from gui.impl.gen import R
from gui.shared.formatters import text_styles
from gui.shared.gui_items.customization import CustomizationTooltipContext
from gui.shared.tooltips import formatters

class MultiElementAwardTooltip(ElementTooltip):

    def _packBlocks(self, *args):
        result = []
        for intCD in args:
            self._item = self.itemsCache.items.getItemByCD(intCD)
            topBlocks = [self._packTitleBlock(), self._packIconBlock(self._item.isDim())]
            result.append(formatters.packBuildUpBlockData(blocks=topBlocks))

        block = self._packCharacteristicsBlock()
        if block:
            result.append(block)
        self.boundVehs = self._item.getBoundVehicles()
        self.installedVehs = self._item.getInstalledVehicles()
        block = self._packSuitableBlock()
        if block:
            result.append(block)
        return result


class ShortMultiElementAwardTooltip(ElementTooltip):

    def _packBlocks(self, *args):
        result = []
        for intCD in args:
            self._item = self._itemsCache.items.getItemByCD(intCD)
            config = CustomizationTooltipContext(intCD)
            if config.vehicleIntCD == 0:
                self.__vehicle = None
            elif config.vehicleIntCD == -1:
                if g_currentPreviewVehicle.isPresent():
                    self.__vehicle = g_currentPreviewVehicle.item
                else:
                    self.__vehicle = g_currentVehicle.item
            else:
                self.__vehicle = self._itemsCache.items.getItemByCD(config.vehicleIntCD)
            self.boundVehs = self._item.getBoundVehicles()
            self.installedVehs = self._item.getInstalledVehicles()
            topBlocks = [self._packTitleBlock()]
            suitableBlock = self._packSuitableBlock()
            if suitableBlock:
                topBlocks.append(suitableBlock)
            iconBlock = self._packIconBlock(self._item.isDim())
            if iconBlock:
                topBlocks.append(iconBlock)
            padding = formatters.packPadding(top=0, right=0, bottom=-20, left=0)
            result.append(formatters.packBuildUpBlockData(blocks=topBlocks, stretchLast=True, padding=padding))

        block = self._packCharacteristicsBlock()
        if block:
            block['padding'] = formatters.packPadding(top=-12, right=0, bottom=-8, left=0)
            result.append(block)
        return result

    def _getSuitableBlocks(self):
        conditions = []
        for node in self._item.descriptor.filter.include:
            if node.nations:
                sortedNations = sorted(node.nations, key=GUI_NATIONS_ORDER_INDICES.get)
                for nation in sortedNations:
                    name = nations.NAMES[nation]
                    conditions.append(backport.text(R.strings.menu.nations.dyn(name)()))

        if not conditions:
            return []
        blocks = []
        title = R.strings.vehicle_customization.customization.tooltip.suitableNations.title()
        text = backport.text(title, nations=', '.join(conditions))
        blocks.append(formatters.packTextBlockData(text=text_styles.main(text), padding=formatters.packPadding(top=0, right=0, bottom=5, left=0)))
        return blocks
