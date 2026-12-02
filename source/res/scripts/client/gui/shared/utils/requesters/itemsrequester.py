# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/utils/requesters/ItemsRequester.py
from __future__ import absolute_import
import logging
import operator
from builtins import range, zip
from collections import defaultdict, namedtuple
from future.utils import iteritems, itervalues, lfilter, listvalues, viewitems, viewvalues
from past.builtins import unicode
from typing import TYPE_CHECKING
import BigWorld
import constants
import dossiers2
import nations
from PlayerEvents import g_playerEvents
from account_shared import LayoutIterator
from adisp import adisp_async, adisp_process
from battle_pass_common import BATTLE_PASS_PDATA_KEY
from constants import CustomizationInvData, SkinInvData
from debug_utils import LOG_DEBUG, LOG_NOTE, LOG_WARNING
from dossiers2.ui.achievements import BADGES_BLOCK
from goodies.goodie_constants import GOODIE_STATE
from gui.game_loading.resources.consts import Milestones
from gui.shared.gui_items import GUI_ITEM_TYPE, GUI_ITEM_TYPE_NAMES, ItemsCollection, checkForTags, getVehicleSuitablesByType
from gui.shared.gui_items.Vehicle import VEHICLE_TAGS
from gui.shared.gui_items.gui_item_economics import ITEM_PRICE_EMPTY
from gui.shared.utils.requesters import vehicle_items_getter
from gui.shared.utils.tankmen_stats_cache import TankmenStatsCache
from helpers import dependency, isPlayerAvatar
from items import getTypeOfCompactDescr, makeIntCompactDescrByID, tankmen, vehicles
from items.components.c11n_constants import CustomizationDisplayType, SeasonType
from items.components.crew_skins_constants import CrewSkinType
from nation_change.nation_change_helpers import isMainInNationGroupSafe, iterVehiclesWithNationGroupInOrder, iterVehTypeCDsInNationGroup
from shared_utils.account_helpers.diff_utils import synchronizeDicts
from skeletons.gui.game_control import IVehiclePostProgressionController
from skeletons.gui.shared import IItemsCache, IItemsRequester
from skeletons.gui.shared.gui_items import IGuiItemsFactory
from gui.shared.system_factory import GuiItemsCacheInvalidatorParams, collectGuiItemsCacheInvalidators
from wg_async import wg_async, wg_await, distributeLoopOverTicks
if TYPE_CHECKING:
    from typing import Optional, Dict, List
    import gui
    from skeletons.gui.shared.utils import requesters
    from disjoint_set import DisjointSet
    from gui.shared.gui_items.badge import Badge
    from gui.shared.gui_items.Tankman import Tankman
    from gui.shared.gui_items.Vehicle import Vehicle
    from gui.veh_post_progression.models.progression import PostProgressionItem
    from items.vehicles import VehicleType
    from gui.shared.gui_items.customization.c11n_items import Customization
_logger = logging.getLogger(__name__)
DO_LOG_BROKEN_SYNC = False

def getDiffID(itemdID):
    if isinstance(itemdID, tuple):
        itemdID, _ = itemdID
    return itemdID


class _CriteriaCondition(object):

    def __call__(self, item):
        raise NotImplementedError


class PredicateCondition(_CriteriaCondition):

    def __init__(self, predicate):
        super(PredicateCondition, self).__init__()
        self.predicate = predicate

    def __call__(self, item):
        return self.predicate(item)

    def lookInInventory(self):
        return False

    def getIntCDProtector(self):
        return None


class InventoryPredicateCondition(PredicateCondition):

    def lookInInventory(self):
        return True


class CompoundPredicateCondition(PredicateCondition):

    def __init__(self, *predicates):
        self.predicates = predicates

    def lookInInventory(self):
        for predicate in self.predicates:
            if not predicate.lookInInventory():
                return False

        return True

    def __call__(self, item):
        for predicate in self.predicates:
            if not predicate(item):
                return False

        return True


class NegativeCompoundPredicateCondition(CompoundPredicateCondition):

    def __call__(self, item):
        for predicate in self.predicates:
            if not predicate(item):
                return True

        return False

    def lookInInventory(self):
        for predicate in self.predicates:
            if predicate.lookInInventory():
                return False

        return super(NegativeCompoundPredicateCondition, self).lookInInventory()


class OrCompoundPredicateCondition(CompoundPredicateCondition):

    def __call__(self, item):
        for predicate in self.predicates:
            if predicate(item):
                return True

        return not self.predicates

    def lookInInventory(self):
        for predicate in self.predicates:
            if not predicate.lookInInventory():
                return False

        return self.predicates


class IntCDProtector(object):
    __slots__ = ('__intCDs',)

    def __init__(self, *intCDs):
        super(IntCDProtector, self).__init__()
        self.__intCDs = intCDs

    def isUnlinked(self):
        return not self.__intCDs

    def isTriggered(self, intCD):
        return intCD not in self.__intCDs


class SelectDistinctFilter(object):

    def __init__(self, dsu):
        self._dsu = dsu
        self._filtered_roots = set()

    def __call__(self, item):
        root = self._dsu.getRoot(item)
        if root is None:
            return True
        elif root in self._filtered_roots:
            return False
        else:
            self._filtered_roots.add(root)
            return True


class RequestCriteria(object):

    def __init__(self, *args):
        self._conditions = args
        self._protector = None
        return

    def __call__(self, item):
        for c in self._conditions:
            if not c(item):
                return False

        return True

    def __or__(self, other):
        return RequestCriteria(*(self._conditions + other.getConditions()))

    def __invert__(self):
        return RequestCriteria(NegativeCompoundPredicateCondition(*self._conditions))

    def __xor__(self, other):
        selfConditions = CompoundPredicateCondition(*self._conditions)
        otherConditions = CompoundPredicateCondition(*other.getConditions())
        return RequestCriteria(OrCompoundPredicateCondition(selfConditions, otherConditions))

    def getConditions(self):
        return self._conditions

    def getIntCDProtector(self):
        return self._protector

    def lookInInventory(self):
        for condition in self._conditions:
            if condition.lookInInventory():
                return True

        return False

    @property
    def conditions(self):
        return self._conditions


class IntCDProtectionRequestCriteria(RequestCriteria):

    def __init__(self, condition, intCDs):
        super(IntCDProtectionRequestCriteria, self).__init__(PredicateCondition(condition))
        self._protector = IntCDProtector(*intCDs)


class VehsSuitableCriteria(RequestCriteria):

    def __init__(self, vehsItems, itemTypeIDs=None):
        itemTypeIDs = itemTypeIDs or GUI_ITEM_TYPE.VEHICLE_MODULES
        suitableCompDescrs = set()
        for vehicle in vehsItems:
            for itemTypeID in itemTypeIDs:
                self._selectAllSuitableItemsByVehicle(vehicle, itemTypeID, suitableCompDescrs)

        super(VehsSuitableCriteria, self).__init__(PredicateCondition(lambda item: item.intCD in suitableCompDescrs))

    def _selectAllSuitableItemsByVehicle(self, vehicle, itemTypeID, outSuitableCompDescrs):
        self._selectAllSuitableItemsByVehicleDescr(vehicle.descriptor, itemTypeID, outSuitableCompDescrs)

    @staticmethod
    def _selectAllSuitableItemsByVehicleDescr(vehicleDescr, itemTypeID, outSuitableCompDescrs):
        for descr in getVehicleSuitablesByType(vehicleDescr, itemTypeID)[0]:
            outSuitableCompDescrs.add(descr.compactDescr)


class VehsMultiNationSuitableCriteria(VehsSuitableCriteria):
    itemsCache = dependency.descriptor(IItemsCache)

    def _selectAllSuitableItemsByVehicle(self, vehicle, itemTypeID, outSuitableCompDescrs):
        self._selectAllSuitableItemsByVehicleDescr(vehicle.descriptor, itemTypeID, outSuitableCompDescrs)
        if vehicle.hasNationGroup:
            targetVehCD = next(iterVehTypeCDsInNationGroup(vehicle.intCD))
            if targetVehCD:
                self._selectAllSuitableItemsByVehicleDescr(self.itemsCache.items.getItemByCD(targetVehCD).descriptor, itemTypeID, outSuitableCompDescrs)


def _hasSuitableC11n(vehicle, items):
    return False if vehicle.isOutfitLocked else any((item.mayInstall(vehicle) for item in items))


class VehicleCanInstallC11nCriteria(RequestCriteria):
    _itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, itemTypeID, criteria, items):
        if items is None:
            items = listvalues(self._itemsCache.items.getItems(itemTypeID, criteria))
        else:
            items = lfilter(criteria, items)
        super(VehicleCanInstallC11nCriteria, self).__init__(PredicateCondition(lambda vehicle: _hasSuitableC11n(vehicle, items)))
        return


