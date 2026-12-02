# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/ho_marketplace_helper.py
from __future__ import absolute_import
import typing
from future.utils import viewitems
from gui.shared.gui_items import GUI_ITEM_TYPE_INDICES, GUI_ITEM_TYPE
from helpers import dependency
from holiday_ops.gui.impl.lobby.marketplace import bonusChecker
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common.settings import MarketplaceConsts
from skeletons.gui.customization import ICustomizationService
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from holiday_ops_common.configs.marketplace_config import MarketplaceConfig

def _getItemTypeID(itemTypeName):
    if itemTypeName == 'projection_decal':
        itemTypeID = GUI_ITEM_TYPE.PROJECTION_DECAL
    elif itemTypeName == 'personal_number':
        itemTypeID = GUI_ITEM_TYPE.PERSONAL_NUMBER
    else:
        itemTypeID = GUI_ITEM_TYPE_INDICES.get(itemTypeName)
    return itemTypeID


@dependency.replace_none_kwargs(hoCtrl=IHolidayOpsController)
def getHOMarketplaceConfig(hoCtrl=None):
    return hoCtrl.serverSettings.getMarketplaceConfig()


def isCollectionReceived(yearName):
    config = getHOMarketplaceConfig()
    items = config.getCategoryItems(yearName)
    return False if not items else all((isCollectionItemReceived(item) for item in items))


def isCollectionItemReceived(item):
    return getCollectionReceivedCount(item) > 0


@dependency.replace_none_kwargs(service=ICustomizationService)
def getCollectionCompleteInfo(item, service=None):
    completed, total = (0, 0)
    if isCollectionItemReceived(item):
        return (completed, total)
    actions = item.getActions()
    actionData = actions.get(MarketplaceConsts.BUY_REWARDS)
    if actionData:
        for _, _, rewardsData in actionData:
            for rewardType, rewards in viewitems(rewardsData):
                if rewardType != 'customizations':
                    continue
                for reward in rewards:
                    guiType = _getItemTypeID(reward.get('custType'))
                    item = service.getItemByID(guiType, reward.get('id'))
                    if item.isInInventory or item.installedCount():
                        completed += 1
                        break

                total += 1

    return (completed, total)


@dependency.replace_none_kwargs(service=ICustomizationService)
def getCollectionReceivedCount(item, service=None):
    actions = item.getActions()
    if actions is None:
        return 0
    else:
        actionData = actions.get(MarketplaceConsts.BUY_REWARDS)
        if not actionData:
            return 0
        groupMinimums = []
        for _, _, rewardsData in actionData:
            customizations = rewardsData.get('customizations')
            if not customizations:
                continue
            counts = []
            for reward in customizations:
                guiType = _getItemTypeID(reward.get('custType'))
                item = service.getItemByID(guiType, reward.get('id'))
                if item is None:
                    continue
                perBundleValue = reward.get('value', 1) or 1
                counts.append(item.fullCount() // perBundleValue)

            if counts:
                groupMinimums.append(min(counts))

        return min(groupMinimums) if groupMinimums else 0


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def calcMarketplaceItemDiscount(item, yearName, itemsCache=None):
    if isCollectionItemReceived(item):
        return 0
    prevLevel = itemsCache.items.festivity.getPrevHOLevel(yearName)
    discount = item.calculateDiscount(bonusChecker, prevLevel)
    return 0 if discount >= 100 else discount
