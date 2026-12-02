from __future__ import absolute_import
import itertools
import operator
from copy import deepcopy
from bisect import bisect
from functools import partial
from functools import reduce
from backports.functools_lru_cache import lru_cache
from future.utils import lmap
from future.utils import viewvalues
from future.utils import viewitems
from past.builtins import xrange
from typing import TYPE_CHECKING
from typing import Union
import Math
import items
from arena_bonus_type_caps import ARENA_BONUS_TYPE_CAPS
from constants import IS_EDITOR
from constants import ARENA_BONUS_TYPE_NAMES
from constants import DEFAULT_QUEST_START_TIME
from debug_utils import LOG_CURRENT_EXCEPTION
from items import vehicles
from items.components import shared_components
from items.components.c11n_constants import ApplyArea
from items.components.c11n_constants import SeasonType
from items.components.c11n_constants import Options
from items.components.c11n_constants import ItemTags
from items.components.c11n_constants import CustomizationType
from items.components.c11n_constants import MAX_CAMOUFLAGE_PATTERN_SIZE
from items.components.c11n_constants import DecalType
from items.components.c11n_constants import HIDDEN_CAMOUFLAGE_ID
from items.components.c11n_constants import PROJECTION_DECALS_SCALE_ID_VALUES
from items.components.c11n_constants import MAX_USERS_PROJECTION_DECALS
from items.components.c11n_constants import CustomizationTypeNames
from items.components.c11n_constants import DecalTypeNames
from items.components.c11n_constants import ProjectionDecalFormTags
from items.components.c11n_constants import DEFAULT_SCALE_FACTOR_ID
from items.components.c11n_constants import CUSTOMIZATION_SLOTS_VEHICLE_PARTS
from items.components.c11n_constants import CamouflageTilingType
from items.components.c11n_constants import SLOT_TYPE_NAMES
from items.components.c11n_constants import EMPTY_ITEM_ID
from items.components.c11n_constants import SLOT_DEFAULT_ALLOWED_MODEL
from items.components.c11n_constants import EDITING_STYLE_REASONS
from items.components.c11n_constants import CustomizationDisplayType
from items.components.c11n_constants import AttachmentSize
from items.components.c11n_constants import AttachmentTags
from py2to3.patched_future import with_metaclass
from soft_exception import SoftException
from wrapped_reflection_framework import ReflectionMetaclass
if IS_EDITOR:
    from editor_copy import edCopy
if TYPE_CHECKING:
    from typing import List
    from typing import Dict
    from typing import Type
    from typing import Tuple
    from typing import Optional
    from typing import FrozenSet
    from typing import Iterable
    from typing import Callable
    from typing import Iterator
    from account_helpers import Tokens
    from serializable_types.customizations import CustomizationOutfit
class BaseCustomizationItem(with_metaclass(ReflectionMetaclass, object)):
    __slots__ = ('id', 'tags', 'filter', 'parentGroup', 'season', 'customizationDisplayType', 'i18n', 'priceGroup', 'requiredToken', 'requiredTokenCount', 'priceGroupTags', 'maxNumber', 'texture', 'progression', 'rarity')
    allSlots = __slots__
    itemType = 0
    def __init__(self, parentGroup = None):
        super(BaseCustomizationItem, self).__init__()
        self.id = 0
        self.tags = frozenset()
        self.filter = None
        self.season = SeasonType.ALL
        self.customizationDisplayType = CustomizationDisplayType.NON_HISTORICAL
        self.i18n = None
        self.priceGroup = ''
        self.priceGroupTags = frozenset()
        self.requiredToken = ''
        self.requiredTokenCount = 0
        self.maxNumber = 0
        self.texture = ''
        self.progression = None
        self.rarity = ''
        copyBaseValue = edCopy if IS_EDITOR else (lambda x: x)
        if parentGroup and parentGroup.itemPrototype:
            for field in self.allSlots:
                if hasattr(parentGroup.itemPrototype, field):
                    value = getattr(parentGroup.itemPrototype, field)
                    setattr(self, field, copyBaseValue(value))
                    continue
            else:
                pass
        self.parentGroup = parentGroup

    def _copy(self, newItem):
        newItem.id = self.id
        newItem.tags = deepcopy(self.tags)
        newItem.filter = deepcopy(self.filter)
        newItem.season = self.season
        newItem.customizationDisplayType = self.customizationDisplayType
        newItem.i18n = deepcopy(self.i18n)
        newItem.priceGroup = deepcopy(self.priceGroup)
        newItem.priceGroupTags = deepcopy(self.priceGroupTags)
        newItem.requiredToken = deepcopy(self.requiredToken)
        newItem.maxNumber = self.maxNumber
        newItem.texture = deepcopy(self.texture)
        newItem.progression = deepcopy(self.progression)
        newItem.parentGroup = self.parentGroup
        newItem.rarity = self.rarity

    def matchVehicleType(self, vehTypeDescr):
        return (not self.filter) or self.filter.matchVehicleType(vehTypeDescr)

    def isVehicleBound(self):
        return ItemTags.VEHICLE_BOUND in self.tags

    def hasBattleEffect(self):
        return ItemTags.BATTLE_EFFECT in self.tags

    def isUnlocked(self, tokens):
        requiredToken = self.requiredToken
        return (not requiredToken) or (tokens and tokens.hasActiveToken(requiredToken) and (tokens.get(requiredToken)[1] >= self.requiredTokenCount))

    def isRare(self):
        return ItemTags.RARE in self.tags

    def isHiddenInUI(self):
        return ItemTags.HIDDEN_IN_UI in self.tags

    def isProgressive(self):
        return self.progression is not None

    @property
    def isProgressionRewindEnabled(self):
        return ItemTags.PROGRESSION_REWIND_ENABLED in self.tags

    @property
    def isUnique(self):
        return self.maxNumber > 0

    @property
    def isStyleOnly(self):
        return ItemTags.STYLE_ONLY in self.tags

    @property
    def isQuestsProgression(self):
        return ItemTags.QUESTS_PROGRESSION in self.tags

    @classmethod
    def makeIntDescr(cls, itemId):
        return items.makeIntCompactDescrByID('customizationItem', cls.itemType, itemId)

    @property
    def compactDescr(self):
        return self.__class__.makeIntDescr(self.id)

    @property
    def userString(self):
        if self.i18n:
            return self.i18n.userString
        else:
            return ''

    @property
    def userKey(self):
        if self.i18n:
            return self.i18n.userKey
        else:
            return ''

    @property
    def description(self):
        description = self.i18n.description
        if self.i18n:
            return description
        else:
            return ''

    @property
    def shortDescriptionSpecial(self):
        shortDescriptionSpecial = self.i18n.shortDescriptionSpecial
        if self.i18n:
            return shortDescriptionSpecial
        else:
            return ''

    @property
    def longDescriptionSpecial(self):
        longDescriptionSpecial = self.i18n.longDescriptionSpecial
        if self.i18n:
            return longDescriptionSpecial
        else:
            return ''

    @property
    def name(self):
        if self.i18n:
            return self.i18n.name
        else:
            return ''

class PaintItem(with_metaclass(ReflectionMetaclass, BaseCustomizationItem)):
    itemType = CustomizationType.PAINT
    __slots__ = ('color', 'usageCosts', 'gloss', 'metallic')
    allSlots = BaseCustomizationItem.__slots__ + __slots__
    def __init__(self, parentGroup = None):
        self.color = 0
        self.usageCosts = {area : 1 for area in ApplyArea.RANGE}
        self.gloss = 0.0
        self.metallic = 0.0
        super(PaintItem, self).__init__(parentGroup)

    def getAmount(self, parts):
        result = 0
        for i in ApplyArea.RANGE:
            if parts & i:
                if i not in self.usageCosts:
                    return
                else:
                    result = result + self.usageCosts[i]
                    continue
        return result

class EmissionParams:
    def __init__(self):
        self.emissionTexture = ''
        self.emissionDeferredPower = 1.0
        self.emissionForwardPower = 1.0

