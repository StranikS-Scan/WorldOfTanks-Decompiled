# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/shared/gui_items/loot_box.py
import itertools
import typing
import logging
from copy import copy
from enum import Enum
from constants import LootBoxTiers, LOOTBOX_LIMIT_ITEM_PREFIX
from gui.impl import backport
from gui.impl.gen import R
from gui.impl.gen.view_models.constants.loot_box_bonus_group import LootBoxBonusGroup as BonusGroup
from gui.impl.lobby.loot_box.loot_box_bonus_parsers.default_parser import parseAllOfBonusInfoSection
from gui.impl.lobby.loot_box.loot_box_bonus_parsers.rotation_parser import parseBonusSection
from gui.impl.lobby.loot_box.loot_box_helper import isAllVehiclesObtainedInSlot
from gui.shared.gui_items.gui_item import GUIItem
from helpers import time_utils
from lootboxes_common import makeLBKeyID
from preferred_maps import SlotTypeName
from shared_utils import CONST_CONTAINER, findFirst
from web.web_client_api.common import ItemPackType as ipType, ItemPackTypeGroup as ipTypeGroup
if typing.TYPE_CHECKING:
    from typing import Dict, Optional
    from gui.server_events.bonuses import SimpleBonus
_logger = logging.getLogger(__name__)

class NewYearLootBoxes(CONST_CONTAINER):
    PREMIUM = 'newYear_premium'
    SPECIAL = 'newYear_special'
    SPECIAL_AUTO = 'newYear_special_auto'
    COMMON = 'newYear_usual'
    SURPRISE_COIN = 'ny_2027_surprise'


class NewYearCategories(CONST_CONTAINER):
    NEWYEAR = 'NewYear'
    CHRISTMAS = 'Christmas'
    ORIENTAL = 'Oriental'
    FAIRYTALE = 'Fairytale'


class EventCategories(CONST_CONTAINER):
    EVENT = 'Event'


class WTLootBoxes(CONST_CONTAINER):
    WT_HUNTER = 'wt_hunter'
    WT_BOSS = 'wt_boss'
    WT_SPECIAL = 'wt_special'


class LunarNYLootBoxTypes(Enum):
    BASE = 'lunar_base'
    SIMPLE = 'lunar_simple'
    SPECIAL = 'lunar_special'


class EventLootBoxes(CONST_CONTAINER):
    PREMIUM = 'event_premium'
    COMMON = 'event_common'


class ReferralProgramLootBoxes(CONST_CONTAINER):
    SMALL = 'small_referral'
    BIG = 'big_referral'
    SPECIAL = 'special_referral'


ALL_LUNAR_NY_LOOT_BOX_TYPES = ('lunar_base', 'lunar_simple', 'lunar_special')
LUNAR_NY_LOOT_BOXES_CATEGORIES = 'LunarNY'
SENIORITY_AWARDS_LOOT_BOXES_TYPE = 'seniorityAwards'
EVENT_LOOT_BOXES_CATEGORY = 'eventLootBoxes'
REFERRAL_PROGRAM_CATEGORY = 'referralProgram'
GUI_ORDER_NY = (NewYearLootBoxes.COMMON, NewYearLootBoxes.PREMIUM)
CATEGORIES_GUI_ORDER_NY = (NewYearCategories.NEWYEAR,
 NewYearCategories.CHRISTMAS,
 NewYearCategories.ORIENTAL,
 NewYearCategories.FAIRYTALE)
GROUP_PRIORITIES = [BonusGroup.LOOTBOX_STAGE_ROTATION,
 BonusGroup.VEHICLE,
 BonusGroup.PREMIUM,
 BonusGroup.CURRENCY,
 BonusGroup.LOOTBOXES,
 BonusGroup.VEHICLECUSTOMIZATIONS,
 BonusGroup.CREW,
 BonusGroup.BOOSTERS,
 BonusGroup.EQUIPMENTS,
 BonusGroup.ACCOUNTCUSTOMIZATIONS,
 BonusGroup.FEATUREITEMS]
