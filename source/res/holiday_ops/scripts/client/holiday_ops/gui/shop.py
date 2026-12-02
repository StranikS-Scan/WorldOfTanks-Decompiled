# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/shop.py
from __future__ import absolute_import
from constants_utils import ConstInjector
from gui.shop import GoldPurchaseReason, showBuyGoldWebOverlay, Source

def _getParams(reason, price, itemId=None):
    params = {'reason': reason,
     'goldPrice': price,
     'source': Source.EXTERNAL}
    if itemId is not None:
        params['itemId'] = itemId
    return params


def registerShopBuyGold(personality):
    HOGoldPurchaseReason.inject(personality)


class HOGoldPurchaseReason(GoldPurchaseReason, ConstInjector):
    _const_type = str
    SACK = 'sack'
    PET = 'pet'
    MASTERY_REWARD = 'mastery_reward'


def showBuyGoldForSack(fullPrice):
    showBuyGoldWebOverlay(_getParams(HOGoldPurchaseReason.SACK, fullPrice))


def showBuyGoldForPet(fullPrice):
    showBuyGoldWebOverlay(_getParams(HOGoldPurchaseReason.PET, fullPrice))


def showBuyGoldForMasteryReward(fullPrice):
    showBuyGoldWebOverlay(_getParams(HOGoldPurchaseReason.MASTERY_REWARD, fullPrice))