class DecalItem(with_metaclass(ReflectionMetaclass, BaseCustomizationItem)):
    itemType = CustomizationType.DECAL
    __slots__ = ('type', 'canBeMirrored', 'emissionParams')
    allSlots = BaseCustomizationItem.__slots__ + __slots__
    def __init__(self, parentGroup = None):
        self.type = 0
        self.canBeMirrored = False
        self.emissionParams = EmissionParams()
        super(DecalItem, self).__init__(parentGroup)

    def __deepcopy__(self, memodict = {}):
        newItem = type(self)()
        newItem.type = self.type
        newItem.canBeMirrored = self.canBeMirrored
        newItem.emissionParams = deepcopy(self.emissionParams)
        super(DecalItem, self)._copy(newItem)
        return newItem

class ProjectionDecalItem(with_metaclass(ReflectionMetaclass, BaseCustomizationItem)):
    itemType = CustomizationType.PROJECTION_DECAL
    __slots__ = ('canBeMirroredHorizontally', 'glossTexture', 'scaleFactorId', 'emissionParams')
    allSlots = BaseCustomizationItem.__slots__ + __slots__
    def __init__(self, parentGroup = None):
        self.canBeMirroredHorizontally = False
        self.glossTexture = ''
        self.scaleFactorId = DEFAULT_SCALE_FACTOR_ID
        self.emissionParams = EmissionParams()
        super(ProjectionDecalItem, self).__init__(parentGroup)

    def __deepcopy__(self, memodict = {}):
        newItem = type(self)()
        newItem.canBeMirroredHorizontally = self.canBeMirroredHorizontally
        newItem.glossTexture = self.glossTexture
        newItem.scaleFactorId = self.scaleFactorId
        newItem.emissionParams = deepcopy(self.emissionParams)
        super(ProjectionDecalItem, self)._copy(newItem)
        return newItem

    @property
    def canBeMirroredVertically(self):
        return ItemTags.DISABLE_VERTICAL_MIRROR not in self.tags

    @property
    def canBeMirroredOnlyVertically(self):
        return ItemTags.ONLY_VERTICAL_MIRROR in self.tags

class CamouflageItem(with_metaclass(ReflectionMetaclass, BaseCustomizationItem)):
    itemType = CustomizationType.CAMOUFLAGE
    __slots__ = ('palettes', 'compatibleParts', 'componentsCovering', 'invisibilityFactor', 'tiling', 'tilingSettings', 'scales', 'rotation', 'glossMetallicSettings', 'styleId', 'emissionParams', 'normalMapSettings')
    allSlots = BaseCustomizationItem.__slots__ + __slots__
    def __init__(self, parentGroup = None):
        self.compatibleParts = ApplyArea.CAMOUFLAGE_REGIONS_VALUE
        self.componentsCovering = 0
        self.palettes = []
        self.invisibilityFactor = 1.0
        self.rotation = {'turret': 0.0, 'hull': 0.0, 'gun': 0.0}
        self.tiling = {}
        self.tilingSettings = (CamouflageTilingType.LEGACY, None, None)
        self.scales = (1.2, 1.0, 0.7)
        self.glossMetallicSettings = {'glossMetallicMap': '', 'gloss': Math.Vector4(0.0), 'metallic': Math.Vector4(0.0)}
        self.styleId = None
        self.emissionParams = EmissionParams()
        self.normalMapSettings = {'normalMap': '', 'normalStrength': 0.0}
        super(CamouflageItem, self).__init__(parentGroup)

    def __deepcopy__(self, memodict = {}):
        newItem = type(self)()
        newItem.compatibleParts = self.compatibleParts
        newItem.componentsCovering = self.componentsCovering
        newItem.palettes = deepcopy(self.palettes)
        newItem.invisibilityFactor = self.invisibilityFactor
        newItem.rotation = deepcopy(self.rotation)
        newItem.tiling = deepcopy(self.tiling)
        newItem.tilingSettings = deepcopy(self.tilingSettings)
        newItem.scales = self.scales
        newItem.glossMetallicSettings = deepcopy(self.glossMetallicSettings)
        newItem.styleId = self.styleId
        newItem.emissionParams = deepcopy(self.emissionParams)
        newItem.normalMapSettings = deepcopy(self.normalMapSettings)
        super(CamouflageItem, self)._copy(newItem)
        return newItem

class PersonalNumberItem(with_metaclass(ReflectionMetaclass, BaseCustomizationItem)):
    itemType = CustomizationType.PERSONAL_NUMBER
    _PersonalNumberItem__prohibitedNumbers = ()
    __slots__ = ('compatibleParts', 'digitsCount', 'previewTexture', 'fontInfo', 'isMirrored')
    allSlots = BaseCustomizationItem.__slots__ + __slots__
    def __init__(self, parentGroup = None):
        self.compatibleParts = ApplyArea.INSCRIPTION_REGIONS
        self.digitsCount = 3
        self.previewTexture = ''
        self.fontInfo = None
        self.isMirrored = False
        super(PersonalNumberItem, self).__init__(parentGroup)

    @classmethod
    def setProhibitedNumbers(cls, prohibitedNumbers):
        cls._PersonalNumberItem__prohibitedNumbers = frozenset(prohibitedNumbers)

    @classmethod
    def getProhibitedNumbers(cls):
        return cls._PersonalNumberItem__prohibitedNumbers

class SequenceItem(with_metaclass(ReflectionMetaclass, BaseCustomizationItem)):
    itemType = CustomizationType.SEQUENCE
    __slots__ = ('sequenceName',)
    allSlots = BaseCustomizationItem.__slots__ + __slots__
    def __init__(self, parentGroup = None):
        self.sequenceName = None
        super(SequenceItem, self).__init__(parentGroup)

class AttachmentItem(with_metaclass(ReflectionMetaclass, BaseCustomizationItem)):
    itemType = CustomizationType.ATTACHMENT
    __slots__ = ('modelName', 'hangarModelName', 'crashModelName', 'leftModelName', 'rightModelName', 'sequenceId', 'attachmentLogic', 'applyType', 'size')
    allSlots = BaseCustomizationItem.__slots__ + __slots__
    def __init__(self, parentGroup = None):
        self.modelName = ''
        self.hangarModelName = ''
        self.crashModelName = ''
        self.leftModelName = ''
        self.rightModelName = ''
        self.sequenceId = 0
        self.attachmentLogic = ''
        self.applyType = ''
        self.size = ''
        super(AttachmentItem, self).__init__(parentGroup)

    @property
    def scaleFactorId(self):
        return AttachmentSize.ALL.index(self.size)

    @property
    def rotatable(self):
        return AttachmentTags.ROTATABLE in self.tags

    @property
    def scalable(self):
        return AttachmentTags.SCALABLE in self.tags

class StatTrackerItem(with_metaclass(ReflectionMetaclass, AttachmentItem)):
    _StatTrackerItem__prohibitedNumbers = ()
    itemType = CustomizationType.STAT_TRACKER
    __slots__ = ('trackedStatistic',)
    allSlots = AttachmentItem.allSlots + __slots__
    def __init__(self, parentGroup = None):
        self.trackedStatistic = ''
        super(StatTrackerItem, self).__init__(parentGroup)

    @classmethod
    def setProhibitedNumbers(cls, prohibitedNumbers):
        cls._StatTrackerItem__prohibitedNumbers = frozenset(int(number) for number in prohibitedNumbers)

    @classmethod
    def getProhibitedNumbers(cls):
        return cls._StatTrackerItem__prohibitedNumbers

    @classmethod
    def adjustToAllowedNumber(cls, number):
        while number in cls._StatTrackerItem__prohibitedNumbers:
            number = number - 1
        return number

class ModificationItem(with_metaclass(ReflectionMetaclass, BaseCustomizationItem)):
    itemType = CustomizationType.MODIFICATION
    __slots__ = ('effects', 'useNewWear')
    allSlots = BaseCustomizationItem.__slots__ + __slots__
    def __init__(self, parentGroup = None):
        self.effects = {}
        self.useNewWear = False
        super(ModificationItem, self).__init__(parentGroup)

    def getEffectValue(self, type, default = 0.0):
        return self.effects.get(type, default)

    def getToggleValue(self, default = False):
        return self.useNewWear