_BONUS_GROUPS = {BonusGroup.VEHICLE: ipTypeGroup.VEHICLE,
 BonusGroup.PREMIUM: (ipType.CUSTOM_PREMIUM_PLUS,),
 BonusGroup.CURRENCY: (ipType.CUSTOM_CREDITS,
                       ipType.CUSTOM_GOLD,
                       ipType.CUSTOM_FREE_XP,
                       ipType.CUSTOM_CRYSTAL,
                       ipType.EQUIP_COIN),
 BonusGroup.VEHICLECUSTOMIZATIONS: ipTypeGroup.CUSTOMIZATION,
 BonusGroup.CREW: ipTypeGroup.CREW + ipTypeGroup.CREW_BOOKS + tuple(ipTypeGroup.TMAN_TOKEN) + (ipType.GOODIE_RECERTIFICATIONFORM, ipType.ITEM_CREW_SKIN),
 BonusGroup.BOOSTERS: ipTypeGroup.GOODIE + (ipType.CUSTOM_X5_BATTLE_BONUS,) + ipTypeGroup.BLUEPRINTS,
 BonusGroup.EQUIPMENTS: ipTypeGroup.ITEM + (ipType.DEMOUNT_KITS, ipType.CUSTOM_SEVERAL_SLOTS),
 BonusGroup.ACCOUNTCUSTOMIZATIONS: (ipType.ACHIEVEMENT,
                                    ipType.BADGE,
                                    ipType.SINGLE_ACHIEVEMENTS,
                                    ipType.PLAYER_BADGE,
                                    ipType.CUSTOM_DOG_TAG) + tuple(('custom/{}'.format(slotTypeName.value) for slotTypeName in SlotTypeName)),
 BonusGroup.FEATUREITEMS: (ipType.CUSTOM_COLLECTION_ENTITLEMENT,
                           ipType.CUSTOM_ANY_COLLECTION_ITEM,
                           ipType.CUSTOM_LOOTBOXKEY,
                           ipType.ENTITLEMENTS,
                           ipType.CUSTOM_GOLDENTICKET,
                           ipType.CUSTOM_CURRENCIES),
 BonusGroup.LOOTBOXES: (ipType.CUSTOM_LOOTBOX,)}

class ClientLootBoxTags(Enum):
    HIDDEN_COUNT = 'hiddenCount'
    HIDDEN = 'hidden'
    ALWAYS_SHOW = 'alwaysShow'
    EXTENDED_TOOLTIP = 'extendedTooltip'
    HAS_UNIQUE_BACK = 'hasUniqueBack'


def addBonusesToGroup(bonusGroup, bonuses):
    _BONUS_GROUPS[bonusGroup] += bonuses


