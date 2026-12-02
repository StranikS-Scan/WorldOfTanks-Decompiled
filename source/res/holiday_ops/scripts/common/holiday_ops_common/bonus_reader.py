# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/bonus_reader.py
from __future__ import absolute_import
from holiday_ops_common.exception import HOSoftException
from holiday_ops_common.ho_constants import YEARS, YEARS_INFO
from holiday_ops_common.items import collectibles, holiday_ops

def readBonusHOToy(bonus, name, section, eventType, year, checkLimit):
    if section.has_key('id'):
        tid = section['id'].asInt
        cache = collectibles.g_cache[YEARS.getYearStrFromYearNum(year)].toys
        if tid not in cache:
            raise HOSoftException('Unknown HO{} toyID: {}'.format(year, tid))
        count = section['count'].asInt if section.has_key('count') else 0
        isCurrentYear = year == YEARS_INFO.CURRENT_YEAR
        slotID = section['slotID'].asInt if section.has_key('slotID') else -1
        if isCurrentYear and slotID == -1:
            raise HOSoftException('Missing slot id')
        if isCurrentYear and (slotID < 0 or slotID >= len(holiday_ops.g_cache.slots) or holiday_ops.g_cache.slots[slotID].type != cache[tid].type):
            raise HOSoftException('Invalid slot id: {}'.format(slotID))
        toysCollectionKey = YEARS_INFO.getCollectionKeyForYear(year)
        hoToys = bonus.setdefault(toysCollectionKey, {})
        hoToys.setdefault(slotID, {})[tid] = count