class StyleItem(with_metaclass(ReflectionMetaclass, BaseCustomizationItem)):
    itemType = CustomizationType.STYLE
    __slots__ = ('outfits', 'isRent', 'rentCount', 'modelsSet', 'isEditable', 'alternateItems', 'itemsFilters', '_changeableSlotTypes', 'styleProgressions', 'questsProgression', 'dependencies', 'dependenciesAncestors', 'nonTankMaterials')
    allSlots = BaseCustomizationItem.__slots__ + __slots__
    def __init__(self, parentGroup = None):
        self.outfits = {}
        self.isRent = False
        self.rentCount = 1
        self.modelsSet = ''
        self.isEditable = False
        self.alternateItems = {}
        self.itemsFilters = {}
        self.dependencies = {}
        self.dependenciesAncestors = {}
        self._changeableSlotTypes = None
        self.styleProgressions = {}
        self.questsProgression = None
        self.nonTankMaterials = ['PBS_ext.fx', 'PBS_ext_skinned.fx']
        super(StyleItem, self).__init__(parentGroup)

    def isVictim(self, color):
        return '{}Victim'.format(color) in self.tags

    def isItemInstallable(self, item):
        if not self.isEditable or self.customizationDisplayType < item.customizationDisplayType:
            return False

    @property
    def changeableSlotTypes(self):
        if self._changeableSlotTypes is None:
            c11nChecker = self.isItemInstallable
            emblemChecker = (lambda i: self.isItemInstallable(i) and (i.type == DecalType.EMBLEM))
            inscriptionChecker = (lambda i: self.isItemInstallable(i) and (i.type == DecalType.INSCRIPTION))
            _C11N_TYPES_CHECK_DATA = ((CustomizationType.MODIFICATION, c11nChecker, None), (CustomizationType.CAMOUFLAGE, c11nChecker, None), (CustomizationType.PAINT, c11nChecker, None), (CustomizationType.PROJECTION_DECAL, c11nChecker, None), (CustomizationType.PERSONAL_NUMBER, c11nChecker, None), (CustomizationType.DECAL, emblemChecker, DecalType.EMBLEM), (CustomizationType.DECAL, inscriptionChecker, DecalType.INSCRIPTION))
            customizationCache = vehicles.g_cache.customization20()
            slotTypes = set()
            for c11nType, checker, decalType in _C11N_TYPES_CHECK_DATA:
                for item in viewvalues(customizationCache.itemTypes[c11nType]):
                    if item.id == EMPTY_ITEM_ID:
                        continue
                    elif checker(item):
                        slotTypes.add(getSlotType(c11nType, decalType))
                        break
                        continue
            self._changeableSlotTypes = slotTypes
        return self._changeableSlotTypes

    @property
    def clearableSlotTypes(self):
        return set(SLOT_TYPE_NAMES.EDITABLE_STYLE_DELETABLE).intersection(self.changeableSlotTypes)

    @property
    def isProgression(self):
        return ItemTags.STYLE_PROGRESSION in self.tags

    @property
    def isLockedOnVehicle(self):
        return ItemTags.LOCKED_ON_VEHICLE in self.tags

    @property
    def isWithSerialNumber(self):
        return ItemTags.STYLE_SERIAL_NUMBER in self.tags

    @property
    def isProgressionRewindEnabled(self):
        return ItemTags.PROGRESSION_REWIND_ENABLED in self.tags

    @property
    def hasDependent(self):
        return bool(self.dependencies)

    @property
    def hasContaineOutfitPart(self):
        return self.isEditable and self.isQuestsProgression

    @property
    def is3D(self):
        return ItemTags.IS_3D in self.tags

    def _iteratePartsOutfit(self, season, intCDs, removeFromOutfit):
        if self.hasContaineOutfitPart:
            itemTypePart = CamouflageItem.itemType
            customizationCache = vehicles.g_cache.customization20()
            for intCD in intCDs:
                if intCD:
                    itemType, itemId = splitIntDescr(intCD)
                    if not itemType != itemTypePart:
                        if itemId not in self.alternateItems.get(itemTypePart, ()):
                            continue
                        else:
                            styleId = customizationCache.itemTypes[itemType][itemId].styleId
                            if styleId:
                                out = customizationCache.styles[styleId].outfits.get(season)
                                if out:
                                    if removeFromOutfit:
                                        out = out.copy()
                                        out.removeComponent(itemId, itemType, out.countComponents(itemId, itemType))
                                    yield out
                                continue
                else:
                    continue
            return
        else:
            raise StopIteration

    def _opPartsOutfit(self, func, season, outfitComponent, vehicleCD, intCDs = None):
        if self.hasContaineOutfitPart:
            vehAllAppliedTo = 0
            if vehicleCD:
                vehDescr = vehicles.VehicleDescr(compactDescr = vehicleCD)
                typeName = CustomizationTypeNames[CamouflageItem.itemType].lower()
                vehAllAppliedTo = vehDescr.chassis.customizableVehicleAreas.get(typeName)[0]
                vehAllAppliedTo = vehAllAppliedTo | vehDescr.hull.customizableVehicleAreas.get(typeName)[0]
                vehAllAppliedTo = vehAllAppliedTo | vehDescr.turret.customizableVehicleAreas.get(typeName)[0]
                vehAllAppliedTo = vehAllAppliedTo | vehDescr.gun.customizableVehicleAreas.get(typeName)[0]
            isAppiledTo = (lambda camouflage: (not vehAllAppliedTo) or (vehAllAppliedTo & camouflage.appliedTo))
            for partOutfitComponent in self._iteratePartsOutfit(season, intCDs or {CamouflageItem.makeIntDescr(cam.id) for cam in outfitComponent.camouflages if isAppiledTo(cam)}, True):
                outfitComponent = func(outfitComponent, partOutfitComponent)
            else:
                pass
        return outfitComponent

    def addPartsToOutfit(self, season, outfitComponent, vehicleCD, intCDs = None):
        return self._opPartsOutfit(partial(type(outfitComponent).applyDiff, ignoreStyleDiff = True), season, outfitComponent, vehicleCD, intCDs)

    def removePartrsFromOutfit(self, season, outfitComponent, vehicleCD, intCDs = None):
        return self._opPartsOutfit(type(outfitComponent).getDiff, season, outfitComponent, vehicleCD, intCDs)

    def changePartsOutfitExceptGunInsignia(self, season, outfitComponent, *intCDs):
        if self.hasContaineOutfitPart:
            for partOutfitComponent in self._iteratePartsOutfit(season, intCDs, True):
                outfitGunInsignias = set(outfitComponent.getGunInsignias())
                gunInsigniasInBoth = (insignia for insignia in partOutfitComponent.getGunInsignias() if insignia in outfitGunInsignias)
                outfitComponent = outfitComponent.getDiff(partOutfitComponent)
                outfitComponent.insignias.extend(gunInsigniasInBoth)
            return outfitComponent
        else:
            return outfitComponent

class InsigniaItem(with_metaclass(ReflectionMetaclass, BaseCustomizationItem)):
    itemType = CustomizationType.INSIGNIA
    __slots__ = ('atlas', 'alphabet', 'canBeMirrored')
    allSlots = BaseCustomizationItem.__slots__ + __slots__
    def __init__(self, parentGroup = None):
        self.atlas = ''
        self.alphabet = ''
        self.canBeMirrored = False
        super(InsigniaItem, self).__init__(parentGroup)

class ItemGroup(with_metaclass(ReflectionMetaclass, object)):
    itemType = CustomizationType.ITEM_GROUP
    __slots__ = ('itemPrototype', 'name')
    def __init__(self, itemClass):
        self.itemPrototype = itemClass()
        self.name = ''
        super(ItemGroup, self).__init__()

    @property
    def id(self):
        return self.itemPrototype.id

    @classmethod
    def makeIntDescr(cls, itemId):
        return items.makeIntCompactDescrByID('customizationItem', cls.itemType, itemId)

    @property
    def compactDescr(self):
        return self.makeIntDescr(self.itemPrototype.id)

class PriceGroup(object):
    itemType = CustomizationType.ITEM_GROUP
    __slots__ = ('price', 'notInShop', 'id', 'name', 'tags')
    def __init__(self):
        self.price = (0, 0, 0)
        self.name = None
        self.id = 0
        self.notInShop = False
        self.tags = []

    @property
    def compactDescr(self):
        return items.makeIntCompactDescrByID('customizationItem', self.itemType, self.id)

