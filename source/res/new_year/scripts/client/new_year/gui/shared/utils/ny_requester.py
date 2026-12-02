# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: new_year/scripts/client/new_year/gui/shared/utils/ny_requester.py
import typing
import BigWorld
from adisp import adisp_async
from gui.shared.utils.requesters.abstract import AbstractSyncDataRequester
from new_year.ny_constants import SyncDataKeys
from new_year.gui.shared.ny_toy_info import NewYearCurrentToyInfo
from new_year_common.settings import CURRENT_PDATA_KEY

class NewYearToy(NewYearCurrentToyInfo):
    __slots__ = ('__totalCount', '__unseenCount', '__unseenInCollection', '__slotsCount')

    def __init__(self, toyId, totalCount, unseenFlag, slotsCount):
        super(NewYearToy, self).__init__(toyId)
        self.__totalCount = totalCount
        self.__slotsCount = slotsCount
        self.__unseenCount = unseenFlag >> 1
        self.__unseenInCollection = not bool(unseenFlag % 2)

    def getCount(self):
        return self.__totalCount

    def getUnseenCount(self):
        return self.__unseenCount

    def getSlotsCount(self):
        return self.__slotsCount

    def getUsedCount(self):
        return self.__slotsCount

    def isNewInCollection(self):
        return self.__unseenInCollection

    def __cmp__(self, other):
        if other.getRank() != self.getRank():
            return other.getRank() - self.getRank()
        if self.__unseenCount and not other.getUnseenCount():
            return -1
        if not self.__unseenCount and other.getUnseenCount():
            return 1
        if self.__unseenInCollection and not other.isNewInCollection():
            return -1
        return -1 if not self.__unseenInCollection and other.isNewInCollection() else self.getID() - other.getID()


class NyTamagotchiRaidRequester(AbstractSyncDataRequester):

    @adisp_async
    def _requestCache(self, callback=None):
        BigWorld.player().nyTamagotchiRaid.getCache(lambda resID, value: self._response(resID, value, callback))

    def _preprocessValidData(self, data):
        return dict(data or {})

    def getCurrentRaid(self):
        return self.getCacheValue(SyncDataKeys.RAID_CURRENT, {})

    def getDisclosedReceipts(self):
        return self.getCacheValue(SyncDataKeys.RAID_DISCLOSED_RECEIPTS, {})

    def getReceiptLimits(self):
        return self.getCacheValue(SyncDataKeys.RAID_RECEIPT_LIMITS, {})

    def getStatistics(self):
        return self.getCacheValue(SyncDataKeys.RAID_STATISTICS, {})

    def getBoostAmount(self):
        return self.getCacheValue(SyncDataKeys.RAID_BOOST_AMOUNT, 0)


class NewYearRequester(AbstractSyncDataRequester):
    dataKey = CURRENT_PDATA_KEY

    def getToys(self):
        return self.getCacheValue(SyncDataKeys.INVENTORY_TOYS, {})

    def getSlots(self):
        return self.getCacheValue(SyncDataKeys.SLOTS, [])

    def getAtmPoints(self):
        return self.getCacheValue(SyncDataKeys.POINTS, 0)

    def getMaxLevel(self):
        return self.getCacheValue(SyncDataKeys.MAX_LEVEL, 0)

    def getAlbums(self):
        return self.getCacheValue(SyncDataKeys.ALBUMS, {})

    def getToyCollection(self):
        return self.getCacheValue(SyncDataKeys.TOY_COLLECTION)

    def getCollectionDistributions(self):
        return self.getCacheValue(SyncDataKeys.COLLECTION_DISTRIBUTIONS, {})

    def getShardsCount(self):
        return self.getCacheValue(SyncDataKeys.TOY_FRAGMENTS, 0)

    def getFillersCount(self):
        return self.getCacheValue(SyncDataKeys.FILLERS, 0)

    def getSelectedDiscounts(self):
        return self.getCacheValue(SyncDataKeys.SELECTED_DISCOUNTS, set())

    def getMaxReachedBonusValue(self, bonusType):
        return self._getMaxReachedBonus(bonusType).get(SyncDataKeys.MAX_BONUS_VALUE, 0.0)

    def getMaxReachedBonusInfo(self, bonusType):
        return self._getMaxReachedBonus(bonusType).get(SyncDataKeys.MAX_BONUS_INFO, (0, 0, 0))

    def _getMaxReachedBonus(self, bonusType):
        return self.getCacheValue(SyncDataKeys.MAX_BONUS, {}).get(bonusType, {})

    @adisp_async
    def _requestCache(self, callback):
        BigWorld.player().festivities.getCache(lambda resID, value: self._response(resID, value, callback))

    def _preprocessValidData(self, data):
        nyData = data.get(self.dataKey, {})
        result = dict(nyData)
        if SyncDataKeys.INVENTORY_TOYS in nyData:
            inventoryToys = {}
            for toyId, (totalCount, unseenFlag, slotsCount) in nyData[SyncDataKeys.INVENTORY_TOYS].iteritems():
                inventoryToys[toyId] = NewYearToy(toyId, totalCount, unseenFlag, slotsCount)

            result[SyncDataKeys.INVENTORY_TOYS] = inventoryToys
        return result
