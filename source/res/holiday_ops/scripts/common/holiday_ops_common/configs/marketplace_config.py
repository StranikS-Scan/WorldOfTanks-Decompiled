# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/configs/marketplace_config.py
from __future__ import absolute_import
from future.utils import lmap, viewitems
from math import ceil
from typing import List, Dict, Optional, Callable, Union
from holiday_ops_common.ho_constants import CEIL_EPSILON
from holiday_ops_common.settings import MarketplaceConsts

class MarketplaceConfig(object):
    __slots__ = ('_config',)

    def __init__(self, config):
        self._config = config

    def getCategoryByID(self, categoryID):
        return self._config[categoryID] if 0 <= categoryID < len(self._config) else None

    def getCategoryByName(self, categoryName):
        for categoryData in self._config:
            if categoryData.get(MarketplaceConsts.CATEGORY_NAME, None) == categoryName:
                return categoryData

        return

    def getCategory(self, categoryID):
        if isinstance(categoryID, int):
            return self.getCategoryByID(categoryID)
        else:
            return self.getCategoryByName(categoryID) if isinstance(categoryID, str) else None

    def getCategoryNameByID(self, categoryID):
        category = self.getCategoryByID(categoryID)
        return category.get(MarketplaceConsts.CATEGORY_NAME)

    def getCategoryItems(self, categoryID):
        categoryData = self.getCategory(categoryID)
        return [] if categoryData is None else lmap(CategoryItem, categoryData[MarketplaceConsts.CATEGORY_ITEMS])

    def getCategoryItem(self, categoryID, index):
        categoryData = self.getCategory(categoryID)
        if categoryData is None:
            return
        else:
            itemsData = categoryData[MarketplaceConsts.CATEGORY_ITEMS]
            return CategoryItem(itemsData[index]) if 0 <= index < len(itemsData) else None


class CategoryItem(object):
    __slots__ = ('_itemData', '_actionDiscountProcessors')

    def __init__(self, itemData):
        self._itemData = itemData
        self._actionDiscountProcessors = {MarketplaceConsts.BUY_REWARDS: self.calculateDiscountForBuyReward,
         MarketplaceConsts.CHECK_PREV_HO_LEVEL: self.calculateDiscountForCheckPrevHOLevel}

    def getID(self):
        return self._itemData.get(MarketplaceConsts.ITEM_ID, None)

    def getPrice(self):
        return self._itemData.get(MarketplaceConsts.ITEM_PRICE, 0)

    def getActions(self):
        return self._itemData.get(MarketplaceConsts.ITEM_ACTIONS, None)

    @staticmethod
    def calculateDiscountForBuyReward(actionData, **kwargs):
        inventoryChecker = kwargs['inventoryChecker']
        discount = 0
        for discountValue, _, rewardsData in actionData:
            if inventoryChecker(rewardsData):
                discount += discountValue

        return discount

    @staticmethod
    def calculateDiscountForCheckPrevHOLevel(actionData, **kwargs):
        prevHOLevel = kwargs['prevHOLevel']
        return prevHOLevel * 10 if prevHOLevel > 0 else 0

    def calculateDiscount(self, inventoryChecker, prevHOLevel):
        discount = 0
        actionsData = self.getActions()
        if actionsData is None:
            return discount
        else:
            params = {'inventoryChecker': inventoryChecker,
             'prevHOLevel': prevHOLevel}
            for actionName, actionData in viewitems(actionsData):
                discount += self._actionDiscountProcessors[actionName](actionData, **params)

            return discount

    def getTotalPrice(self, inventoryChecker, prevHOLevel, discount=None):
        if discount is None:
            discount = self.calculateDiscount(inventoryChecker, prevHOLevel)
        defaultPrice = self.getPrice()
        return max(0, int(ceil(defaultPrice * (1 - discount / 100.0) - CEIL_EPSILON)))