class Font(with_metaclass(ReflectionMetaclass, object)):
    itemType = CustomizationType.FONT
    __slots__ = ('id', 'texture', 'alphabet', 'mask')
    def __init__(self):
        super(Font, self).__init__()
        self.id = 0
        self.texture = ''
        self.alphabet = ''
        self.mask = ''

    @property
    def compactDescr(self):
        return items.makeIntCompactDescrByID('customizationItem', self.itemType, self.id)

if IS_EDITOR:
    CUSTOMIZATION_TYPES = {CustomizationType.CAMOUFLAGE: CamouflageItem, CustomizationType.STYLE: StyleItem, CustomizationType.FONT: Font, CustomizationType.DECAL: DecalItem, CustomizationType.STAT_TRACKER: StatTrackerItem, CustomizationType.SEQUENCE: SequenceItem, CustomizationType.MODIFICATION: ModificationItem, CustomizationType.PROJECTION_DECAL: ProjectionDecalItem, CustomizationType.PAINT: PaintItem, CustomizationType.ATTACHMENT: AttachmentItem, CustomizationType.PERSONAL_NUMBER: PersonalNumberItem, CustomizationType.INSIGNIA: InsigniaItem}
    CUSTOMIZATION_CLASSES = {v : k for k, v in CUSTOMIZATION_TYPES.items()}
class _Filter(object):
    __slots__ = ('include', 'exclude')
    def __init__(self):
        super(_Filter, self).__init__()
        self.include = []
        self.exclude = []

    def __deepcopy__(self, memodict = {}):
        newItem = type(self)()
        newItem.include = deepcopy(self.include)
        newItem.exclude = deepcopy(self.exclude)
        return newItem

    def __str__(self):
        includes = lmap(str, self.include)
        excludes = lmap(str, self.exclude)
        result = []
        if includes:
            result.append('includes: ' + str(includes))
        if excludes:
            result.append('excludes: ' + str(excludes))
        return '; '.join(result)

    def match(self, item):
        raise NotImplementedError

class VehicleFilterNode(with_metaclass(ReflectionMetaclass, object)):
    __slots__ = ('nations', 'levels', 'tags', 'vehicles')
    def __init__(self):
        super(VehicleFilterNode, self).__init__()
        self.nations = None
        self.levels = None
        self.tags = None
        self.vehicles = None

    def __deepcopy__(self, memodict = {}):
        newItem = type(self)()
        newItem.nations = deepcopy(self.nations)
        newItem.levels = deepcopy(self.levels)
        newItem.vehicles = deepcopy(self.vehicles)
        newItem.tags = deepcopy(self.tags)
        return newItem

    def __str__(self):
        result = []
        if self.nations:
            result.append(str(self.nations))
        if self.levels:
            result.append(str(self.levels))
        if self.vehicles:
            result.append(str(self.vehicles))
        if self.tags:
            result.append(str(self.tags))
        return '; '.join(result)

    def match(self, vehicleDescr):
        return self.matchVehicleType(vehicleDescr.type)

    def matchVehicleType(self, vehicleType):
        nationID = vehicleType.customizationNationID
        if (self.nations and nationID not in self.nations) or ((self.levels and vehicleType.level not in self.levels) or ((self.vehicles and (vehicleType.compactDescr not in self.vehicles or (self.tags and not self.tags < vehicleType.tags))) or (self.tags and (not self.tags < vehicleType.tags)))):
            return False
        else:
            return True

class VehicleFilter(with_metaclass(ReflectionMetaclass, _Filter)):
    def match(self, vehicleDescr):
        include = (not self.include) or any(f.match(vehicleDescr) for f in self.include)
        return include and not (self.exclude and any(f.match(vehicleDescr) for f in self.exclude))

    def matchVehicleType(self, vehicleType):
        include = (not self.include) or any(f.matchVehicleType(vehicleType) for f in self.include)
        return include and not (self.exclude and any(f.matchVehicleType(vehicleType) for f in self.exclude))

class ItemsFilterNode(object):
    __slots__ = ('ids', 'itemGroupNames', 'tags', 'types', 'customizationDisplayType')
    def __init__(self):
        self.ids = None
        self.itemGroupNames = None
        self.tags = None
        self.types = None
        self.customizationDisplayType = None

    def __str__(self):
        result = []
        if self.ids is not None:
            result.append(str(self.ids))
        if self.itemGroupNames is not None:
            result.append(str(self.itemGroupNames))
        if self.tags is not None:
            result.append(str(self.tags))
        if self.types is not None:
            result.append(str(self.types))
        if self.customizationDisplayType is not None:
            result.append(str(self.customizationDisplayType))
        return '; '.join(result)

    def matchItem(self, item):
        if (self.ids is not None and item.id not in self.ids) or ((self.itemGroupNames is not None and item.parentGroup.name not in self.itemGroupNames) or ((self.tags is not None and not self.tags < item.tags) or ((self.types is not None and (item.itemType == CustomizationType.DECAL and (item.type not in self.types or (self.customizationDisplayType is not None and item.customizationDisplayType != self.customizationDisplayType)))) or (self.customizationDisplayType is not None and (item.customizationDisplayType != self.customizationDisplayType))))):
            return False
        else:
            return True

class ItemsFilter(with_metaclass(ReflectionMetaclass, _Filter)):
    def match(self, item):
        include = (not self.include) or any(f.matchItem(item) for f in self.include)
        return include and not (self.exclude and any(f.matchItem(item) for f in self.exclude))

class ProgressForCustomization(object):
    __slots__ = ('autobound', 'levels', 'autoGrantCount', 'bonusTypes', 'priceGroup', 'defaultLvl')
    def __init__(self):
        super(ProgressForCustomization, self).__init__()
        self.autobound = False
        self.levels = {}
        self.autoGrantCount = 0
        self.bonusTypes = set()
        self.priceGroup = ''
        self.defaultLvl = 0

    def __deepcopy__(self, memodict = {}):
        newItem = type(self)()
        newItem.autobound = self.autobound
        newItem.levels = deepcopy(self.levels)
        newItem.autoGrantCount = self.autoGrantCount
        newItem.priceGroup = self.priceGroup
        newItem.defaultLvl = self.defaultLvl
        return newItem

    def __str__(self):
        result = {'bonusTypes': self.bonusTypes, 'priceGroup': self.priceGroup, 'levels': self.levels, 'defaultLvl': self.defaultLvl, 'autoGrantCount': self.autoGrantCount, 'autobound': self.autobound}
        return str(result)

class QuestProgressForCustomization(object):
    __slots__ = ('styleId', '_groupTokens')
    def __init__(self, styleId, unlockChains):
        super(QuestProgressForCustomization, self).__init__()
        self.styleId = styleId
        self._groupTokens = {}
        for token, (uItems, concurrent) in viewitems(unlockChains):
            counts = []
            resultItems = [({}, DEFAULT_QUEST_START_TIME)]
            sorted_i = sorted(uItems.items(), key = operator.itemgetter(0))
            count, item = sorted_i[0]
            if count == 0:
                resultItems[0] = item
            else:
                counts.append(count)
                resultItems.append(item)
            for count, item in sorted_i[1:]:
                counts.append(count)
                resultItems.append(item)
            self._groupTokens[token] = (counts, resultItems, concurrent)

    def getGroupTokens(self):
        return list(self._groupTokens)

    def isGroupKnown(self, token):
        return token in self._groupTokens

    def isGroupConcurrent(self, token):
        return self._groupTokens[token][2]

    def getFinishTimes(self, token):
        return [tItems[1] for tItems in self._groupTokens[token][1]]

    def getUnlocks(self, token, count):
        counts, uItems, _ = self._groupTokens[token]
        return [uItems[idx][0] for idx in xrange(bisect(counts, count) + 1)]

    def getUnlockedCount(self, token, count):
        return sum([len(ids) for ids in itertools.chain.from_iterable([viewvalues(item) for item in self.getUnlocks(token, count)])])

    def getTotalCount(self):
        return sum([len(ids) for ids in itertools.chain.from_iterable([viewvalues(unlocksForToken[0]) for unlocksForToken in itertools.chain.from_iterable([tItems for _, tItems, _ in viewvalues(self._groupTokens)])])])

    def getItemsForGroup(self, token):
        return [tItems[0] for tItems in self._groupTokens[token][1]]

    def iterateItems(self, tokens = None, itemsFunc = None):
        for token in tokens or self.getGroupTokens():
            for uItems in (itemsFunc and itemsFunc(self, token)) or self.getItemsForGroup(token):
                for itemType, ids in viewitems(uItems):
                    for id in ids:
                        yield (itemType, id)

    def getLevel(self, token, count):
        counts, _, __ = self._groupTokens[token]
        return bisect(counts, count)

    def isEverythingUnlocked(self, token, count):
        counts, _, __ = self._groupTokens[token]
        return count >= counts[-1]

    def __deepcopy__(self, memodict = {}):
        newItem = type(self)(self.styleId, {})
        newItem._groupTokens = deepcopy(self._groupTokens)
        return newItem

    def __str__(self):
        result = {'groupTokens': self._groupTokens, 'styleId': self.styleId}
        return str(result)

