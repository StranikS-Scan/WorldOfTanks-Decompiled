# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/optional_bonuses.py
from __future__ import absolute_import
from future.utils import viewitems, viewvalues
from holiday_ops_common.ho_constants import CurrentHOConstants

def mergeToys(total, key, value, isLeaf=False, count=1, *args):
    result = total.setdefault(key, {})
    for slotID, toysData in viewitems(value):
        slotData = result.setdefault(slotID, {})
        for toyID, toyCount in viewitems(toysData):
            slotData[toyID] = slotData.get(toyID, 0) + count * toyCount


def updateToyBonusCache(bonusNode, cache):
    for slotInfo in viewvalues(bonusNode[CurrentHOConstants.TOYS]):
        for toyID in slotInfo:
            cache.onItemAccepted(CurrentHOConstants.TOYS, toyID)


def updateBonusesInSameGroup(bonusNode, cache):
    for slotInfo in viewvalues(bonusNode[CurrentHOConstants.TOYS]):
        for toyID in slotInfo:
            cache.add(toyID)


def isToyBonusExists(bonusNode, cache):
    for slotInfo in viewvalues(bonusNode[CurrentHOConstants.TOYS]):
        for toyID in slotInfo:
            if cache.isItemExists(CurrentHOConstants.TOYS, toyID):
                return True

    return False


def isToyBonusesInSameGroupAlreadyPicked(bonusNode, cache):
    for slotInfo in viewvalues(bonusNode[CurrentHOConstants.TOYS]):
        for toyID in slotInfo:
            if toyID in cache:
                return True

    return False