class REQ_CRITERIA(object):
    EMPTY = RequestCriteria()
    ALL = RequestCriteria(PredicateCondition(lambda i: True))
    NONE = RequestCriteria(PredicateCondition(lambda i: False))
    CUSTOM = staticmethod(lambda predicate: RequestCriteria(PredicateCondition(predicate)))
    HIDDEN = RequestCriteria(PredicateCondition(operator.attrgetter('isHidden')))
    SECRET = RequestCriteria(PredicateCondition(operator.attrgetter('isSecret')))
    COLLECTIBLE = RequestCriteria(PredicateCondition(operator.attrgetter('isCollectible')))
    DISCLOSABLE = RequestCriteria(PredicateCondition(lambda item: item.inventoryCount > 0 or not item.isSecret))
    UNLOCKED = RequestCriteria(PredicateCondition(operator.attrgetter('isUnlocked')))
    REMOVABLE = RequestCriteria(PredicateCondition(operator.attrgetter('isRemovable')))
    INVENTORY = RequestCriteria(InventoryPredicateCondition(lambda item: item.inventoryCount > 0))
    NATIONS = staticmethod(lambda nationIDs=list(nations.INDICES): RequestCriteria(PredicateCondition(lambda item: item.nationID in nationIDs)))
    INNATION_IDS = staticmethod(lambda innationIDs: RequestCriteria(PredicateCondition(lambda item: item.innationID in innationIDs)))
    ITEM_TYPES = staticmethod(lambda *args: RequestCriteria(PredicateCondition(lambda item: item.itemTypeID in args)))
    ITEM_TYPES_NAMES = staticmethod(lambda *args: RequestCriteria(PredicateCondition(lambda item: item.itemTypeName in args)))
    IN_CD_LIST = staticmethod(lambda itemsList: RequestCriteria(PredicateCondition(lambda item: item.intCD in itemsList)))
    INVENTORY_OR_UNLOCKED = RequestCriteria(InventoryPredicateCondition(lambda item: item.inventoryCount > 0 or item.isUnlocked and not item.isInitiallyUnlocked))
    DISCOUNT_BUY = RequestCriteria(PredicateCondition(lambda item: item.buyPrices.itemPrice.isActionPrice() and not item.isRestoreAvailable()))
    DISCOUNT_SELL = RequestCriteria(PredicateCondition(lambda item: not item.isRented and item.sellPrices.itemPrice.isActionPrice()))
    IN_OWNERSHIP = RequestCriteria(PredicateCondition(lambda item: item.inventoryCount > 0 and not item.isRented))
    TYPE_CRITERIA = staticmethod(lambda itemsTypeID, condition: RequestCriteria(PredicateCondition(lambda item: condition(item) if item.itemTypeID in itemsTypeID else True)))

    class VEHICLE(object):
        ACTIVE_IN_NATION_GROUP = RequestCriteria(PredicateCondition(lambda item: item.activeInNationGroup))
        ACTIVE_OR_MAIN_IN_NATION_GROUP = RequestCriteria(PredicateCondition(lambda item: item.activeInNationGroup if item.isInInventory else isMainInNationGroupSafe(item.intCD)))
        FAVORITE = RequestCriteria(PredicateCondition(lambda item: item.isFavorite))
        PREMIUM = RequestCriteria(PredicateCondition(lambda item: item.isPremium))
        READY = RequestCriteria(PredicateCondition(lambda item: item.isReadyToFight))
        OBSERVER = RequestCriteria(PredicateCondition(lambda item: item.isObserver))
        EARN_CRYSTALS = RequestCriteria(PredicateCondition(lambda item: item.isEarnCrystals))
        FREE_XP_RESERVE = RequestCriteria(PredicateCondition(lambda item: item.isFreeXpReserve))
        LOCKED = RequestCriteria(PredicateCondition(lambda item: item.isLocked))
        CLASSES = staticmethod(lambda types=constants.VEHICLE_CLASSES: RequestCriteria(PredicateCondition(lambda item: item.type in types)))
        LEVELS = staticmethod(lambda levels=frozenset(range(1, constants.MAX_VEHICLE_LEVEL + 1)): RequestCriteria(PredicateCondition(lambda item: item.level in levels)))
        ROLES = staticmethod(lambda roles=frozenset(constants.ROLE_LABEL_TO_TYPE): RequestCriteria(PredicateCondition(lambda item: item.roleLabel in roles)))
        LEVEL = staticmethod(lambda level=1: RequestCriteria(PredicateCondition(lambda item: item.level == level)))
        SPECIFIC_BY_CD = staticmethod(lambda typeCompDescrs: RequestCriteria(PredicateCondition(lambda item: item.intCD in typeCompDescrs)))
        SPECIFIC_BY_NAME = staticmethod(lambda typeNames: RequestCriteria(PredicateCondition(lambda item: item.name in typeNames)))
        SPECIFIC_BY_INV_ID = staticmethod(lambda invIDs: RequestCriteria(PredicateCondition(lambda item: item.invID in invIDs)))
        SUITABLE = staticmethod(lambda vehsItems, itemTypeIDs=None: VehsSuitableCriteria(vehsItems, itemTypeIDs))
        SUITABLE_FOR_MULTI_NATION = staticmethod(lambda vehsItems, itemTypeIDs=None: VehsMultiNationSuitableCriteria(vehsItems, itemTypeIDs))
        RENT = RequestCriteria(PredicateCondition(lambda item: item.isRented))
        TELECOM = RequestCriteria(PredicateCondition(lambda item: item.isTelecom))
        ACTIVE_RENT = RequestCriteria(InventoryPredicateCondition(lambda item: item.isRented and not item.rentalIsOver))
        EXPIRED_RENT = RequestCriteria(PredicateCondition(lambda item: item.isRented and item.rentalIsOver))
        IS_OUTFIT_LOCKED = RequestCriteria(PredicateCondition(lambda item: item.isOutfitLocked))
        IS_STORAGE_HIDDEN = RequestCriteria(PredicateCondition(lambda item: item.isStorageHidden))
        EXPIRED_IGR_RENT = RequestCriteria(PredicateCondition(lambda item: item.isRented and item.rentalIsOver and item.isPremiumIGR))
        RENT_PROMOTION = RequestCriteria(PredicateCondition(lambda item: item.isRentPromotion))
        EXTERNAL_RENT = RequestCriteria(PredicateCondition(lambda item: item.isExternalRent))
        WOT_PLUS_VEHICLE = RequestCriteria(PredicateCondition(lambda item: item.isWotPlus))
        TELECOM_RENT = RequestCriteria(PredicateCondition(lambda item: item.isTelecomRent))
        SEASON_RENT = RequestCriteria(PredicateCondition(lambda item: item.isSeasonRent))
        DISABLED_IN_PREM_IGR = RequestCriteria(PredicateCondition(lambda item: item.isDisabledInPremIGR))
        IS_PREMIUM_IGR = RequestCriteria(PredicateCondition(lambda item: item.isPremiumIGR))
        ELITE = RequestCriteria(PredicateCondition(lambda item: item.isElite))
        IS_BOT = RequestCriteria(PredicateCondition(lambda item: item.name.endswith('_bot')))
        IS_CREW_LOCKED = RequestCriteria(PredicateCondition(lambda item: item.isCrewLocked))
        IS_CREW_HIDDEN = RequestCriteria(PredicateCondition(lambda item: item.isCrewHidden))
        FULLY_ELITE = RequestCriteria(PredicateCondition(lambda item: item.isFullyElite))
        EVENT = RequestCriteria(PredicateCondition(lambda item: item.isEvent))
        EVENT_BATTLE = RequestCriteria(PredicateCondition(lambda item: item.isOnlyForEventBattles))
        EPIC_BATTLE = RequestCriteria(PredicateCondition(lambda item: item.isOnlyForEpicBattles))
        BATTLE_ROYALE = RequestCriteria(PredicateCondition(lambda item: item.isOnlyForBattleRoyaleBattles))
        MAPS_TRAINING = RequestCriteria(PredicateCondition(lambda item: item.isOnlyForMapsTrainingBattles))
        CLAN_WARS = RequestCriteria(PredicateCondition(lambda item: item.isOnlyForClanWarsBattles))
        COMP7 = RequestCriteria(PredicateCondition(lambda item: item.isOnlyForComp7Battles))
        MODE_HIDDEN = RequestCriteria(PredicateCondition(lambda item: item.isModeHidden))
        HAS_XP_FACTOR = RequestCriteria(PredicateCondition(lambda item: item.dailyXPFactor != -1))
        IS_RESTORE_POSSIBLE = RequestCriteria(PredicateCondition(lambda item: item.isRestorePossible()))
        CAN_TRADE_IN = RequestCriteria(PredicateCondition(lambda item: item.canTradeIn))
        CAN_TRADE_OFF = RequestCriteria(PredicateCondition(lambda item: item.canTradeOff))
        CAN_SELL = RequestCriteria(PredicateCondition(lambda item: item.canSell))
        CAN_NOT_BE_SOLD = RequestCriteria(PredicateCondition(lambda item: item.canNotBeSold))
        IS_IN_BATTLE = RequestCriteria(PredicateCondition(lambda item: item.isInBattle))
        SECRET = RequestCriteria(PredicateCondition(lambda item: item.isSecret))
        FORBIDDEN_VEHICLE_TO_BATTLE = RequestCriteria(PredicateCondition(lambda item: item.isForbiddenToBattle()))
        NAME_VEHICLE = staticmethod(lambda nameVehicle: RequestCriteria(PredicateCondition(lambda item: nameVehicle in item.searchableUserName)))
        NAME_VEHICLE_WITH_SHORT = staticmethod(lambda nameVehicle: RequestCriteria(PredicateCondition(lambda item: nameVehicle in item.searchableShortUserName or nameVehicle in item.searchableUserName)))
        DISCOUNT_RENT_OR_BUY = RequestCriteria(PredicateCondition(lambda item: (item.buyPrices.itemPrice.isActionPrice() or item.getRentPackageActionPrc() != 0) and not item.isRestoreAvailable()))
        HAS_TAGS = staticmethod(lambda tags: RequestCriteria(PredicateCondition(lambda item: item.tags.issuperset(tags))))
        HAS_ANY_TAG = staticmethod(lambda tags: RequestCriteria(PredicateCondition(lambda item: bool(item.tags & tags))))
        HAS_NO_TAG = staticmethod(lambda tags: RequestCriteria(PredicateCondition(lambda item: not bool(item.tags & tags))))
        FOR_ITEM = staticmethod(lambda style: RequestCriteria(PredicateCondition(style.mayInstall)))
        HAS_ROLE = staticmethod(lambda roleName: RequestCriteria(PredicateCondition(lambda item: roleName in {roles[0] for roles in item.descriptor.type.crewRoles})))
        HAS_ROLES = staticmethod(lambda tankmanRoles: RequestCriteria(PredicateCondition(lambda item: any((roles[0] in tankmanRoles for roles in item.descriptor.type.crewRoles)))))
        CAN_INSTALL_C11N = staticmethod(lambda itemTypeID, criteria=RequestCriteria(), items=None: VehicleCanInstallC11nCriteria(itemTypeID, criteria, items))

    class TANKMAN(object):
        IN_TANK = RequestCriteria(PredicateCondition(lambda item: item.isInTank))
        ROLES = staticmethod(lambda roles=tankmen.ROLES: RequestCriteria(PredicateCondition(lambda item: item.descriptor.role in roles)))
        TANKMAN_HAS_ROLE = staticmethod(lambda role: RequestCriteria(PredicateCondition(lambda item: tankmen.tankmenGroupHasRole(item.descriptor.nationID, item.descriptor.gid, item.descriptor.isPremium, role))))
        NATIVE_TANKS = staticmethod(lambda vehiclesList=[]: RequestCriteria(PredicateCondition(lambda item: item.vehicleNativeDescr.type.compactDescr in vehiclesList)))
        SPECIFIC_BY_NAME = staticmethod(lambda name: RequestCriteria(PredicateCondition(lambda item: item.isSearchableByName(name))))
        SPECIFIC_BY_NAME_OR_SKIN = staticmethod(lambda name: RequestCriteria(PredicateCondition(lambda item: item.isSearchableByName(name) or item.isSearchableBySkinName(name))))
        VEHICLE_BATTLE_ROYALE = RequestCriteria(PredicateCondition(lambda item: False if not item.vehicleDescr else checkForTags(item.vehicleDescr.type.tags, VEHICLE_TAGS.BATTLE_ROYALE)))
        VEHICLE_EVENT_BATTLES = RequestCriteria(PredicateCondition(lambda item: False if not item.vehicleDescr else checkForTags(item.vehicleDescr.type.tags, VEHICLE_TAGS.EVENT)))
        VEHICLE_HIDDEN_IN_HANGAR = RequestCriteria(PredicateCondition(lambda item: False if not item.vehicleDescr else checkForTags(item.vehicleDescr.type.tags, VEHICLE_TAGS.MODE_HIDDEN)))
        VEHICLE_NATIVE_TYPE = staticmethod(lambda vehicleNativeType: RequestCriteria(PredicateCondition(lambda item: item.vehicleNativeType == vehicleNativeType)))
        VEHICLE_NATIVE_TYPES = staticmethod(lambda vehicleNativeTypes: RequestCriteria(PredicateCondition(lambda item: item.vehicleNativeType in vehicleNativeTypes)))
        VEHICLE_NATIVE_LEVELS = staticmethod(lambda levels: RequestCriteria(PredicateCondition(lambda item: item.vehicleNativeDescr.level in levels)))
        NATION = staticmethod(lambda nationNames: RequestCriteria(PredicateCondition(lambda item: nations.NAMES[item.nationID] in nationNames)))
        IS_LOCK_CREW = staticmethod(lambda isLocked=False: RequestCriteria(PredicateCondition(lambda item: item.isLockedByVehicle() is isLocked)))
        IS_POST_PROGRESSION_AVAILABLE = RequestCriteria(PredicateCondition(lambda item: item.descriptor.isMaxSkillXp()))
        IS_LOW_EFFICIENCY = RequestCriteria(PredicateCondition(lambda item: not item.isMaxSkillEfficiency))
        DISMISSED = RequestCriteria(PredicateCondition(lambda item: item.isDismissed))
        ACTIVE = ~DISMISSED

    class RECRUIT(object):
        ROLES = staticmethod(lambda roles=tankmen.ROLES: RequestCriteria(PredicateCondition(lambda item: any((role in roles for role in item.getRoles())) if item.getRoles() else True)))
        NATION = staticmethod(lambda _nations=nations.NAMES: RequestCriteria(PredicateCondition(lambda item: any((nation in _nations for nation in item.getNations())))))
        SPECIFIC_BY_NAME = staticmethod(lambda name: RequestCriteria(PredicateCondition(lambda item: name.lower() in unicode(item.getFullUserName()).lower())))

    class CREW_ITEM(object):
        IN_ACCOUNT = RequestCriteria(PredicateCondition(lambda item: item.inAccount()))
        BOOK_RARITIES = staticmethod(lambda rarityTypes: RequestCriteria(PredicateCondition(lambda item: item.getBookType() in rarityTypes)))
        ID = staticmethod(lambda bookId: RequestCriteria(PredicateCondition(lambda item: item.getID() == bookId)))
        NATIONS = staticmethod(lambda nationIDs=nations.NAMES: RequestCriteria(PredicateCondition(lambda item: item.nationID in nationIDs or item.getNationID() == nations.NONE_INDEX)))

    class BOOSTER(object):
        ENABLED = RequestCriteria(PredicateCondition(lambda item: item.enabled))
        IN_ACCOUNT = RequestCriteria(InventoryPredicateCondition(lambda item: item.count > 0))
        ACTIVE = RequestCriteria(PredicateCondition(lambda item: item.finishTime is not None and item.state == GOODIE_STATE.ACTIVE))
        IS_READY_TO_ACTIVATE = RequestCriteria(PredicateCondition(lambda item: item.isReadyToActivate))
        BOOSTER_TYPES = staticmethod(lambda boosterTypes: RequestCriteria(PredicateCondition(lambda item: item.boosterType in boosterTypes)))
        BOOSTER_CATEGORIES = staticmethod(lambda boosterCategories: RequestCriteria(PredicateCondition(lambda item: item.category in boosterCategories)))
        IN_BOOSTER_ID_LIST = staticmethod(lambda boostersList: RequestCriteria(PredicateCondition(lambda item: item.boosterID in boostersList)))
        QUALITY = staticmethod(lambda qualityValues: RequestCriteria(PredicateCondition(lambda item: item.quality in qualityValues)))
        LIMITED = RequestCriteria(PredicateCondition(lambda item: item.isExpirable))

    class DEMOUNT_KIT(object):
        IS_ENABLED = RequestCriteria(PredicateCondition(lambda item: item.enabled))
        IN_ACCOUNT = RequestCriteria(InventoryPredicateCondition(lambda item: item.count > 0))

    class RECERTIFICATION_FORM(object):
        IS_ENABLED = RequestCriteria(PredicateCondition(lambda item: item.enabled))
        IN_ACCOUNT = RequestCriteria(InventoryPredicateCondition(lambda item: item.count > 0))

    class MENTORING_LICENSE(object):
        IS_ENABLED = RequestCriteria(PredicateCondition(lambda item: item.enabled))
        IN_ACCOUNT = RequestCriteria(InventoryPredicateCondition(lambda item: item.count > 0))

    class EQUIPMENT(object):
        BUILTIN = staticmethod(RequestCriteria(PredicateCondition(lambda item: item.isBuiltIn)))
        TAGS = staticmethod(lambda included, excluded=None: RequestCriteria(PredicateCondition(lambda item: item.tags.issuperset(included) and (not excluded or item.tags.isdisjoint(excluded)))))

    class BATTLE_BOOSTER(object):
        ALL = RequestCriteria(PredicateCondition(lambda item: item.itemTypeID == GUI_ITEM_TYPE.BATTLE_BOOSTER))
        CREW_EFFECT = RequestCriteria(PredicateCondition(lambda item: item.isCrewBooster()))
        OPTIONAL_DEVICE_EFFECT = RequestCriteria(PredicateCondition(lambda item: not item.isCrewBooster()))

    class SHELL(object):
        TYPE = staticmethod(lambda typesList: RequestCriteria(PredicateCondition(lambda item: item.type in typesList)))

    class ARTEFACT(object):
        DESCRIPTOR_NAME = staticmethod(lambda descriptorName: RequestCriteria(PredicateCondition(lambda item: item.name == descriptorName)))

    class OPTIONAL_DEVICE(object):
        SIMPLE = RequestCriteria(PredicateCondition(lambda item: item.isRegular))
        DELUXE = RequestCriteria(PredicateCondition(lambda item: item.isDeluxe))
        TROPHY = RequestCriteria(PredicateCondition(lambda item: item.isTrophy))
        MODERNIZED = RequestCriteria(PredicateCondition(lambda item: item.isModernized))
        HAS_ANY_FROM_CATEGORIES = staticmethod(lambda categories: RequestCriteria(PredicateCondition(lambda item: not item.descriptor.categories.isdisjoint(categories))))
        HAS_ANY_FROM_TAGS = staticmethod(lambda tags: RequestCriteria(PredicateCondition(lambda item: not item.descriptor.tags.isdisjoint(tags))))
        HAS_ANY_BY_ARCHETYPE = staticmethod(lambda archetype: RequestCriteria(PredicateCondition(lambda item: item.descriptor.archetype == archetype)))
        IS_COMPATIBLE_WITH_VEHICLE = staticmethod(lambda vehicle: RequestCriteria(PredicateCondition(lambda item: vehicle is not None and item.descriptor.checkCompatibilityWithVehicle(vehicle.descriptor)[0] is not False)))

    class BADGE(object):
        SELECTED = RequestCriteria(PredicateCondition(lambda item: item.isSelected))
        PREFIX_LAYOUT = RequestCriteria(PredicateCondition(lambda item: item.isPrefixLayout()))
        ACHIEVED = RequestCriteria(PredicateCondition(lambda item: item.isAchieved))

    class CUSTOMIZATION(object):
        SUMMER = RequestCriteria(PredicateCondition(lambda item: item.isSummer()))
        WINTER = RequestCriteria(PredicateCondition(lambda item: item.isWinter()))
        DESERT = RequestCriteria(PredicateCondition(lambda item: item.isDesert()))
        ALL_SEASON = RequestCriteria(PredicateCondition(lambda item: item.isAllSeason()))
        SEASON = staticmethod(lambda season: RequestCriteria(PredicateCondition(lambda item: item.season & season)))
        HISTORICAL = RequestCriteria(PredicateCondition(lambda item: item.customizationDisplayType() == CustomizationDisplayType.HISTORICAL))
        NON_HISTORICAL = RequestCriteria(PredicateCondition(lambda item: item.customizationDisplayType() == CustomizationDisplayType.NON_HISTORICAL))
        FANTASTICAL = RequestCriteria(PredicateCondition(lambda item: item.customizationDisplayType() == CustomizationDisplayType.FANTASTICAL))
        FOR_VEHICLE = staticmethod(lambda vehicle: RequestCriteria(PredicateCondition(lambda item: item.mayInstall(vehicle))))
        UNLOCKED_BY = staticmethod(lambda token: RequestCriteria(PredicateCondition(lambda item: item.requiredToken == token)))
        IS_UNLOCKED = staticmethod(lambda progress: RequestCriteria(PredicateCondition(lambda item: not item.requiredToken or item.requiredToken and progress.getTokenCount(item.requiredToken) > 0)))
        PRICE_GROUP = staticmethod(lambda priceGroup: RequestCriteria(PredicateCondition(lambda item: item.priceGroup == priceGroup)))
        PRICE_GROUP_TAG = staticmethod(lambda tag: RequestCriteria(PredicateCondition(lambda item: tag in item.priceGroupTags)))
        FREE_OR_IN_INVENTORY = RequestCriteria(PredicateCondition(lambda item: item.isInInventory or item.getBuyPrice() == ITEM_PRICE_EMPTY))
        ONLY_IN_GROUP = staticmethod(lambda group: RequestCriteria(PredicateCondition(lambda item: item.groupUserName == group)))
        DISCLOSABLE = staticmethod(lambda vehicle: RequestCriteria(PredicateCondition(lambda item: item.fullInventoryCount(vehicle.intCD) or not item.isHidden)))
        IS_INSTALLED_ON_VEHICLE = staticmethod(lambda vehicle: RequestCriteria(PredicateCondition(lambda item: item.installedCount(vehicle.intCD) > 0)))
        HAS_TAGS = staticmethod(lambda tags: RequestCriteria(PredicateCondition(lambda item: item.tags.issuperset(tags))))
        FULL_INVENTORY = RequestCriteria(PredicateCondition(lambda item: item.fullInventoryCount() > 0))
        ON_ACCOUNT = RequestCriteria(PredicateCondition(lambda item: item.fullCount() > 0))

    class CREW_SKINS(object):
        NATIONS = staticmethod(lambda nationNames: RequestCriteria(PredicateCondition(lambda item: item.getNation() in nationNames or item.getNation() is None)))