class CustomizationCache(with_metaclass(ReflectionMetaclass, object)):
    __slots__ = ('paints', 'camouflages', 'decals', 'projection_decals', 'modifications', 'levels', 'itemToPriceGroup', 'priceGroups', 'priceGroupNames', 'insignias', 'styles', 'defaultColors', 'defaultInsignias', 'defaultPlayerEmblems', 'itemTypes', 'priceGroupTags', '__victimStyles', 'personal_numbers', 'fonts', 'sequences', 'attachments', 'customizationWithProgression', 'itemToQuestProgressionStyle', '__questStyles', 'itemGroupByProgressionBonusType', 'topVehiclesByNation', 'stat_trackers')
    def __init__(self):
        self.priceGroupTags = {}
        self.paints = {}
        self.camouflages = {}
        self.decals = {}
        self.projection_decals = {}
        self.personal_numbers = {}
        self.modifications = {}
        self.itemToPriceGroup = {}
        self.priceGroups = {}
        self.priceGroupNames = {}
        self.styles = {}
        self.insignias = {}
        self.defaultInsignias = {}
        self.defaultPlayerEmblems = {}
        self.defaultColors = {}
        self.fonts = {}
        self.sequences = {}
        self.attachments = {}
        self.stat_trackers = {}
        self._CustomizationCache__victimStyles = {}
        self.customizationWithProgression = {}
        self.itemToQuestProgressionStyle = {}
        self._CustomizationCache__questStyles = None
        self.itemGroupByProgressionBonusType = {arenaTypeID : [] for arenaTypeID in ARENA_BONUS_TYPE_NAMES.values() if ARENA_BONUS_TYPE_CAPS.checkAny(arenaTypeID, ARENA_BONUS_TYPE_CAPS.CUSTOMIZATION_PROGRESSION)}
        self.topVehiclesByNation = {}
        self.itemTypes = {CustomizationType.PAINT: self.paints, CustomizationType.PERSONAL_NUMBER: self.personal_numbers, CustomizationType.DECAL: self.decals, CustomizationType.INSIGNIA: self.insignias, CustomizationType.SEQUENCE: self.sequences, CustomizationType.STYLE: self.styles, CustomizationType.ATTACHMENT: self.attachments, CustomizationType.STAT_TRACKER: self.stat_trackers, CustomizationType.PROJECTION_DECAL: self.projection_decals, CustomizationType.CAMOUFLAGE: self.camouflages, CustomizationType.MODIFICATION: self.modifications}
        super(CustomizationCache, self).__init__()

    def getQuestProgressionStyles(self):
        if self._CustomizationCache__questStyles is None:
            self._CustomizationCache__questStyles = {id : style for id, style in viewitems(self.styles) if style.isQuestsProgression}
        return self._CustomizationCache__questStyles

    def isVehicleBound(self, itemId):
        if isinstance(itemId, int):
            itemType, inTypeId = splitIntDescr(itemId)
        else:
            itemType, inTypeId = itemId
        if itemType not in self.itemTypes:
            raise SoftException('Incorrect item type', itemId)
        elif inTypeId not in self.itemTypes[itemType]:
            raise SoftException('Item not found in cache', itemId)
        else:
            return ItemTags.VEHICLE_BOUND in self.itemTypes[itemType][inTypeId].tags

    def splitByVehicleBound(self, itemsDict, vehType):
        itemsToOperate = {k : (v, vehType if self.isVehicleBound(k) else vehType if v < 0 else 0) for k, v in viewitems(itemsDict) if v != 0}
        return itemsToOperate

    def getVictimStyles(self, hunting, vehType):
        if not self._CustomizationCache__victimStyles:
            self._CustomizationCache__victimStyles[''] = {}
            stylesByColor = self._CustomizationCache__victimStyles.setdefault
            for style in viewvalues(self.styles):
                for tag in style.tags:
                    if tag.endswith('Victim'):
                        stylesByColor(tag[:-6], []).append(style)
                        continue
            else:
                pass
        return [s for s in self._CustomizationCache__victimStyles.get(hunting, []) if s.matchVehicleType(vehType)]

    def validateOutfit(self, vehDescr, outfit, progressionStorage, serialNumbersStorage, tokens = None, season = SeasonType.ALL):
        usedStyle = None
        try:
            vehType = vehDescr.type
            styleID = outfit.styleId
            if styleID != 0:
                usedStyle = self.styles.get(styleID, None)
                if usedStyle is None:
                    raise SoftException('Wrong styleId {} '.format(styleID))
                elif usedStyle.matchVehicleType(vehType):
                    if usedStyle.isProgressive():
                        _validateStyleProgression(outfit, usedStyle, progressionStorage, vehType)
                    if usedStyle.isWithSerialNumber:
                        _validateSerialNumber(outfit, usedStyle, serialNumbersStorage)
                else:
                    raise SoftException('style {} is incompatible with vehicle {}'.format(styleID, vehDescr.name))
            projectionDecalsCount = len(outfit.projection_decals)
            if usedStyle is not None:
                baseOutfit = usedStyle.outfits.get(season)
                if baseOutfit:
                    matchingTaggedProjectionDecals = [pDecal for pDecal in baseOutfit.projection_decals if pDecal.matchingTag]
                    projectionDecalsCount = projectionDecalsCount + len(matchingTaggedProjectionDecals)
            if projectionDecalsCount > MAX_USERS_PROJECTION_DECALS:
                raise SoftException('projection decals quantity {} greater than acceptable'.format(projectionDecalsCount))
            else:
                for itemType in CustomizationType.FULL_RANGE:
                    typeName = CustomizationTypeNames[itemType].lower()
                    componentsAttrName = '{}s'.format(typeName)
                    components = getattr(outfit, componentsAttrName, None)
                    if components:
                        if itemType in CustomizationType.STYLE_ONLY_RANGE and components:
                            raise SoftException("Outfit can't contain style-only items: {}".format(components))
                        else:
                            if season == SeasonType.ALL and itemType not in CustomizationType.COMMON_TYPES:
                                raise SoftException('Outfit contain non-common items in ALL season: {}'.format(components))
                            else:
                                storage = getattr(self, componentsAttrName)
                                if usedStyle is not None:
                                    baseOutfit = usedStyle.outfits.get(season)
                                    baseComponents = getattr(baseOutfit, componentsAttrName, []) if baseOutfit else []
                            for component in components:
                                componentId = component if isinstance(component, int) else component.id
                                item = storage.get(componentId, None)
                                if componentId != EMPTY_ITEM_ID:
                                    if item is None:
                                        raise SoftException('{} {} not found'.format(typeName, componentId))
                                    else:
                                        _validateItem(typeName, item, season, tokens, vehType, styleID)
                                        if item.isProgressive():
                                            _validateProgression(component, item, progressionStorage, vehType)
                                        if itemType in CustomizationType.APPLIED_TO_TYPES:
                                            _validateApplyTo(component, item)
                                            if itemType == CustomizationType.CAMOUFLAGE:
                                                _validateCamouflage(component, item)
                                            elif itemType == CustomizationType.PERSONAL_NUMBER:
                                                _validatePersonalNumber(component, item)
                                        elif itemType == CustomizationType.PROJECTION_DECAL:
                                            _validateProjectionDecal(component, item, vehDescr, usedStyle)
                                        elif itemType == CustomizationType.ATTACHMENT:
                                            _validateAttachment(component, item, vehDescr)
                                if usedStyle is not None:
                                    _validateStyle(componentId, typeName, itemType, component, item, usedStyle, outfit, vehDescr, baseComponents, season)
                                    continue
                            continue
                    else:
                        continue
                if usedStyle is not None and usedStyle.isEditable:
                    _validateDependencies(outfit, usedStyle, vehDescr, season)
                    return (True, '')
        except SoftException as ex:
            return (False, str(ex))

    def adjustProgression(self, vehTypeCompDescr, outfit, progressionStorage, itemForce = None):
        force = False
        itemTypes = CustomizationType.RANGE
        if itemForce is not None:
            force = True
            itemTypes = {itemForce.itemType}
        for itemType in itemTypes:
            typeName = CustomizationTypeNames[itemType].lower()
            componentsAttrName = '{}s'.format(typeName)
            components = getattr(outfit, componentsAttrName, None)
            if components:
                storage = getattr(self, componentsAttrName)
                for component in components:
                    if itemType == CustomizationType.CAMOUFLAGE and component.id == HIDDEN_CAMOUFLAGE_ID:
                        continue
                    else:
                        try:
                            if isinstance(component, int) or (force and itemForce.id != component.id):
                                continue
                            else:
                                item = storage.get(component.id)
                                _adjustProgression(component, vehTypeCompDescr, item, progressionStorage, 'progressionLevel', force = force)
                                    continue
                        except SoftException:
                            LOG_CURRENT_EXCEPTION()
                            continue
                continue
            else:
                continue
        try:
            if CustomizationType.STYLE in itemTypes and outfit.styleId != 0 and ((force and outfit.styleId == itemForce.id) or (not force)):
                item = self.styles.get(outfit.styleId)
                _adjustProgression(outfit, vehTypeCompDescr, item, progressionStorage, 'styleProgressionLevel', force = force)
        except SoftException:
            LOG_CURRENT_EXCEPTION()

    def adjustSerialNumber(self, outfit, serialNumberStorage, style):
        try:
            if outfit.styleId != 0:
                _adjustSerialNumber(outfit, style, serialNumberStorage)
        except SoftException:
            LOG_CURRENT_EXCEPTION()

