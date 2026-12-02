# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/items/holiday_ops.py
from __future__ import absolute_import
from future.utils import viewitems, viewvalues
from typing import List, Optional, Dict, TYPE_CHECKING
from constants import IS_BASEAPP
from debug_utils import LOG_CURRENT_EXCEPTION
from holiday_ops_common.exception import HOSoftException
from holiday_ops_common.ho_constants import YEARS_INFO, MIN_ATMOSPHERE_LVL, MAX_ATMOSPHERE_LVL, LEVEL_REWARD_ID_TEMPLATE, TOY_USUAL_TYPES, COLLECTION_SLOTS_XML_PATH, VARIADIC_DISCOUNTS_XML_PATH, TOY_TYPE_IDS_BY_NAME, TOY_TYPES_BY_OBJECT, TOY_OBJECTS_IDS_BY_NAME, SACK_OWNER_TOY_TYPES
from holiday_ops_common.items import collectibles
from holiday_ops_common.readers import readSlots, buildVariadicDiscountsCache
from wotdecorators import singleton
if TYPE_CHECKING:
    from holiday_ops_common.items.collectibles import ToyDescriptor

def _buildToyGroups(toysDescriptors):
    groups = {}
    for toy in toysDescriptors:
        groupID = getToyGroupID(toyDescr=toy)
        groups.setdefault(groupID, [])
        groups[groupID].append(toy.id)

    if not all(viewvalues(groups)):
        raise HOSoftException('Inconsistent toys description. Degenerate group size < 1')
    toysInfos = [TOY_USUAL_TYPES, SACK_OWNER_TOY_TYPES]
    expectedGroupsCount = _calculateExpectedCount(toysInfos)
    if len(groups) == expectedGroupsCount:
        return groups
    missingToys = _findMissingToys(toysInfos, groups)
    raise HOSoftException('Inconsistent toys description. Missing toys (groups len={}, expectedGroupsLen={}): {} of {}'.format(len(groups), expectedGroupsCount, len(missingToys), missingToys))


def _calculateExpectedCount(toysInfos):
    expectedCount = 0
    for toyTypes in toysInfos:
        expectedCount += len(toyTypes)

    return expectedCount


def _findMissingToys(toysInfos, obtainedGroups):

    def _find(toyTypes):
        missing = []
        for typeName in toyTypes:
            if getToyGroupID(TOY_TYPE_IDS_BY_NAME[typeName]) not in obtainedGroups:
                missing.append(typeName)

        return missing

    missingToys = []
    for toyTypes in toysInfos:
        missingToys.extend(_find(toyTypes))

    return missingToys


def dictlike(f):
    return type('', (object,), {'__call__': lambda s, arg: f(arg),
     '__getitem__': lambda s, k: f(*(k if isinstance(k, tuple) else (k,)))})()


@singleton
class g_cache(object):

    def __init__(self):
        self.__cfg = {}

    def __getattr__(self, attr):
        return self.__cfg[attr]

    def init(self, nofail=True):
        cfg = self.__cfg
        try:
            cfg['toys'] = collectibles.g_cache[YEARS_INFO.CURRENT_YEAR_STR].toys
            cfg['slots'] = readSlots(COLLECTION_SLOTS_XML_PATH)
            cfg['levelRewardsByID'] = {level:LEVEL_REWARD_ID_TEMPLATE.format(level) for level in range(MIN_ATMOSPHERE_LVL, MAX_ATMOSPHERE_LVL + 1)}
            cfg['variadicDiscounts'] = buildVariadicDiscountsCache(VARIADIC_DISCOUNTS_XML_PATH)
            if IS_BASEAPP:
                cfg['toyGroups'] = _buildToyGroups(viewvalues(self.toys))
        except Exception:
            self.ffini()
            if nofail:
                raise
            LOG_CURRENT_EXCEPTION()

    def ffini(self):
        self.__cfg.clear()

    def __bool__(self):
        return bool(self.__cfg)

    __nonzero__ = __bool__


def getObjectByToyType(toyType):
    for customizationType, toyTypes in viewitems(TOY_TYPES_BY_OBJECT):
        if toyType in toyTypes:
            return customizationType

    return None


def getToyGroupID(typeID=None, toyDescr=None):
    typeID = TOY_TYPE_IDS_BY_NAME[toyDescr.type] if toyDescr is not None else typeID
    return typeID << 16


def getToyObjectID(toyID=None, toyDescr=None):
    if toyDescr is None:
        toyDescr = g_cache.toys[toyID]
    myType = toyDescr.type
    for o, types in viewitems(TOY_TYPES_BY_OBJECT):
        if myType in types:
            return TOY_OBJECTS_IDS_BY_NAME.get(o, -1)

    return -1


def getToyMask(toyID, year):
    offset = YEARS_INFO.getToyCollectionOffsetForYear(year)
    bytePos = offset + toyID // 8
    mask = 1 << toyID % 8
    return (bytePos, mask)


def init(nofail=True):
    if not g_cache:
        g_cache.init(nofail)