class RESEARCH_CRITERIA(object):
    VEHICLE_TO_UNLOCK = ~REQ_CRITERIA.SECRET | ~REQ_CRITERIA.HIDDEN | ~REQ_CRITERIA.VEHICLE.PREMIUM | ~REQ_CRITERIA.VEHICLE.IS_PREMIUM_IGR | ~REQ_CRITERIA.VEHICLE.MAPS_TRAINING | ~REQ_CRITERIA.VEHICLE.HAS_ANY_TAG(constants.BATTLE_MODE_VEHICLE_TAGS) | ~REQ_CRITERIA.VEHICLE.BATTLE_ROYALE | ~REQ_CRITERIA.VEHICLE.EVENT_BATTLE


class ItemsRequester(IItemsRequester):
    itemsFactory = dependency.descriptor(IGuiItemsFactory)
    __vehPostProgressionCtrl = dependency.descriptor(IVehiclePostProgressionController)
    _AccountItem = namedtuple('_AccountItem', ['dossier',
     'clanInfo',
     'seasons',
     'ranked',
     'dogTag',
     'battleRoyaleStats',
     'wtr',
     'layout',
     'layoutState',
     'serviceRecordCustomization'])

    def __init__(self, inventory, stats, dossiers, goodies, shop, recycleBin, vehicleRotation, ranked, battleRoyale, badges, epicMetaGame, tokens, festivityRequester, blueprints=None, sessionStatsRequester=None, anonymizerRequester=None, battlePassRequester=None, giftSystemRequester=None, gameRestrictionsRequester=None, achievements20Requester=None, petSystemRequester=None, challengesRequester=None):
        self.__inventory = inventory
        self.__stats = stats
        self.__dossiers = dossiers
        self.__goodies = goodies
        self.__shop = shop
        self.__vehicleRotation = vehicleRotation
        self.__recycleBin = recycleBin
        self.__ranked = ranked
        self.__battleRoyale = battleRoyale
        self.__badges = badges
        self.__epicMetaGame = epicMetaGame
        self.__blueprints = blueprints
        self.__festivity = festivityRequester
        self.__tokens = tokens
        self.__sessionStats = sessionStatsRequester
        self.__anonymizer = anonymizerRequester
        self.__battlePass = battlePassRequester
        self.__giftSystem = giftSystemRequester
        self.__gameRestrictions = gameRestrictionsRequester
        self.__achievements20 = achievements20Requester
        self.__petSystem = petSystemRequester
        self.__challenges = challengesRequester
        self.__itemsCache = defaultdict(dict)
        self.__brokenSyncAlreadyLoggedTypes = set()
        self.__fittingItemRequesters = {self.__inventory,
         self.__stats,
         self.__shop,
         self.__vehicleRotation,
         self.__recycleBin}
        self.__vehCustomStateCache = defaultdict(dict)
        self.__tankmenStatsCache = TankmenStatsCache()
        self._invTmenRO = None
        return

    @property
    def inventory(self):
        return self.__inventory

    @property
    def stats(self):
        return self.__stats

    @property
    def dossiers(self):
        return self.__dossiers

    @property
    def goodies(self):
        return self.__goodies

    @property
    def shop(self):
        return self.__shop

    @property
    def recycleBin(self):
        return self.__recycleBin

    @property
    def vehicleRotation(self):
        return self.__vehicleRotation

    @property
    def ranked(self):
        return self.__ranked

    @property
    def battleRoyale(self):
        return self.__battleRoyale

    @property
    def badges(self):
        return self.__badges

    @property
    def epicMetaGame(self):
        return self.__epicMetaGame

    @property
    def blueprints(self):
        return self.__blueprints

    @property
    def festivity(self):
        return self.__festivity

    @property
    def tokens(self):
        return self.__tokens

    @property
    def sessionStats(self):
        return self.__sessionStats

    @property
    def anonymizer(self):
        return self.__anonymizer

    @property
    def battlePass(self):
        return self.__battlePass

    @property
    def giftSystem(self):
        return self.__giftSystem

    @property
    def gameRestrictions(self):
        return self.__gameRestrictions

    @property
    def achievements20(self):
        return self.__achievements20

    @property
    def petSystem(self):
        return self.__petSystem

    @property
    def challenges(self):
        return self.__challenges

    @property
    def tankmenStatsCache(self):
        return self.__tankmenStatsCache

    @wg_async
    def request(self, callback=None):
        from gui.Scaleform.Waiting import Waiting
        g_playerEvents.onLoadingMilestoneReached(Milestones.INVENTORY)
        Waiting.show('download/inventory')
        yield wg_await(self.__stats.request())
        yield wg_await(self.__inventory.request())
        yield wg_await(self.__vehicleRotation.request())
        Waiting.hide('download/inventory')
        g_playerEvents.onLoadingMilestoneReached(Milestones.SHOP)
        Waiting.show('download/shop')
        yield wg_await(self.__shop.request())
        Waiting.hide('download/shop')
        g_playerEvents.onLoadingMilestoneReached(Milestones.DOSSIER)
        Waiting.show('download/dossier')
        yield wg_await(self.__dossiers.request())
        yield wg_await(self.__sessionStats.request())
        Waiting.hide('download/dossier')
        g_playerEvents.onLoadingMilestoneReached(Milestones.DISCOUNTS)
        Waiting.show('download/discounts')
        yield wg_await(self.__goodies.request())
        Waiting.hide('download/discounts')
        g_playerEvents.onLoadingMilestoneReached(Milestones.RECYCLE_BIN)
        Waiting.show('download/recycleBin')
        yield wg_await(self.__recycleBin.request())
        Waiting.hide('download/recycleBin')
        g_playerEvents.onLoadingMilestoneReached(Milestones.PLAYER_DATA)
        Waiting.show('download/common')
        yield wg_await(self.__anonymizer.request())
        yield wg_await(self.__ranked.request())
        yield wg_await(self.__battleRoyale.request())
        yield wg_await(self.__badges.request())
        yield wg_await(self.epicMetaGame.request())
        yield wg_await(self.__blueprints.request())
        yield wg_await(self.__tokens.request())
        yield wg_await(self.__battlePass.request())
        yield wg_await(self.__festivity.request())
        yield wg_await(self.__giftSystem.request())
        yield wg_await(self.__gameRestrictions.request())
        yield wg_await(self.__achievements20.request())
        yield wg_await(self.__petSystem.request())
        yield wg_await(self.__challenges.request())
        Waiting.hide('download/common')
        self.__brokenSyncAlreadyLoggedTypes.clear()

    def isSynced(self):
        return self.__stats.isSynced() and self.__inventory.isSynced() and self.__recycleBin.isSynced() and self.__shop.isSynced() and self.__dossiers.isSynced() and self.__giftSystem.isSynced() and self.__goodies.isSynced() and self.__vehicleRotation.isSynced() and self.ranked.isSynced() and self.__anonymizer.isSynced() and self.epicMetaGame.isSynced() and self.__battleRoyale.isSynced() and self.__gameRestrictions.isSynced() and self.__blueprints.isSynced() if self.__blueprints is not None else False

    @adisp_async
    @adisp_process
    def requestUserDossier(self, databaseID, callback):
        dr = self.__dossiers.getUserDossierRequester(databaseID)
        userAccDossier = yield dr.getAccountDossier()
        clanInfo = yield dr.getClanInfo()
        seasons = yield dr.getRated7x7Seasons()
        ranked = yield dr.getRankedInfo()
        dogTag = yield dr.getDogTag()
        serviceRecordCustomization = yield dr.getServiceRecordCustomization()
        battleRoyaleStats = yield dr.getBattleRoyaleStats()
        wtr = yield dr.getWTR()
        layout = yield dr.getLayout()
        layoutState = yield dr.getLayoutState()
        container = self.__itemsCache[GUI_ITEM_TYPE.ACCOUNT_DOSSIER]
        container[databaseID] = self._AccountItem(userAccDossier, clanInfo, seasons, ranked, dogTag, battleRoyaleStats, wtr, layout, layoutState, serviceRecordCustomization)
        callback((userAccDossier, clanInfo, dr.isHidden))

    def unloadUserDossier(self, databaseID):
        container = self.__itemsCache[GUI_ITEM_TYPE.ACCOUNT_DOSSIER]
        if databaseID in container:
            del container[databaseID]
            self.__dossiers.closeUserDossier(databaseID)

    @adisp_async
    @adisp_process
    def requestUserVehicleDossier(self, databaseID, vehTypeCompDescr, callback):
        dr = self.__dossiers.getUserDossierRequester(databaseID)
        userVehDossier = yield dr.getVehicleDossier(vehTypeCompDescr)
        container = self.__itemsCache[GUI_ITEM_TYPE.VEHICLE_DOSSIER]
        container[databaseID, vehTypeCompDescr] = userVehDossier
        callback(userVehDossier)

    def clear(self):
        while self.__itemsCache:
            _, cache = self.__itemsCache.popitem()
            cache.clear()

        self.__vehCustomStateCache.clear()
        self.__inventory.clear()
        self.__shop.clear()
        self.__stats.clear()
        self.__dossiers.clear()
        self.__goodies.clear()
        self.__vehicleRotation.clear()
        self.__recycleBin.clear()
        self.__ranked.clear()
        self.__battleRoyale.clear()
        self.__badges.clear()
        self.__tokens.clear()
        self.epicMetaGame.clear()
        self.__blueprints.clear()
        self.__festivity.clear()
        self.__anonymizer.clear()
        self.__giftSystem.clear()
        self.__gameRestrictions.clear()
        self.__tankmenStatsCache.setNeedUpdate()
        self._invTmenRO = None
        return

    def onDisconnected(self):
        self.__tokens.onDisconnected()

    def fini(self):
        self.__fittingItemRequesters = {}

    def invalidateCache(self, diff=None):
        invalidate = defaultdict(set)
        if diff is None:
            LOG_DEBUG('Gui items cache full invalidation')
            for itemTypeID, cache in viewitems(self.__itemsCache):
                if itemTypeID not in (GUI_ITEM_TYPE.ACCOUNT_DOSSIER, GUI_ITEM_TYPE.VEHICLE_DOSSIER, GUI_ITEM_TYPE.BATTLE_ABILITY):
                    cache.clear()

            self.inventory.initC11nItemsNoveltyData()
        else:
            for invalidator in collectGuiItemsCacheInvalidators():
                invalidator(GuiItemsCacheInvalidatorParams(self.__inventory, invalidate, diff))

        for statName, data in iteritems(diff.get('stats', {})):
            if statName in ('unlocks', ('unlocks', '_r')):
                self._invalidateUnlocks(data, invalidate)
            if statName == 'eliteVehicles':
                invalidate[GUI_ITEM_TYPE.VEHICLE].update(data)
            if statName in ('vehTypeXP', 'vehTypeLocks'):
                invalidate[GUI_ITEM_TYPE.VEHICLE].update(iterVehiclesWithNationGroupInOrder(list(data)))
            if statName in (('multipliedXPVehs', '_r'), ('multipliedRankedBattlesVehs', '_r')):
                getter = vehicles.getVehicleTypeCompactDescr
                vehiclesDict = self.__inventory.getItems(GUI_ITEM_TYPE.VEHICLE)
                inventoryVehiclesCDs = []
                if vehiclesDict:
                    inventoryVehiclesCDs = [ getter(v['compDescr']) for v in itervalues(vehiclesDict) ]
                invalidate[GUI_ITEM_TYPE.VEHICLE].update(inventoryVehiclesCDs)
            if statName in ('oldVehInvIDs',):
                invalidate[GUI_ITEM_TYPE.VEHICLE].update(data)

        for cacheType, data in iteritems(diff.get('cache', {})):
            if cacheType == 'vehsLock':
                self.__tankmenStatsCache.setNeedUpdate()
                for itemID in data.keys():
                    vehData = self.__inventory.getVehicleData(getDiffID(itemID))
                    if vehData is not None:
                        invalidate[GUI_ITEM_TYPE.VEHICLE].add(vehData.descriptor.type.compactDescr)

        for cacheType, data in iteritems(diff.get('groupLocks', {})):
            if cacheType in ('isGroupLocked', 'groupBattles'):
                getter = vehicles.getVehicleTypeCompactDescr
                inventoryVehiclesCDs = [ getter(v['compDescr']) for v in itervalues(self.inventory.getItems(GUI_ITEM_TYPE.VEHICLE)) ]
                invalidate[GUI_ITEM_TYPE.VEHICLE].update(inventoryVehiclesCDs)

        for itemTypeID, itemsDiff in iteritems(diff.get('inventory', {})):
            if itemTypeID == GUI_ITEM_TYPE.VEHICLE:
                if 'compDescr' in itemsDiff:
                    for strCD in itervalues(itemsDiff['compDescr']):
                        if strCD is not None:
                            invalidate[itemTypeID].add(vehicles.getVehicleTypeCompactDescr(strCD))

                for data in itervalues(itemsDiff):
                    for itemID in data:
                        vehData = self.__inventory.getVehicleData(getDiffID(itemID))
                        if vehData is not None:
                            invalidate[itemTypeID].add(vehData.descriptor.type.compactDescr)
                            invalidate[GUI_ITEM_TYPE.TANKMAN].update(self.__getTankmenIDsForVehicle(vehData))

            if itemTypeID == GUI_ITEM_TYPE.TANKMAN:
                self.__tankmenStatsCache.setNeedUpdate()
                for data in itervalues(itemsDiff):
                    invalidate[itemTypeID].update(list(data))
                    for itemID in data.keys():
                        tmanInvID = getDiffID(itemID)
                        tmanData = self.__inventory.getTankmanData(tmanInvID)
                        if tmanData is not None and tmanData.vehicle != -1:
                            invalidate[GUI_ITEM_TYPE.VEHICLE].update(self.__getVehicleCDForTankman(tmanData))
                            invalidate[GUI_ITEM_TYPE.TANKMAN].update(self.__getTankmenIDsForTankman(tmanData))

            if itemTypeID == GUI_ITEM_TYPE.CREW_SKINS:
                for data in itervalues(itemsDiff):
                    invalidate[GUI_ITEM_TYPE.TANKMAN].update(list(data))

                if SkinInvData.ITEMS in itemsDiff:
                    skinsDiff = itemsDiff[SkinInvData.ITEMS]
                    skinCDs = [ makeIntCompactDescrByID('crewSkin', CrewSkinType.CREW_SKIN, v) for v in skinsDiff.keys() ]
                    invalidate[itemTypeID].update(skinCDs)
                if SkinInvData.OUTFITS in itemsDiff:
                    outfitDiff = itemsDiff[SkinInvData.OUTFITS]
                    for tmanInvID in outfitDiff.keys():
                        tmanData = self.__inventory.getTankmanData(tmanInvID)
                        if tmanData is not None and tmanData.vehicle != constants.VEHICLE_NO_INV_ID:
                            invalidate[GUI_ITEM_TYPE.VEHICLE].update(self.__getVehicleCDForTankman(tmanData))
                            invalidate[GUI_ITEM_TYPE.TANKMAN].update(self.__getTankmenIDsForTankman(tmanData))

            if itemTypeID == GUI_ITEM_TYPE.CREW_BOOKS:
                invalidate[itemTypeID].update(list(itemsDiff))
            if itemTypeID == GUI_ITEM_TYPE.SHELL:
                invalidate[itemTypeID].update(list(itemsDiff))
                vehicleItems = self.__inventory.getItems(GUI_ITEM_TYPE.VEHICLE)
                if vehicleItems:
                    for shellIntCD in itemsDiff:
                        for vehicle in viewvalues(vehicleItems):
                            shells = vehicle['shells']
                            for intCD, _, _ in LayoutIterator(shells):
                                if shellIntCD == intCD:
                                    vehicleIntCD = vehicles.getVehicleTypeCompactDescr(vehicle['compDescr'])
                                    invalidate[GUI_ITEM_TYPE.VEHICLE].add(vehicleIntCD)
                                    vehicleData = self.__inventory.getItemData(vehicleIntCD)
                                    if vehicleData is not None:
                                        gunIntCD = vehicleData.descriptor.gun.compactDescr
                                        invalidate[GUI_ITEM_TYPE.GUN].add(gunIntCD)

            if itemTypeID == GUI_ITEM_TYPE.CUSTOMIZATION:
                for vehicleIntCD, outfitsData in itemsDiff.get(CustomizationInvData.OUTFITS, {}).items():
                    invalidate[GUI_ITEM_TYPE.VEHICLE].add(vehicleIntCD)
                    for season in outfitsData or SeasonType.RANGE:
                        invalidate[GUI_ITEM_TYPE.OUTFIT].add((vehicleIntCD, season))

                storageKeys = (CustomizationInvData.ITEMS,
                 CustomizationInvData.NOVELTY_DATA,
                 CustomizationInvData.DRESSED,
                 CustomizationInvData.PROGRESSION,
                 CustomizationInvData.SERIAL_NUMBERS)
                for storageKey in storageKeys:
                    for cType, items in iteritems(itemsDiff.get(storageKey, {})):
                        for idx in items:
                            intCD = vehicles.makeIntCompactDescrByID('customizationItem', cType, getDiffID(idx))
                            invalidate[GUI_ITEM_TYPE.CUSTOMIZATION].add(intCD)

            invalidate[itemTypeID].update(list(itemsDiff))

        for itemType, itemsDiff in iteritems(diff.get('recycleBin', {})):
            deletedItems = itemsDiff.get('buffer', {})
            for itemID in deletedItems:
                if itemType == 'tankmen':
                    invalidate[GUI_ITEM_TYPE.TANKMAN].add(itemID * -1)
                invalidate[GUI_ITEM_TYPE.VEHICLE].add(itemID)

        if (BATTLE_PASS_PDATA_KEY, '_r') in diff or BATTLE_PASS_PDATA_KEY in diff:
            if (BATTLE_PASS_PDATA_KEY, '_r') in diff:
                invalidate[BATTLE_PASS_PDATA_KEY] = diff[BATTLE_PASS_PDATA_KEY, '_r']
            if BATTLE_PASS_PDATA_KEY in diff:
                synchronizeDicts(diff[BATTLE_PASS_PDATA_KEY], invalidate.setdefault(BATTLE_PASS_PDATA_KEY, {}))
        if 'goodies' in diff:
            vehicleDiscounts = self.__shop.getVehicleDiscountDescriptions()
            for goodieID in diff['goodies']:
                if goodieID in vehicleDiscounts:
                    vehicleDiscount = vehicleDiscounts[goodieID]
                    invalidate[GUI_ITEM_TYPE.VEHICLE].add(vehicleDiscount.target.targetValue)

        vehicleSelectedAbilities = list(diff.get('epicMetaGame', {}).get('selectedAbilities', {}))
        if vehicleSelectedAbilities:
            invalidate[GUI_ITEM_TYPE.VEHICLE].update(vehicleSelectedAbilities)
        existingIDs = list(self.__itemsCache[GUI_ITEM_TYPE.VEH_POST_PROGRESSION])
        invalidIDs = self.__vehPostProgressionCtrl.getInvalidProgressions(diff, existingIDs)
        if invalidIDs:
            invalidate[GUI_ITEM_TYPE.VEH_POST_PROGRESSION].update(invalidIDs)
            invalidate[GUI_ITEM_TYPE.VEHICLE].update(invalidIDs)
        if GUI_ITEM_TYPE.TANKMAN in invalidate:
            self._invTmenRO = None
        for itemTypeID, uniqueIDs in viewitems(invalidate):
            self._invalidateItems(itemTypeID, uniqueIDs)

        return invalidate

    def getVehicle(self, vehInvID):
        vehInvData = self.__inventory.getVehicleData(vehInvID)
        return self.__makeVehicle(vehInvData.descriptor.type.compactDescr, vehInvData) if vehInvData is not None else None

    def getStockVehicle(self, typeCompDescr):
        return self.itemsFactory.createVehicle(typeCompDescr=typeCompDescr) if getTypeOfCompactDescr(typeCompDescr) == GUI_ITEM_TYPE.VEHICLE else None

    def getVehicleCopy(self, vehicle):
        return self.itemsFactory.createVehicle(typeCompDescr=vehicle.intCD, strCompactDescr=vehicle.descriptor.makeCompactDescr(), inventoryID=vehicle.invID, proxy=self, extData=self.__inventory.getVehExtData(vehicle.intCD))

    def getVehicleCopyByCD(self, typeCompDescr):
        vehicle = self.getItemByCD(typeCompDescr)
        vehicleCopy = self.getVehicleCopy(vehicle)
        return vehicleCopy

    def getLayoutsVehicleCopy(self, vehicle, ignoreDisabledProgression=False):
        copyVehicle = self.getVehicleCopy(vehicle)
        copyVehicle.optDevices.setInstalled(*vehicle.optDevices.installed)
        copyVehicle.shells.setInstalled(*vehicle.shells.installed)
        copyVehicle.consumables.setInstalled(*vehicle.consumables.installed)
        copyVehicle.battleBoosters.setInstalled(*vehicle.battleBoosters.installed)
        copyVehicle.installPostProgression(vehicle.postProgression.getState(), ignoreDisabledProgression)
        copyVehicle.initCrew()
        copyVehicle.crew = vehicle.crew
        return copyVehicle

    def getTankman(self, tmanInvID):
        tankman = None
        tmanInvData = self.__inventory.getTankmanData(tmanInvID)
        if tmanInvData is not None:
            tankman = self.__makeTankman(tmanInvID, tmanInvData)
        else:
            duration = self.__shop.tankmenRestoreConfig.billableDuration
            tankmanData = self.__recycleBin.getTankman(tmanInvID, duration)
            if tankmanData is not None:
                tankman = self.__makeDismissedTankman(tmanInvID, tankmanData)
        return tankman

    def getCrewSkin(self, skinID):
        typeCompDescr = vehicles.makeIntCompactDescrByID(GUI_ITEM_TYPE_NAMES[GUI_ITEM_TYPE.CREW_SKINS], CrewSkinType.CREW_SKIN, skinID)
        return self.__makeSimpleItem(typeCompDescr)

    def getItems(self, itemTypeID=None, criteria=REQ_CRITERIA.EMPTY, nationID=None, onlyWithPrices=True, limit=None):
        result = ItemsCollection()
        playerIsAvatar = isPlayerAvatar()
        if not isinstance(itemTypeID, tuple):
            itemTypeID = (itemTypeID,)
        for typeID in itemTypeID:
            if typeID == GUI_ITEM_TYPE.VEHICLE and nationID is None and criteria.lookInInventory():
                vehGetter = self.getVehicle
                for vehInvID in self.inventory.getInvIDsIterator():
                    item = vehGetter(vehInvID)
                    if criteria(item):
                        result[item.intCD] = item
                    if limit is not None and len(result) >= limit:
                        return result

            itemGetter = self.getItemByCD
            protector = criteria.getIntCDProtector()
            if protector is not None and protector.isUnlinked():
                return result
            for intCD in vehicle_items_getter.getItemsIterator(self.__shop.getItemsData(), nationID=nationID, itemTypeID=typeID, onlyWithPrices=onlyWithPrices):
                if protector is not None and protector.isTriggered(intCD):
                    continue
                item = itemGetter(intCD, playerIsAvatar)
                if criteria(item):
                    result[intCD] = item
                if limit is not None and len(result) >= limit:
                    return result

        return result

    @wg_async
    def getItemsAsync(self, itemTypeID=None, criteria=REQ_CRITERIA.EMPTY, nationID=None, onlyWithPrices=True, callback=None):
        result = ItemsCollection()
        if not isinstance(itemTypeID, tuple):
            itemTypeID = (itemTypeID,)

        def asyncGetItems():
            for typeID in itemTypeID:
                itemGetter = self.getItemByCD
                protector = criteria.getIntCDProtector()
                if protector is not None and protector.isUnlinked():
                    callback(result)
                for intCD in vehicle_items_getter.getItemsIterator(self.__shop.getItemsData(), nationID, typeID, onlyWithPrices):
                    if BigWorld.player() is None:
                        return
                    if protector is not None and protector.isTriggered(intCD):
                        continue
                    item = itemGetter(intCD)
                    if criteria(item):
                        result[intCD] = item
                    yield item

            return

        yield wg_await(distributeLoopOverTicks(asyncGetItems(), minPerTick=10, maxPerTick=100, logID='getItemsAsync', tickLength=0.0))
        callback(result)

    def getTankmen(self, criteria=REQ_CRITERIA.TANKMAN.ACTIVE):
        result = self.getInventoryTankmen(criteria)
        result.update(self.getDismissedTankmen(criteria))
        return result

    def getInventoryTankmen(self, criteria=REQ_CRITERIA.TANKMAN.ACTIVE, limit=None):
        result = ItemsCollection()
        activeTankmenInvData = self.__inventory.getItemsData(GUI_ITEM_TYPE.TANKMAN)
        for invID, tankmanInvData in iteritems(activeTankmenInvData):
            item = self.__makeTankman(invID, tankmanInvData)
            if criteria(item):
                result[invID] = item
            if limit is not None and len(result) >= limit:
                return result

        return result

    def getInventoryTankmenRO(self):
        if self._invTmenRO is None:
            self._invTmenRO = self.getInventoryTankmen()
            LOG_DEBUG('Created new read-only all-inventory-tankmen dict')
        return self._invTmenRO

    def getDismissedTankmen(self, criteria=REQ_CRITERIA.TANKMAN.DISMISSED):
        result = ItemsCollection()
        duration = self.__shop.tankmenRestoreConfig.billableDuration
        dismissedTankmenData = self.__recycleBin.getTankmen(duration)
        for invID, tankmanData in viewitems(dismissedTankmenData):
            item = self.__makeDismissedTankman(invID, tankmanData)
            if criteria(item):
                result[invID] = item

        return result

    def removeUnsuitableTankmen(self, allTankmen, criteria=None):
        if criteria is None:
            return allTankmen
        else:
            result = []
            for tankman in allTankmen:
                vehicleDescr = tankman.vehicleDescr
                if vehicleDescr is not None:
                    currentVehicle = self.getItemByCD(vehicleDescr.type.compactDescr)
                    if not criteria(currentVehicle):
                        continue
                result.append(tankman)

            return result

    def tankmenInBarracksCount(self):
        tmen = self.getInventoryTankmenRO()
        return sum((1 for tmn in viewvalues(tmen) if not tmn.isInTank))

    def hasAnyTmanInBarracks(self):
        tmen = self.getInventoryTankmenRO()
        return any((not tman.isInTank for tman in viewvalues(tmen)))

    def freeTankmenBerthsCount(self):
        return self.stats.tankmenBerthsCount - self.tankmenInBarracksCount()

    def getVehicles(self, criteria=REQ_CRITERIA.EMPTY, limit=None):
        return self.getItems(GUI_ITEM_TYPE.VEHICLE, criteria=criteria, limit=limit)

    def getStyles(self, criteria=REQ_CRITERIA.EMPTY):
        return self.getItems(GUI_ITEM_TYPE.STYLE, criteria=criteria)

    def getBadges(self, criteria=REQ_CRITERIA.EMPTY):
        result = ItemsCollection()
        receivedBadges = self.getAccountDossier().getDossierDescr()[BADGES_BLOCK]
        for badgeID, badgeData in viewitems(self.__badges.available):
            item = self.__makeBadge(badgeID, badgeData=badgeData, receivedBadges=receivedBadges)
            if criteria(item):
                result[badgeID] = item

        return result

    def getReceivedBadges(self, onlySelected=False):
        result = ItemsCollection()
        receivedBadges = self.getAccountDossier().getDossierDescr()[BADGES_BLOCK]
        for badgeID in self.__badges.selected if onlySelected else receivedBadges:
            badge = self.__makeBadge(badgeID, receivedBadges=receivedBadges)
            if badge is None:
                continue
            result[badgeID] = badge

        return result

    def getBadgeByID(self, badgeID):
        return self.__makeBadge(badgeID)

    def getItemByCD(self, typeCompDescr, playerIsAvatar=None):
        return self.__makeVehicle(typeCompDescr, playerIsAvatar=playerIsAvatar) if getTypeOfCompactDescr(typeCompDescr) == GUI_ITEM_TYPE.VEHICLE else self.__makeSimpleItem(typeCompDescr, playerIsAvatar=playerIsAvatar)

    def getTypedItemsByCDs(self, itemType, itemCDs):
        if itemType == GUI_ITEM_TYPE.VEHICLE:
            return [ self.__makeVehicle(itemCD) for itemCD in itemCDs ]
        return self.__makeSimpleItemsByType(itemType, itemCDs)

    def getItem(self, itemTypeID, nationID, innationID):
        typeCompDescr = vehicles.makeIntCompactDescrByID(GUI_ITEM_TYPE_NAMES[itemTypeID], nationID, innationID)
        return self.__makeVehicle(typeCompDescr) if itemTypeID == GUI_ITEM_TYPE.VEHICLE else self.__makeSimpleItem(typeCompDescr)

    def getTankmanDossier(self, tmanInvID):
        tankman = self.getTankman(tmanInvID)
        tmanDossierDescr = self.__getTankmanDossierDescr(tmanInvID)
        currentVehicleItem = None
        if tankman.isInTank:
            extDossier = self.getVehicleDossier(tankman.vehicleDescr.type.compactDescr)
            currentVehicleItem = self.getItemByCD(tankman.vehicleDescr.type.compactDescr)
        else:
            extDossier = self.getAccountDossier()
        return self.itemsFactory.createTankmanDossier(tankman.descriptor, tmanDossierDescr, extDossier, currentVehicleItem=currentVehicleItem)

    def getVehicleDossier(self, vehTypeCompDescr, databaseID=None):
        if databaseID is None:
            return self.itemsFactory.createVehicleDossier(self.__getVehicleDossierDescr(vehTypeCompDescr), vehTypeCompDescr)
        container = self.__itemsCache[GUI_ITEM_TYPE.VEHICLE_DOSSIER]
        dossier = container.get((int(databaseID), vehTypeCompDescr))
        if dossier is None:
            LOG_WARNING('Vehicle dossier for this user is empty', vehTypeCompDescr, databaseID)
            return
        else:
            return self.itemsFactory.createVehicleDossier(dossier, vehTypeCompDescr, playerDBID=databaseID)

    def getVehicleDossiersIterator(self):
        for intCD, dossier in self.__dossiers.getVehDossiersIterator():
            yield (intCD, dossiers2.getVehicleDossierDescr(dossier))

    def getAccountDossier(self, databaseID=None):
        if databaseID is None:
            dossierDescr = self.__getAccountDossierDescr()
            return self.itemsFactory.createAccountDossier(dossierDescr)
        container = self.__itemsCache[GUI_ITEM_TYPE.ACCOUNT_DOSSIER]
        dossier = container.get(int(databaseID)).dossier
        if dossier is None:
            LOG_WARNING('Trying to get empty user dossier', databaseID)
            return
        else:
            return self.itemsFactory.createAccountDossier(dossier, databaseID)

    def getClanInfo(self, databaseID=None):
        if databaseID is None:
            return (self.__stats.clanDBID, self.__stats.clanInfo)
        container = self.__itemsCache[GUI_ITEM_TYPE.ACCOUNT_DOSSIER]
        clanInfo = container.get(int(databaseID)).clanInfo
        if clanInfo is None:
            LOG_WARNING('Trying to get empty user clan info', databaseID)
            return
        else:
            return clanInfo

    def getDogTag(self, databaseID=None):
        if databaseID is None:
            return
        container = self.__itemsCache[GUI_ITEM_TYPE.ACCOUNT_DOSSIER]
        dogTag = container.get(int(databaseID)).dogTag
        if dogTag is None:
            LOG_WARNING('Trying to get empty user dogTag', databaseID)
            return
        else:
            return dogTag

    def getServiceRecordCustomization(self, databaseID=None):
        if databaseID is None:
            return {}
        container = self.__itemsCache[GUI_ITEM_TYPE.ACCOUNT_DOSSIER]
        serviceRecordCustomization = container.get(int(databaseID)).serviceRecordCustomization
        if serviceRecordCustomization is None:
            LOG_WARNING('Trying to get empty user serviceRecordCustomization', databaseID)
            return {}
        else:
            return serviceRecordCustomization

    def getWTR(self, databaseID=None):
        if databaseID is None:
            return self.sessionStats.getAccountWtr()
        container = self.__itemsCache[GUI_ITEM_TYPE.ACCOUNT_DOSSIER]
        wtr = container.get(int(databaseID)).wtr
        if wtr is None:
            LOG_WARNING('Trying to get empty user wtr', databaseID)
            return
        else:
            return wtr

    def getLayout(self, databaseID=None):
        if databaseID is None:
            return self.achievements20.getLayout()
        container = self.__itemsCache[GUI_ITEM_TYPE.ACCOUNT_DOSSIER]
        layout = container.get(int(databaseID)).layout
        if layout is None:
            LOG_WARNING('Trying to get empty user layout', databaseID)
            return
        else:
            return layout

    def getLayoutState(self, databaseID=None):
        if databaseID is None:
            return self.achievements20.getLayoutState()
        container = self.__itemsCache[GUI_ITEM_TYPE.ACCOUNT_DOSSIER]
        layoutState = container.get(int(databaseID)).layoutState
        if layoutState is None:
            LOG_WARNING('Trying to get empty user layoutState', databaseID)
            return
        else:
            return layoutState

    def getBattleRoyaleStats(self, arenaType, databaseID=None, vehicleIntCD=None):
        if databaseID is None:
            stats = self.battleRoyale.getStats(arenaType)
        else:
            container = self.__itemsCache[GUI_ITEM_TYPE.ACCOUNT_DOSSIER]
            battleRoyaleStats = container.get(int(databaseID)).battleRoyaleStats
            if battleRoyaleStats is None:
                LOG_WARNING('Trying to get empty user battleRoyaleStats', databaseID)
                return {}
            stats = battleRoyaleStats.get(arenaType, {})
        return stats.get(vehicleIntCD, {}) if vehicleIntCD else stats

    def getVehPostProgression(self, vehIntCD, vehType=None):
        return self.__makeItem(GUI_ITEM_TYPE.VEH_POST_PROGRESSION, uid=vehIntCD, vehIntCD=vehIntCD, state=self.__inventory.getVehPostProgression(vehIntCD), vehType=vehType)

    def getPreviousItem(self, itemTypeID, invDataIdx):
        itemData = self.__inventory.getPreviousItem(itemTypeID, invDataIdx)
        return self.__makeItem(itemTypeID, invDataIdx, strCompactDescr=itemData.compDescr, inventoryID=itemData.invID, proxy=self)

    def doesVehicleExist(self, intCD):
        itemTypeID, nationID, innationID = vehicles.parseIntCompactDescr(intCD)
        return innationID in vehicles.g_list.getList(nationID)

    def _invalidateItems(self, itemTypeID, uniqueIDs):
        cache = self.__itemsCache[itemTypeID]
        for uid in uniqueIDs:
            invRes = self.__inventory.invalidateItem(itemTypeID, uid)
            if uid in cache:
                LOG_DEBUG('Item marked as invalid', uid, cache[uid], invRes)
                self.__deleteItemFromCache(cache, uid, itemTypeID)
            LOG_DEBUG('No cached item', uid, invRes)

    def _invalidateUnlocks(self, unlocked, result):
        vehInCache = self.__itemsCache[GUI_ITEM_TYPE.VEHICLE]
        for itemCD in unlocked:
            itemTypeID = getTypeOfCompactDescr(itemCD)
            if itemTypeID == GUI_ITEM_TYPE.VEHICLE:
                result[itemTypeID].add(itemCD)
                if itemCD in vehInCache:
                    self._invalidateUnlocks(vehInCache[itemCD].getAutoUnlockedItems(), result)
            if itemTypeID in GUI_ITEM_TYPE.VEHICLE_MODULES:
                result[itemTypeID].add(itemCD)
            if itemTypeID != GUI_ITEM_TYPE.FUEL_TANK:
                LOG_WARNING('Item is not vehicle or module', itemTypeID)

    def __deleteItemFromCache(self, cache, uid, itemTypeID):
        if itemTypeID == GUI_ITEM_TYPE.VEHICLE:
            item = cache[uid]
            if item.isCustomStateSet():
                self.__vehCustomStateCache[uid] = item.getCustomState()
            elif uid in self.__vehCustomStateCache:
                del self.__vehCustomStateCache[uid]
        del cache[uid]

    def __getAccountDossierDescr(self):
        return dossiers2.getAccountDossierDescr(self.__stats.accountDossier)

    def __getTankmanDossierDescr(self, tmanInvID):
        tmanData = self.__inventory.getTankmanData(tmanInvID)
        return dossiers2.getTankmanDossierDescr(tmanData.descriptor.dossierCompactDescr) if tmanData is not None else dossiers2.getTankmanDossierDescr()

    def __getVehicleDossierDescr(self, vehTypeCompDescr):
        return dossiers2.getVehicleDossierDescr(self.__dossiers.getVehicleDossier(vehTypeCompDescr))

    def __makeItem(self, itemTypeIdx, uid, playerIsAvatar=None, *args, **kwargs):
        container = self.__itemsCache[itemTypeIdx]
        if uid in container:
            return container[uid]
        else:
            isAvatar = playerIsAvatar if playerIsAvatar is not None else isPlayerAvatar()
            if not isAvatar:
                self.__checkFittingItemsSync(itemTypeIdx)
            item = self.itemsFactory.createGuiItem(itemTypeIdx, *args, **kwargs)
            if item is not None:
                container[uid] = item
                self.__restoreItemCustomState(itemTypeIdx, uid, item)
            return item

    def __restoreItemCustomState(self, itemTypeIdx, uid, item):
        if itemTypeIdx == GUI_ITEM_TYPE.VEHICLE:
            prevItem = self.__vehCustomStateCache.get(uid, None)
            if prevItem:
                item.setCustomState(prevItem)
                del self.__vehCustomStateCache[uid]
        return

    def __makeVehicle(self, typeCompDescr, vehInvData=None, playerIsAvatar=None):
        container = self.__itemsCache[GUI_ITEM_TYPE.VEHICLE]
        if typeCompDescr in container:
            return container[typeCompDescr]
        else:
            vehInvData = vehInvData or self.__inventory.getItemData(typeCompDescr)
            vehExtData = self.__inventory.getVehExtData(typeCompDescr)
            return self.__makeItem(GUI_ITEM_TYPE.VEHICLE, typeCompDescr, strCompactDescr=vehInvData.compDescr, inventoryID=vehInvData.invID, typeCompDescr=typeCompDescr, proxy=self, extData=vehExtData, playerIsAvatar=playerIsAvatar) if vehInvData is not None else self.__makeItem(GUI_ITEM_TYPE.VEHICLE, typeCompDescr, typeCompDescr=typeCompDescr, proxy=self, extData=vehExtData, playerIsAvatar=playerIsAvatar)

    def __makeTankman(self, tmanInvID, tmanInvData=None):
        tmanInvData = tmanInvData or self.__inventory.getTankmanData(tmanInvID)
        if tmanInvData is not None:
            vehicle = None
            if tmanInvData.vehicle > 0:
                vehicle = self.getVehicle(tmanInvData.vehicle)
            return self.__makeItem(GUI_ITEM_TYPE.TANKMAN, tmanInvID, strCompactDescr=tmanInvData.compDescr, inventoryID=tmanInvID, vehicle=vehicle, proxy=self)
        else:
            return

    def __makeDismissedTankman(self, tmanID, tmanData):
        strCD, dismissedAt = tmanData
        return self.__makeItem(GUI_ITEM_TYPE.TANKMAN, tmanID, strCompactDescr=strCD, inventoryID=tmanID, proxy=self, dismissedAt=dismissedAt)

    def __makeSimpleItem(self, typeCompDescr, playerIsAvatar=None):
        return self.__makeItem(getTypeOfCompactDescr(typeCompDescr), typeCompDescr, intCompactDescr=typeCompDescr, proxy=self, playerIsAvatar=playerIsAvatar)

    def __makeSimpleItemsByType(self, itemType, typeCompDescrs):
        if not isPlayerAvatar():
            self.__checkFittingItemsSync(itemType)
        items = []
        compDescrs = []
        container = self.__itemsCache[itemType]
        for compDescr in typeCompDescrs:
            if compDescr in container:
                items.append(container[compDescr])
            compDescrs.append(compDescr)

        createdItems = self.itemsFactory.createGuiItemsOfSameType(itemType, compDescrs, proxy=self)
        container.update(zip(compDescrs, createdItems))
        items.extend(createdItems)
        return items

    def __makeBadge(self, badgeID, badgeData=None, receivedBadges=None):
        if badgeData is None:
            badgeData = self.__badges.available.get(badgeID)
        if badgeData is None:
            _logger.warning('Can not find config for badge by ID = %s', badgeID)
            return
        else:
            return self.itemsFactory.createBadge(badgeData, proxy=self, receivedBadges=receivedBadges)

    def __getTankmenIDsForVehicle(self, vehData):
        vehTmanIDs = set()
        for tmanInvID in vehData.crew:
            if tmanInvID is not None:
                vehTmanIDs.add(tmanInvID)

        return vehTmanIDs

    def __getTankmenIDsForTankman(self, tmanData):
        vehData = self.__inventory.getVehicleData(tmanData.vehicle)
        return self.__getTankmenIDsForVehicle(vehData) if vehData is not None else set()

    def __getVehicleCDForTankman(self, tmanData):
        vehData = self.__inventory.getVehicleData(tmanData.vehicle)
        return {vehData.descriptor.type.compactDescr} if vehData is not None else set()

    def __checkFittingItemsSync(self, itemTypeID):
        unsyncedList = [ r.__class__.__name__ for r in self.__fittingItemRequesters if not r.isSynced() ]
        if not unsyncedList or itemTypeID in self.__brokenSyncAlreadyLoggedTypes:
            return
        self.__brokenSyncAlreadyLoggedTypes.add(itemTypeID)
        requesters = (self.__stats,
         self.__inventory,
         self.__recycleBin,
         self.__shop,
         self.__dossiers,
         self.__goodies,
         self.__vehicleRotation,
         self.ranked,
         self.__battleRoyale)
        unsyncedList = [ r.__class__.__name__ for r in [ r for r in requesters if not r.isSynced() ] ]
        LOG_NOTE('Trying to create fitting item type {} when requesters are not fully synced: {}'.format(itemTypeID, unsyncedList), stack=True)