class EditingStyleReason(object):
    def __init__(self, reson):
        self.reason = reson

    def __bool__(self):
        return self.reason in EDITING_STYLE_REASONS.ENABLED

    __nonzero__ = __bool__

C11N_PROGRESS_LEVEL_IDX = 0
C11N_PROGRESS_PROGRESS_IDX = 1
C11N_PROGRESS_VALUE_IDX = 2
def constructProgression(level = 0, progress = None, value = None):
    if progress is None:
        progress = {}
    if value is None:
        value = {}
    return [level, progress, value]

def _adjustProgression(component, vehTypeCD, item, progressionStorage, attr, force = False):
    if item is None:
        raise SoftException('Missing customization item for component: {}'.format(component))
    elif item.isProgressive():
        if hasattr(component, attr):
            if not force and getattr(component, attr):
                return
            elif not item.progression.autobound:
                vehTypeCD = 0
            progress = progressionStorage.get(item.itemType, {}).get(item.id, {})
            if vehTypeCD not in progress:
                raise SoftException('missing progression for item: {} at vehicle: {}'.format(item.id, vehTypeCD))
            else:
                level = progress[vehTypeCD][C11N_PROGRESS_LEVEL_IDX]
                setattr(component, attr, level)
                return
        else:
            raise SoftException('Missing progression level for component: {}'.format(component))
    else:
        return

def _adjustSerialNumber(component, style, serialNumbersStorage, force = False):
    if style is None:
        raise SoftException('Missing customization item for component: {}'.format(component))
    elif style.isWithSerialNumber:
        component.serial_number = serialNumbersStorage.get(style.itemType, {}).get(style.id, {}).get('serial_number')
        return
    else:
        return

def _validateItem(typeName, item, season, tokens, vehType, styleID):
    if item.matchVehicleType(vehType):
        if not item.season & season or (season == SeasonType.ALL and item.season != SeasonType.ALL):
            raise SoftException('{} {} incompatible season {}'.format(typeName, item.id, season))
        elif item.isUnlocked(tokens):
            if vehType.progressionDecalsOnly and not item.isProgressive() and (not ItemTags.NATIONAL_EMBLEM in item.tags or item.id != vehType.defaultPlayerEmblemID):
                raise SoftException('{} can have only progression customization'.format(vehType.name))
            if styleID == 0 and item.isStyleOnly:
                raise SoftException("styleOnly {} {} can't be used with custom style".format(typeName, item.id, vehType))
            else:
                return
        else:
            raise SoftException('{} {} locked'.format(typeName, item.id))
    else:
        raise SoftException('{} {} incompatible vehicle {}'.format(typeName, item.id, vehType))

def _validateProgression(component, item, progressionStorage, vehType):
    level = getattr(component, 'progressionLevel', None)
    if level is None:
        raise SoftException('missing progression level for component: {}'.format(component.id))
    else:
        vehTypeCD = vehType.compactDescr if item.progression.autobound else 0
        progression = progressionStorage.get(item.itemType, {}).get(item.id, {})
        if vehTypeCD not in progression:
            raise SoftException('missing progression for item: {} at vehicle: {}'.format(item.id, vehTypeCD))
        else:
            achievedLevel = progression[vehTypeCD][C11N_PROGRESS_LEVEL_IDX]
            if (0 <= level) and (level <= achievedLevel):
                return
            else:
                raise SoftException('wrong progression level: {}, achievedLevel: {} for component: {} at vehicle: {}, '.format(level, achievedLevel, component.id, vehTypeCD))

def _validateStyleProgression(outfit, usedStyle, progressionStorage, vehType):
    styleID = outfit.styleId
    if (usedStyle.progression.defaultLvl > outfit.styleProgressionLevel) and (outfit.styleProgressionLevel > len(usedStyle.progression.levels)):
        raise SoftException('Progression style {} level out of limits'.format(styleID))
    else:
        styleProgressVehDescr = vehType.compactDescr if usedStyle.progression.autobound else 0
        styleProgress = progressionStorage.get(CustomizationType.STYLE, {}).get(styleID, {})
        if styleProgressVehDescr in styleProgress:
            styleProgressLevel = styleProgress[styleProgressVehDescr][C11N_PROGRESS_LEVEL_IDX]
            outfitStyleLevel = outfit.styleProgressionLevel
            if not usedStyle.isProgressionRewindEnabled and styleProgressLevel > outfitStyleLevel:
                raise SoftException('Progression style {} can not be applied. Outfit level={} < Progress level={}'.format(styleID, outfitStyleLevel, styleProgressLevel))
            else:
                return
        else:
            return

def _validateSerialNumber(outfit, item, serialNumberStorage):
    installedSerialNumber = outfit.serial_number
    storedSerialNumber = serialNumberStorage.get(item.itemType, {}).get(item.id, {}).get('serial_number', '')
    if installedSerialNumber and installedSerialNumber != storedSerialNumber:
        raise SoftException('wrong serial number for item: {}'.format(item.id))
    else:
        return

def _validateApplyTo(component, item):
    itemType = item.itemType
    typeName = CustomizationTypeNames[itemType]
    if itemType == CustomizationType.DECAL:
        typeName = DecalTypeNames[item.type]
    appliedTo = component.appliedTo
    if appliedTo:
        region = getattr(ApplyArea, '{}_REGIONS_VALUE'.format(typeName))
        if appliedTo & region != appliedTo:
            raise SoftException('{} {} wrong user apply area {}'.format(typeName.lower(), component.id, appliedTo))
        elif itemType == CustomizationType.PAINT and item.getAmount(appliedTo) is None:
            raise SoftException('{} {} incompatible appliedTo {}'.format(typeName.lower(), component.id, appliedTo))
        elif itemType == CustomizationType.CAMOUFLAGE:
            if item.componentsCovering and appliedTo != item.componentsCovering:
                raise SoftException('camouflage {} wrong covering'.format(item.id))
            else:
                compatibleParts = item.compatibleParts
                if appliedTo & compatibleParts != appliedTo:
                    raise SoftException('camouflage {} wrong appliedTo {}'.format(component.id, appliedTo))
                else:
                    return
        else:
            return
    else:
        raise SoftException('{} {} wrong appliedTo {}'.format(typeName.lower(), component.id, appliedTo))

