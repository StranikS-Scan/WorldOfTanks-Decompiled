# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/gift_machine_helper.py
from __future__ import absolute_import
import typing
from helpers import dependency
from holiday_ops.skeletons.game_control import IHolidayOpsController
from lootboxes_common import makeLootboxTokenID
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from gui.shared.gui_items.loot_box import LootBox
    from holiday_ops_common.configs.gift_machine_config import GiftMachineConfig

@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def getHOCoins(itemsCache=None):
    for lootBox in itemsCache.items.tokens.getLootBoxes().values():
        if lootBox.getType() == getCoinType():
            return lootBox

    return None


@dependency.replace_none_kwargs(hoCtrl=IHolidayOpsController)
def getHOGiftMachineConfig(hoCtrl=None):
    return hoCtrl.serverSettings.getGiftMachineConfig()


def getCoinPrice():
    config = getHOGiftMachineConfig()
    return config.getCoinPrice()


def getCoinToken():
    return makeLootboxTokenID(getCoinID())


def getCoinID():
    return getHOGiftMachineConfig().getCoinID()


def getCoinType():
    return getHOGiftMachineConfig().getCoinType()
