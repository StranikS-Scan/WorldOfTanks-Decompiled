# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/toy_info.py
from __future__ import absolute_import, division
import logging
from collections import namedtuple
from future.utils import viewvalues
from helpers import dependency
from holiday_ops.gui.ho_constants import TOY_PREFIX
from gui.impl.gen import R
from holiday_ops_common.ho_constants import ToyTypes, YEARS_INFO
from holiday_ops_common.items import collectibles, holiday_ops
from skeletons.gui.shared import IItemsCache
from skeletons.gui.lobby_context import ILobbyContext
_logger = logging.getLogger(__name__)
_SLOT_TYPE_ORDER = {v:i for i, v in enumerate((ToyTypes.MEGA_FIR,
 ToyTypes.MEGA_TABLEFUL,
 ToyTypes.MEGA_INSTALLATION,
 ToyTypes.MEGA_ILLUMINATION,
 ToyTypes.KIOSK,
 ToyTypes.ATTRACTION,
 ToyTypes.GARLAND_FAIR,
 ToyTypes.GARLAND_INSTALLATION,
 ToyTypes.FERRIS_WHEEL,
 ToyTypes.CASTLE,
 ToyTypes.AIR_BALLOON,
 ToyTypes.BRIDGE,
 ToyTypes.TOP,
 ToyTypes.GARLAND,
 ToyTypes.GARLAND_FIR,
 ToyTypes.BALL,
 ToyTypes.FLOOR,
 ToyTypes.TABLE,
 ToyTypes.KITCHEN,
 ToyTypes.SCULPTURE,
 ToyTypes.DECORATION,
 ToyTypes.SCULPTURE_LIGHT,
 ToyTypes.TREES,
 ToyTypes.GROUND_LIGHT,
 ToyTypes.TENT,
 ToyTypes.PAVILION,
 ToyTypes.EXPOSITION,
 ToyTypes.SNOW_ITEM,
 ToyTypes.PYRO,
 ToyTypes.SACK_OWNER_BOWL,
 ToyTypes.SACK_OWNER_TOY,
 ToyTypes.SACK_OWNER_HOUSE,
 ToyTypes.SACK_OWNER_HAT,
 ToyTypes.COLOR_FIR))}
_SortPriorityPart = namedtuple('SortPriorityPart', ('value', 'max'))

def registerInDict(registryDict, keyName):

    def wrapper(objectValue):
        registryDict[keyName] = objectValue
        return objectValue

    return wrapper


def _packSortPriority(descriptor):
    order = (_SortPriorityPart(_SLOT_TYPE_ORDER[descriptor.type], max(viewvalues(_SLOT_TYPE_ORDER))),)
    value = offset = 0
    for part in reversed(order):
        value |= part.value << offset
        offset += part.max.bit_length()

    return value


class _CommonToyInfo(object):
    COLLECTION_NAME = ''
    _itemsCache = dependency.descriptor(IItemsCache)
    _lobbyCtx = dependency.descriptor(ILobbyContext)
    __slots__ = ('_descriptor',)

    def __init__(self, descriptor):
        super(_CommonToyInfo, self).__init__()
        self._descriptor = descriptor

    def getToyType(self):
        return self._descriptor.type

    def getID(self):
        return self._descriptor.id

    def getIconName(self):
        return self._descriptor.icon

    def getDropSource(self):
        return self._descriptor.dropSource

    def isInCollection(self):
        toyCollection = self._itemsCache.items.festivity.getToyCollection()
        toyID = self.getID()
        bytePos = YEARS_INFO.getToyCollectionOffsetForYear(self.COLLECTION_NAME) + toyID // 8
        mask = 1 << toyID % 8
        return True if toyCollection[bytePos] & mask else False

    def getIcon(self, size='medium'):
        res = R.images.holiday_ops.gui.maps.icons.holidayOps.toys.dyn(size).dyn(self.getIconName())
        if not res.exists():
            _logger.error('Missing HO Toy icon. Toy ID: %s; icon size: %s.', self.getID(), size)
            return R.invalid()
        return res()


class _BackportToyInfo(_CommonToyInfo):
    __slots__ = ()

    def getLocalKey(self):
        return TOY_PREFIX + str(self.getID())

    def getName(self):
        return R.strings.toys.decorations.dyn(self.getLocalKey()).name()

    def getDesc(self):
        return R.strings.toys.decorations.dyn(self.getLocalKey()).description()


class CurrentToyInfo(_BackportToyInfo):
    COLLECTION_NAME = YEARS_INFO.CURRENT_YEAR_STR
    __slots__ = ('__sortPriority',)

    def __init__(self, toyID):
        descriptor = collectibles.g_cache[self.COLLECTION_NAME].toys[toyID]
        super(CurrentToyInfo, self).__init__(descriptor)
        self.__sortPriority = _packSortPriority(descriptor)

    def getToyObject(self):
        return holiday_ops.getObjectByToyType(self.getToyType())

    def getSortPriority(self):
        return self.__sortPriority