def _validateCamouflage(component, item):
    if component.patternSize < 0 or component.patternSize > MAX_CAMOUFLAGE_PATTERN_SIZE:
        raise SoftException('camouflage has wrong pattern size {}'.format(component.patternSize))
    elif component.palette < 0 or component.palette >= len(item.palettes):
        raise SoftException('camouflage {} has wrong palette number {}'.format(component.id, component.palette))
    else:
        return

def _validateProjectionDecal(component, item, vehDescr, usedStyle = None):
    options = component.options
    if options & Options.PROJECTION_DECALS_ALLOWED_OPTIONS_VALUE != options:
        raise SoftException('projection decal {} wrong options {}'.format(component.id, options))
    elif component.scaleFactorId not in PROJECTION_DECALS_SCALE_ID_VALUES:
        raise SoftException('projection decal {} wrong scaleFactorId {}'.format(component.id, component.scaleFactorId))
    else:
        slotId = component.slotId
        slotParams = getVehicleProjectionDecalSlotParams(vehDescr, slotId)
        if slotParams is None:
            raise SoftException('projection decal {} wrong slotId = {}. VehType = {}'.format(component.id, slotId, vehDescr.type))
        elif options & Options.MIRRORED_HORIZONTALLY and not (item.canBeMirroredHorizontally or item.canBeMirroredOnlyVertically):
            raise SoftException('projection decal {} wrong horizontally mirrored option'.format(component.id))
        elif options & Options.MIRRORED_VERTICALLY and not (item.canBeMirroredVertically and slotParams.canBeMirroredVertically):
            raise SoftException('projection decal {} wrong vertically mirrored option for slotId = {}'.format(component.id, slotId))
        elif item.canBeMirroredOnlyVertically and options ^ Options.COMBO_MIRRORED and options ^ Options.NONE:
            raise SoftException('projection decal {} must have equal mirroring options for both directions'.format(component.id))
        elif slotParams.hiddenForUser:
            raise SoftException('Hidden for user slot (slotId = {}) can not be in outfit'.format(slotId))
        else:
            usedModel = SLOT_DEFAULT_ALLOWED_MODEL if usedStyle is None else SLOT_DEFAULT_ALLOWED_MODEL if not usedStyle.modelsSet else usedStyle.modelsSet
            if usedModel not in slotParams.compatibleModels:
                raise SoftException('user slot (slotId = {}, compatibleModels={}) is not compatible with used modelset {}'.format(slotId, slotParams.compatibleModels, usedModel))
            else:
                slotFormFactors = {tag for tag in slotParams.tags if tag.startswith(ProjectionDecalFormTags.PREFIX)}
                if slotFormFactors:
                    formfactor = next((tag for tag in item.tags if tag.startswith(ProjectionDecalFormTags.PREFIX)), '')
                    if formfactor:
                        if formfactor not in slotFormFactors:
                            raise SoftException('projection decal {} wrong formfactor {}'.format(component.id, formfactor))
                        else:
                            return
                    else:
                        raise SoftException('projection decal {} wrong XML. formfactor is missing'.format(component.id, formfactor))
                else:
                    return

def _validateAttachment(component, item, vehDescr):
    slotId = component.slotId
    slotParams = getVehicleAttachmentSlotParams(vehDescr, slotId)
    if slotParams is None:
        raise SoftException('No such slot slotId = {} for attachment {}'.format(slotId, component.id))
    elif slotParams.hiddenForUser:
        raise SoftException('Hidden for user slot (slotId = {}) can not be in outfit'.format(slotId))
    elif slotParams.applyType != item.applyType:
        raise SoftException('Attachment type mismatch: slot = {}, attachment = {}'.format(slotParams.applyType, item.applyType))
    elif not item.rotatable and component.isRotated:
        raise SoftException('Attachment with id = {} cannot be rotated'.format(item.id))
    elif item.scalable:
        if not component.scaleFactorId >= 1 or not component.scaleFactorId <= slotParams.scaleFactorId:
            raise SoftException('Wrong scalable attachment scaleFactorId: expected range = 1-{}, got = {}'.format(slotParams.scaleFactorId, component.scaleFactorId))
        else:
            return
    else:
        expectedScaleFactorId = min(item.scaleFactorId, slotParams.scaleFactorId)
        if component.scaleFactorId != expectedScaleFactorId:
            raise SoftException('Wrong unscalable attachment scaleFactorId: expected = {}, got = {}'.format(expectedScaleFactorId, component.scaleFactorId))
        else:
            return

def _validatePersonalNumber(component, item):
    number = component.number
    if not number or len(number) != item.digitsCount:
        raise SoftException('personal number {} has wrong number {}'.format(component.id, number))
    elif isPersonalNumberAllowed(number):
        return
    else:
        raise SoftException('number {} of personal number {} is prohibited'.format(number, component.id))

def _validateStyle(componentId, typeName, itemType, component, item, baseStyle, outfit, vehDescr, baseComponents, season = SeasonType.ALL):
    if itemType in CustomizationType.COMMON_TYPES:
        return
    elif baseStyle.isEditable:
        if componentId == EMPTY_ITEM_ID:
            if isinstance(component, int):
                raise SoftException('slot type {} is simple and not clearable in editable style'.format(typeName, outfit.styleId))
            else:
                if itemType == CustomizationType.DECAL:
                    slotTypes = []
                    if component.appliedTo & ApplyArea.INSCRIPTION_REGIONS_VALUE > 0:
                        slotTypes.append(SLOT_TYPE_NAMES.INSCRIPTION)
                    if component.appliedTo & ApplyArea.EMBLEM_REGIONS_VALUE > 0:
                        slotTypes.append(SLOT_TYPE_NAMES.EMBLEM)
                else:
                    slotTypes = [getSlotType(itemType)]
                for slotType in slotTypes:
                    if slotType not in baseStyle.clearableSlotTypes:
                        raise SoftException('slot type {} is not clearable in editable style {}'.format(slotType, outfit.styleId))
                else:
                    pass
                return
        elif itemType in CustomizationType.APPLIED_TO_TYPES:
            appliedTo = component.appliedTo
            baseAppliedTo = (comp.appliedTo for comp in baseComponents if comp.id == item.id)
            baseAppliedTo = reduce(int.__or__, baseAppliedTo, 0)
            isBase = not (baseAppliedTo | appliedTo) ^ baseAppliedTo
        elif isinstance(component, int):
            isBase = False
        else:
            baseSlots = set(comp.slotId for comp in baseComponents if comp.id == item.id)
            isBase = component.slotId in baseSlots
        if not isBase and not baseStyle.isItemInstallable(item):
            raise SoftException('{} {} is not installable in editable style {}'.format(typeName, item.id, outfit.styleId))
        elif item.itemType in (CustomizationType.PAINT, CustomizationType.CAMOUFLAGE):
            vehAllAppliedTo = vehDescr.chassis.customizableVehicleAreas.get(typeName)[0]
            vehAllAppliedTo = vehAllAppliedTo | vehDescr.hull.customizableVehicleAreas.get(typeName)[0]
            vehAllAppliedTo = vehAllAppliedTo | vehDescr.turret.customizableVehicleAreas.get(typeName)[0]
            vehAllAppliedTo = vehAllAppliedTo | vehDescr.gun.customizableVehicleAreas.get(typeName)[0]
            if vehAllAppliedTo != component.appliedTo:
                raise SoftException('{} {} shall be applied to full tank in editable style. Expected appliedTo {}, got {}'.format(typeName, item.id, vehAllAppliedTo, component.appliedTo))
            else:
                return
        else:
            return
    else:
        raise SoftException("Style {} can't contain extra items in outfit".format(outfit.styleId))