class LootBox(GUIItem):
    __slots__ = ('__id', '__invCount', '__type', '__category', '__historyName', '__guaranteedFrequency', '__slotBonuses', '__guaranteedFrequencyName', '__tier', '__isEnabled', '__userNameKey', '__iconName', '__description', '__videoKey', '__weight', '__bonusGroups', '__autoOpenTime', '__rotationLists', '__config', '__rotationStage', '__tags', '__unlockKeys', '__manualMaxOpenCount', '__lootBoxInfoPageURL', '__lootBoxShopURL', '__isStatCollected', '__immediatelyOpen', '__selectionCardsCount')

    def __init__(self, lootBoxID, lootBoxConfig, invCount):
        super(LootBox, self).__init__()
        self.__id = lootBoxID
        self.__invCount = invCount
        self.__rotationStage = 0
        self.__updateByConfig(lootBoxConfig)

    def __repr__(self):
        return 'LootBox(lootBoxID={}, lootBoxConfig={}, invCount={})'.format(self.getID(), self.__getConfig(), self.getInventoryCount())

    def __cmp__(self, other):
        if other is None:
            return 1
        else:
            return cmp((not self.isEnabled(), -self.getWeight()), (not other.isEnabled(), -other.getWeight())) if isinstance(other, LootBox) else super(LootBox, self).__cmp__(other)

    def isActiveHiddenCount(self):
        return self.isHiddenCount() and self.__getTimeToAutoOpen() > 0

    def isActiveAlwaysShow(self):
        return self.isAlwaysShow() and self.__getTimeToAutoOpen() > 0

    def isHiddenCount(self):
        return ClientLootBoxTags.HIDDEN_COUNT.value in self.__tags

    def isAlwaysShow(self):
        return ClientLootBoxTags.ALWAYS_SHOW.value in self.__tags

    def hasUniqueBack(self):
        return ClientLootBoxTags.HAS_UNIQUE_BACK.value in self.__tags

    def isExtendedTooltip(self):
        return ClientLootBoxTags.EXTENDED_TOOLTIP.value in self.__tags

    def isTagExist(self, tag):
        return tag in self.__tags

    def isVisible(self):
        return ClientLootBoxTags.HIDDEN.value not in self.__tags

    def isVisibleInStorage(self):
        return self.isVisible() and (self.getInventoryCount() > 0 or self.isActiveHiddenCount() or self.isActiveAlwaysShow())

    def openedWithKey(self, keyID=None):
        return keyID in self.__unlockKeys if keyID else bool(self.__unlockKeys)

    def getUnlockKeyIDs(self):
        return copy(self.__unlockKeys)

    def updateCount(self, invCount):
        self.__invCount = invCount

    def updateRotationStage(self, rotationStage):
        self.__rotationStage = rotationStage

    def update(self, lootBoxConfig):
        self.__updateByConfig(lootBoxConfig)

    def getInventoryCount(self):
        return self.__invCount

    def getID(self):
        return self.__id

    def getUserName(self):
        return backport.text(R.strings.lootboxes.userName.dyn(self.__userNameKey)())

    def getUserNameKey(self):
        return self.__userNameKey

    def getDesrciption(self):
        return self.__description

    def getDescriptionText(self):
        return backport.text(R.strings.lootboxes.desctiptions.dyn(self.__description)())

    def getIconName(self):
        return self.__iconName

    def getVideoRes(self):
        resource = R.videos
        resPath = self.__videoKey.split('/')
        if resPath:
            for pathItem in resPath:
                resource = resource.dyn(pathItem)
                if not resource:
                    return R.invalid()

            return resource()
        return R.invalid()

    def getType(self):
        return self.__type

    def getAutoOpenTime(self):
        return self.__autoOpenTime if self.__autoOpenTime else 0

    def isStatCollected(self):
        return self.__isStatCollected

    def isImmediatelyOpen(self):
        return self.__immediatelyOpen

    def getSelectionCardsCount(self):
        return self.__selectionCardsCount

    def getSelectionBonusLeft(self):
        count = 0
        for _, slotDict in self.__slotBonuses.iteritems():
            bonuses = slotDict.get('bonuses', [])
            for bonus in bonuses:
                for vehicle, _ in bonus.getVehicles():
                    isOwned = vehicle.isInInventory and not vehicle.isRented or vehicle.restoreInfo is not None
                    count += int(not isOwned)

        return count

    def getManualMaxOpenCount(self):
        return self.__manualMaxOpenCount if self.__manualMaxOpenCount else 0

    def getLootBoxInfoPageURL(self):
        return self.__lootBoxInfoPageURL if self.__lootBoxInfoPageURL else ''

    def getLootBoxShopURL(self):
        return self.__lootBoxShopURL if self.__lootBoxShopURL else ''

    def getCategory(self):
        return self.__category

    def getTier(self):
        return self.__tier

    def getWeight(self):
        return self.__weight

    def isFree(self):
        return self.__type in ('newYear_usual', 'ny_2024_VI')

    def isEnabled(self):
        return self.__isEnabled

    def getGuaranteedFrequency(self, multiple=False):
        if multiple:
            return self.__guaranteedFrequency
        return self.__guaranteedFrequency[0] if len(self.__guaranteedFrequency) == 1 else self.__guaranteedFrequency[self.predictRotationStage()]

    def getGuaranteedFrequencyName(self):
        return self.__guaranteedFrequencyName[0] if len(self.__guaranteedFrequencyName) == 1 else self.__guaranteedFrequencyName[self.predictRotationStage()]

    def predictRotationStage(self):
        if not self.hasLootLists():
            return self._getRotationStage()
        rotationStage = self.getCurrentRotationStage()
        return rotationStage - 1 if rotationStage > 0 else rotationStage

    def getGuaranteedVehicleLevelsRange(self):
        levels = set()
        for slot in self.__iterateAllSlots():
            guaranteedRewards = slot['limitIDsMap'].get(self.getGuaranteedFrequencyName(), [])
            for reward in guaranteedRewards:
                if reward.getName() == 'vehicles':
                    for vehicle, _ in reward.getVehicles():
                        levels.add(vehicle.level)

        return [min(levels), max(levels)] if levels else []

    def getHistoryName(self):
        return self.__historyName

    def getBonusGroups(self):
        if self.__bonusGroups is None:
            self.__bonusGroups = self.__formBonusGroups()
        return sorted(self.__bonusGroups.keys(), key=GROUP_PRIORITIES.index)

    @staticmethod
    def getBonusGroupsWithBonuses(bonuses):
        bonusesGroups = dict()
        for bonus in bonuses:
            bonusGroup = LootBox.findGroupForBonus(bonus)
            if bonusGroup is None:
                continue
            bonusesGroups.setdefault(bonusGroup, []).append(bonus)

        return bonusesGroups

    def getBonusesByGroup(self, group):
        if self.__bonusGroups is None:
            self.__bonusGroups = self.__formBonusGroups()
        return self.__bonusGroups[group]

    def getBonusSlots(self):
        return self.__slotBonuses

    def hasLootLists(self):
        return self.__config.get('showProbabilitiesInfo', False) and self.__config.get('showBonusInfo', False) and self.__config.get('rotationLevelCount', 1) > 1

    def getLootLists(self):
        return self.__rotationLists

    def _getRotationStage(self):
        return self.__rotationStage

    def isMultipleStage(self):
        return len(self.__rotationLists) > 1

    def isVehicleGuaranteedOnly(self):
        for slot in self.__iterateAllSlots():
            guaranteedRewards = slot['limitIDsMap'].get(self.getGuaranteedFrequencyName(), [])
            for reward in guaranteedRewards:
                if reward.getName() not in ('vehicles', 'battleToken'):
                    return False

        return True

    def __getTimeToAutoOpen(self):
        return max(self.__autoOpenTime - time_utils.getServerUTCTime(), 0) if self.__autoOpenTime else float('inf')

    def __updateByConfig(self, lootBoxConfig):
        self.__autoOpenTime = lootBoxConfig.get('autoOpenTime', None)
        self.__isStatCollected = True if lootBoxConfig.get('statisticsStorage', None) else False
        self.__type = lootBoxConfig.get('type', '')
        self.__category = lootBoxConfig.get('category', '')
        self.__tier = LootBoxTiers(lootBoxConfig.get('tier', 1))
        self.__historyName = lootBoxConfig.get('historyName', '')
        self.__config = lootBoxConfig.get('config', {})
        self.__rotationLists = []
        if self.hasLootLists():
            self.__rotationLists, self.__slotBonuses = parseBonusSection(lootBoxConfig['bonus'], self.__config['rotationLevelCount'])
        else:
            self.__slotBonuses = parseAllOfBonusInfoSection(lootBoxConfig.get('bonus', {}).get('allof', []))
        self.__bonusGroups = None
        self.__guaranteedFrequencyName, self.__guaranteedFrequency = self.__readLimits(lootBoxConfig.get('limits', {}), self.__iterateAllSlots())
        self.__isEnabled = lootBoxConfig.get('enabled', False)
        self.__weight = lootBoxConfig.get('weight', 0.0)
        assetsConfig = lootBoxConfig.get('assets', {})
        self.__userNameKey = assetsConfig.get('userName', self.__type)
        iconName = assetsConfig.get('iconName', self.__type)
        self.__iconName = iconName if iconName else 'default'
        self.__description = assetsConfig.get('description', self.__type)
        self.__videoKey = assetsConfig.get('video', '')
        self.__tags = assetsConfig.get('tags', set())
        self.__lootBoxInfoPageURL = assetsConfig.get('lootBoxInfoPageURL', '')
        self.__lootBoxShopURL = assetsConfig.get('lootBoxShopURL', '')
        self.__unlockKeys = lootBoxConfig.get('unlockKeys', set())
        self.__manualMaxOpenCount = lootBoxConfig.get('manualMaxOpenCount')
        self.__immediatelyOpen = lootBoxConfig.get('immediatelyOpen')
        self.__selectionCardsCount = lootBoxConfig.get('selectionCardsCount')
        return

    def __iterateAllSlots(self):
        return itertools.chain(self.__slotBonuses.itervalues(), *(rotationList.itervalues() for rotationList in self.__rotationLists))

    def __itearateSlotsWithoutRotationDependence(self):
        rotationGenerators = [ rotationList.itervalues() for rotationList in self.__rotationLists ]
        for generator in rotationGenerators:
            next(generator)

        return itertools.chain(self.__slotBonuses.itervalues(), *rotationGenerators)

    def __getConfig(self):
        config = {'type': self.__type,
         'category': self.__category,
         'tier': self.__tier,
         'enabled': self.__isEnabled,
         'weight': self.__weight,
         'assets': {'userName': self.__userNameKey,
                    'iconName': self.__iconName,
                    'description': self.__description,
                    'video': self.__videoKey}}
        if self.__autoOpenTime:
            config['autoOpenTime'] = self.__autoOpenTime
        return config

    @staticmethod
    def __readLimits(limitsCfg, slots):
        guaranteedFrequencies = []
        guaranteedFrequenciesNames = []
        for slot in slots:
            for limitName in slot.get('limitIDsMap', {}).iterkeys():
                limit = limitsCfg.get(limitName)
                if not limit:
                    continue
                if 'useBonusProbabilityAfter' in limit:
                    guaranteedFrequencies.append(limit['useBonusProbabilityAfter'] + 1)
                    guaranteedFrequenciesNames.append(limitName)
                if 'guaranteedFrequency' in limit:
                    guaranteedFrequencies.append(limit['guaranteedFrequency'])
                    guaranteedFrequenciesNames.append(limitName)

        return (guaranteedFrequenciesNames, guaranteedFrequencies) if guaranteedFrequencies and guaranteedFrequenciesNames else ([None], [0])

    def getCurrentRotationStage(self):
        rotationStage = self._getRotationStage()
        if self.hasLootLists():
            lootLists = self.getLootLists()
            for lootList in lootLists[rotationStage:]:
                firstSlot = findFirst(lambda x: x is not None, lootList)
                if firstSlot is not None:
                    if isAllVehiclesObtainedInSlot(lootList[firstSlot]):
                        rotationStage += 1
                    else:
                        break

            rotationStage += 1
            rotationStage = min(rotationStage, len(lootLists))
        return rotationStage

    def __formBonusGroups(self):
        bonusGroups = dict()
        for slot in self.__itearateSlotsWithoutRotationDependence():
            for bonus in slot.get('bonuses', {}):
                bonusGroup = LootBox.findGroupForBonus(bonus)
                if bonusGroup is None:
                    if not self.__isExcludedBonus(bonus):
                        _logger.warning('Could not find a proper BonusGroup for bonus: %s', bonus.getName())
                    continue
                bonusGroups.setdefault(bonusGroup, []).append(bonus)

        if self.hasLootLists():
            bonusGroups[BonusGroup.LOOTBOX_STAGE_ROTATION] = []
        return bonusGroups

    @staticmethod
    def findGroupForBonus(bonus):
        for bns in bonus.getWrappedLootBoxesBonusList():
            bonusType = bns['type']
            for bonusGroup, bonusTypes in _BONUS_GROUPS.items():
                if bonusType in bonusTypes:
                    return bonusGroup

        return None

    def __isExcludedBonus(self, bonus):
        value = bonus.getValue()
        if isinstance(value, dict):
            for k in value.keys():
                if LOOTBOX_LIMIT_ITEM_PREFIX in str(k):
                    return True

        return False


class LootBoxKeyType(Enum):
    SIMPLE = 'simpleKey'
    LOCKPICK = 'lockpick'


class LootBoxKey(object):
    __slots__ = ('__token', '__id', '__keyData', '__count')

    def __init__(self, token, count, lootBoxKeyConfig):
        super(LootBoxKey, self).__init__()
        self.__token = token
        self.__id = makeLBKeyID(token)
        self.__count = count
        self.__keyData = lootBoxKeyConfig

    @property
    def keyID(self):
        return self.__id

    @property
    def tokenID(self):
        return self.__token

    @property
    def iconName(self):
        return self.__keyData.get('assets', {}).get('iconName', '')

    @property
    def userName(self):
        return self.__keyData.get('assets', {}).get('userName', '')

    @property
    def openProbability(self):
        return self.__keyData.get('openProbability', 100.0)

    @property
    def keyType(self):
        return LootBoxKeyType.SIMPLE if self.openProbability >= 100.0 else LootBoxKeyType.LOCKPICK

    @property
    def count(self):
        return self.__count
