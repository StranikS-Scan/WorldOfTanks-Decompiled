# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/marketplace/__init__.py
from __future__ import absolute_import
from future.utils import viewitems
from adisp import adisp_process
from gui.Scaleform.daapi.view.lobby.customization.context.styled_mode import StyledMode
from gui.customization.constants import CustomizationModes
from gui.server_events.bonuses import getNonQuestBonuses
from gui.shared.gui_items import GUI_ITEM_TYPE, GUI_ITEM_TYPE_INDICES
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import CollectionName
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getHOMarketplaceRewardBonuses
from holiday_ops.gui.impl.lobby.ho_views_helpers import marketPlaceKeySortOrder
from holiday_ops_common.settings import MarketplaceConsts
from shared_utils import awaitNextFrame
from skeletons.gui.customization import ICustomizationService
from skeletons.gui.shared import IItemsCache
_COLLECTIONS_UI_IDS_MAP = {'gift': CollectionName.GIFTSYSTEM,
 'cat': CollectionName.CAT,
 'atm': CollectionName.ATM,
 'gift2': CollectionName.GIFT2,
 'bro': CollectionName.BRO,
 'dog': CollectionName.DOG,
 'surprise': CollectionName.SURPRISE,
 'newyear': CollectionName.NEWYEAR,
 'christmas': CollectionName.CHRISTMAS,
 'oriental': CollectionName.ORIENTAL,
 'fairytale': CollectionName.FAIRYTALE,
 'mega': CollectionName.MEGA,
 'soviet': CollectionName.SOVIET,
 'modernWestern': CollectionName.MODERNWESTERN,
 'traditionalWestern': CollectionName.TRADITIONALWESTERN,
 'asian': CollectionName.ASIAN}

def _getItemTypeID(itemTypeName):
    if itemTypeName == 'projection_decal':
        itemTypeID = GUI_ITEM_TYPE.PROJECTION_DECAL
    elif itemTypeName == 'personal_number':
        itemTypeID = GUI_ITEM_TYPE.PERSONAL_NUMBER
    else:
        itemTypeID = GUI_ITEM_TYPE_INDICES.get(itemTypeName)
    return itemTypeID


def getMarketItemBonusesFromItem(item):
    actions = item.getActions()
    rewards = actions.get(MarketplaceConsts.BUY_REWARDS)
    if rewards:
        bonuses = []
        for _, _, bonusData in rewards:
            bonuses.extend(createBonuses(bonusData))

        return bonuses
    return []


def getMarketRewards(item, isMerge=False):
    bonuses = getMarketItemBonusesFromItem(item)
    return getHOMarketplaceRewardBonuses(bonuses, isMerge, sortKey=lambda b: marketPlaceKeySortOrder(*b))


def createBonuses(bonusData):
    bonuses = []
    for name, value in viewitems(bonusData):
        for bonus in getNonQuestBonuses(name, value):
            bonuses.append(bonus)

    return bonuses


@dependency.replace_none_kwargs(service=ICustomizationService)
def bonusChecker(rewardsData, service=None):
    for rewardType, rewards in viewitems(rewardsData):
        if rewardType != 'customizations':
            continue
        for reward in rewards:
            guiType = _getItemTypeID(reward.get('custType'))
            item = service.getItemByID(guiType, reward.get('id'))
            if item.isInInventory or item.installedCount():
                return True

    return False


def getKitName(item):
    splitID = item.getID().split(':')
    if len(splitID) > 2:
        name = splitID[2]
    else:
        name = splitID[1]
    return _COLLECTIONS_UI_IDS_MAP.get(name, CollectionName.UNDEFINED).value


@adisp_process
@dependency.replace_none_kwargs(service=ICustomizationService, itemsCache=IItemsCache)
def showStyleFromMarketPlace(styleID, vehInvID, service=None, itemsCache=None):
    yield awaitNextFrame()

    def styleCallback():
        if styleID is not None:
            style = service.getItemByID(GUI_ITEM_TYPE.STYLE, styleID)
            vehicle = itemsCache.items.getVehicle(vehInvID)
            installedOn = style.getInstalledVehicles()
            if vehicle.intCD not in installedOn:
                ctx = service.getCtx()
                ctx.changeMode(CustomizationModes.STYLE_2D)
                ctx.mode.installItem(style.intCD, StyledMode.STYLE_SLOT)
        return

    service.showCustomization(vehInvID, callback=styleCallback)