def _validateDependencies(outfit, usedStyle, vehDescr, season):
    dependenciesSeason = season if season != SeasonType.ALL else SeasonType.SUMMER
    baseSeasonOutfit = usedStyle.outfits.get(dependenciesSeason)
    if baseSeasonOutfit:
        camouflages = outfit.camouflages or baseSeasonOutfit.camouflages
        camouflageID = camouflages[0].id if camouflages else None
        paintRegions = getAvailablePaintRegions(vehDescr)
        emblemRegions, inscriptionRegions = getAvailableDecalRegions(vehDescr)
        decalRegions = emblemRegions | inscriptionRegions
        modifiedOutfit = baseSeasonOutfit.applyDiff(outfit)
        outfitToCheckDependencies = {CustomizationType.MODIFICATION: set(modifiedOutfit.modifications), CustomizationType.PAINT: {paint.id for paint in modifiedOutfit.paints if paint.appliedTo & paintRegions}, CustomizationType.PERSONAL_NUMBER: {number.id for number in modifiedOutfit.personal_numbers if number.appliedTo & inscriptionRegions}, CustomizationType.PROJECTION_DECAL: {projectionDecal.id for projectionDecal in modifiedOutfit.projection_decals}, CustomizationType.DECAL: {decal.id for decal in modifiedOutfit.decals if decal.appliedTo & decalRegions}}
        for itemType, itemIDs in viewitems(outfitToCheckDependencies):
            camouflageItemTypeDependencies = usedStyle.dependencies.get(camouflageID, {}).get(itemType, {})
            alternateItems = usedStyle.alternateItems.get(itemType, ())
            ancestors = usedStyle.dependenciesAncestors.get(itemType, {})
            if camouflageItemTypeDependencies and alternateItems:
                if not ancestors:
                    continue
                else:
                    for itemID in itemIDs:
                        if not itemID not in alternateItems:
                            if itemID not in ancestors:
                                continue
                            elif itemID not in camouflageItemTypeDependencies:
                                raise SoftException('Incorrect dependent item {} for camouflage {}'.format(itemID, camouflageID))
                    continue
        return
    else:
        return

def getAvailablePaintRegions(vehDescr):
    regions = 0
    for partName in CUSTOMIZATION_SLOTS_VEHICLE_PARTS:
        part = getattr(vehDescr, partName)
        applyAreaMask, _ = part.customizableVehicleAreas['paint']
        regions = regions | applyAreaMask
    return regions

def getAvailableDecalRegions(vehDescr):
    showTurretEmblemsOnGun = vehDescr.turret.showEmblemsOnGun
    emblemRegions = set()
    inscriptionRegions = set()
    for partName in CUSTOMIZATION_SLOTS_VEHICLE_PARTS:
        part = getattr(vehDescr, partName)
        emblemRegionsIt = iter(getattr(ApplyArea, '{}_EMBLEM_REGIONS'.format(partName.upper()), ()))
        inscriptionRegionsIt = iter(getattr(ApplyArea, '{}_INSCRIPTION_REGIONS'.format(partName.upper()), ()))
        for slot in part.emblemSlots:
            if slot.type == 'player':
                regions = emblemRegions
                regionsIt = emblemRegionsIt
                try:
                    appliedTo = next(regionsIt)
                except StopIteration:
                    raise SoftException('ApplyArea mismatch. Wrong slot {} for vehicle {}'.format(slot, vehDescr))
                if showTurretEmblemsOnGun and appliedTo in ApplyArea.TURRET_DECAL_REGIONS:
                    appliedTo = appliedTo << 4
                regions.add(appliedTo)
                continue
            elif slot.type == 'inscription':
                regions = inscriptionRegions
                regionsIt = inscriptionRegionsIt
                try:
                    appliedTo = next(regionsIt)
                except StopIteration:
                    raise SoftException('ApplyArea mismatch. Wrong slot {} for vehicle {}'.format(slot, vehDescr))
                if showTurretEmblemsOnGun and appliedTo in ApplyArea.TURRET_DECAL_REGIONS:
                    appliedTo = appliedTo << 4
                regions.add(appliedTo)
                continue
    emblemRegions = reduce(int.__or__, emblemRegions, 0)
    inscriptionRegions = reduce(int.__or__, inscriptionRegions, 0)
    return (emblemRegions, inscriptionRegions)

def splitIntDescr(intDescr):
    itemType, customizationType, itemId = items.parseIntCompactDescr(intDescr)
    if itemType != items.ITEM_TYPES.customizationItem or customizationType not in CustomizationType.RANGE:
        raise SoftException('intDescr is not correct customization item int descriptor', intDescr)
    else:
        return (customizationType, itemId)

def validateCustomizationEnabled(gameParams):
    return gameParams['misc_settings']['isCustomizationEnabled']

def validateCustomizationTypeEnabled(gameParams, customizationType):
    return CustomizationTypeNames[customizationType] not in gameParams['misc_settings']['disabledCustomizations']

def getVehicleAttachmentSlotParams(vehicleDescr, vehicleSlotId):
    return getVehicleSlotParams(SLOT_TYPE_NAMES.ATTACHMENT, vehicleDescr, vehicleSlotId)

def getVehicleProjectionDecalSlotParams(vehicleDescr, vehicleSlotId, partNames = CUSTOMIZATION_SLOTS_VEHICLE_PARTS):
    return getVehicleSlotParams('projectionDecal', vehicleDescr, vehicleSlotId, partNames)

def getVehicleSlotParams(slotTypeName, vehicleDescr, vehicleSlotId, partNames = CUSTOMIZATION_SLOTS_VEHICLE_PARTS):
    for wantedPartName in partNames:
        partApplyArea = getattr(ApplyArea, '{}_REGIONS_VALUE'.format(wantedPartName.upper()))
        for partName in CUSTOMIZATION_SLOTS_VEHICLE_PARTS:
            for vehicleSlot in getattr(vehicleDescr, partName).slotsAnchors:
                if vehicleSlot.type == slotTypeName and vehicleSlot.slotId == vehicleSlotId:
                    if partName in partNames or partApplyArea & vehicleSlot.showOn:
                        return vehicleSlot
                    else:
                        continue

def isPersonalNumberAllowed(personalNumber):
    return personalNumber not in PersonalNumberItem.getProhibitedNumbers()

def adjustToAllowedStatTrackerNumber(number):
    return StatTrackerItem.adjustToAllowedNumber(number)

def getAvailableSlotsCount(item, vehicleDescriptor):
    slotType = getItemSlotType(item)
    count = 0
    for partName in CUSTOMIZATION_SLOTS_VEHICLE_PARTS:
        part = getattr(vehicleDescriptor, partName)
        slots = part.emblemSlots if item.itemType == CustomizationType.DECAL else part.slotsAnchors
        count = count + sum(1 for slot in slots if slot.type == slotType)
    if item.itemType == CustomizationType.PROJECTION_DECAL:
        count = min(count, MAX_USERS_PROJECTION_DECALS)
    return count

@lru_cache(maxsize = 10)
def isVehicleHasSlots(vehicleComponents, slotType):
    isDecal = slotType in SLOT_TYPE_NAMES.DECALS
    for partName in CUSTOMIZATION_SLOTS_VEHICLE_PARTS:
        part = getattr(vehicleComponents, partName)
        slots = part.emblemSlots if isDecal else part.slotsAnchors
        if any(slot.type == slotType for slot in slots):
            return True
    return False

def getItemSlotType(item):
    decalType = item.type if item.itemType == CustomizationType.DECAL else None
    slotType = getSlotType(item.itemType, decalType)
    return slotType

def getSlotType(itemType, decalType = None):
    slotType = ''
    if itemType == CustomizationType.PAINT:
        slotType = SLOT_TYPE_NAMES.PAINT
    elif itemType == CustomizationType.CAMOUFLAGE:
        slotType = SLOT_TYPE_NAMES.CAMOUFLAGE
    elif itemType == CustomizationType.DECAL:
        slotType = SLOT_TYPE_NAMES.INSCRIPTION if decalType == DecalType.INSCRIPTION else SLOT_TYPE_NAMES.EMBLEM
    elif itemType == CustomizationType.STYLE:
        slotType = SLOT_TYPE_NAMES.STYLE
    elif itemType == CustomizationType.MODIFICATION:
        slotType = SLOT_TYPE_NAMES.EFFECT
    elif itemType == CustomizationType.PROJECTION_DECAL:
        slotType = SLOT_TYPE_NAMES.PROJECTION_DECAL
    elif itemType == CustomizationType.INSIGNIA:
        slotType = SLOT_TYPE_NAMES.INSIGNIA
    elif itemType == CustomizationType.PERSONAL_NUMBER:
        slotType = SLOT_TYPE_NAMES.INSCRIPTION
    elif itemType == CustomizationType.ATTACHMENT:
        slotType = SLOT_TYPE_NAMES.ATTACHMENT
    elif itemType == CustomizationType.STAT_TRACKER:
        slotType = SLOT_TYPE_NAMES.STAT_TRACKER
    return slotType


