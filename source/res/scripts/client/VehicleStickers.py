# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/VehicleStickers.py
from __future__ import absolute_import, division
import imghdr
import logging
import weakref
import typing
import math
from collections import namedtuple
from itertools import chain
from future.utils import viewvalues
import BigWorld
import CGF
import GenericComponents
import cgf_network
import GpuDecals
import math_utils
import items
from debug_utils import LOG_ERROR, LOG_WARNING
from constants import IS_EDITOR, VEHICLE_HIT_EFFECT
from helpers import dependency
from helpers.prefab_effects import resolvePrefabStickerID, resolveDamageStickerPrefab
import Math
from items.vehicles import getItemByCompactDescr
from items.components.c11n_constants import CustomizationType, DecalType, SLOT_DEFAULT_ALLOWED_MODEL
from items.components.component_constants import INVALID_EFFECT_INDEX
from skeletons.gui.lobby_context import ILobbyContext
from VehicleEffects import DamageFromShotDecoder
from vehicle_systems import stricted_loading
from vehicle_systems import vehicle_composition
from vehicle_systems.tankStructure import TankPartIndexes, TankPartNames, TankNodeNames
from vehicle_systems.tankStructure import DetachedTurretPartIndexes, DetachedTurretPartNames
from gui.shared.gui_items import GUI_ITEM_TYPE
from vehicle_outfit.outfit import Outfit
import wrapped_options
from emission_params import getEmissionParams
from GenericComponents import SlotMarkerComponent
from cgf_modules import game_events
_logger = logging.getLogger(__name__)
if not IS_EDITOR:
    import BattleReplay

def _getAccountRepository():
    import Account
    return Account.g_accountRepository


def isUseDebugStickers():
    return wrapped_options.getOptionBool('Vehicle/useDebugStickers', False)


DEBUG_STICKER_TEXTURE = 'gui/maps/vehicles/decals/player_stickers/cool/sticker_15.dds'
_TextureParams = namedtuple('TextureParams', ('textureName', 'bumpTextureName', 'mirror'))
_CounterParams = namedtuple('CounterParams', ('atlas', 'alphabet', 'mirror'))
_StickerSlotPair = namedtuple('_StickerSlotPair', ('componentSlot', 'stickerParams', 'emissionParams'))
_PersonalNumberTexParams = namedtuple('PersonalNumberTexParams', ('textureName',
 'textureMap',
 'text',
 'fontMask',
 'digitsCount'))
_INSIGNIA_LETTER = '*'

class StickerAttributes(object):
    IS_INSCRIPTION = 1
    DOUBLESIDED = 2
    IS_MIRRORED = 4
    IS_UV_PROPORTIONAL = 8
    APPLY_TO_FABRIC = 16


class SlotTypes(object):
    CLAN = 'clan'
    PLAYER = 'player'
    INSCRIPTION = 'inscription'
    INSIGNIA_ON_GUN = 'insigniaOnGun'
    INSIGNIA = 'insignia'
    FIXED_EMBLEM = 'fixedEmblem'
    FIXED_INSCRIPTION = 'fixedInscription'
    ALL = (CLAN,
     PLAYER,
     INSCRIPTION,
     INSIGNIA_ON_GUN,
     INSIGNIA,
     FIXED_EMBLEM,
     FIXED_INSCRIPTION)


class Insignia(object):

    class NodeNames(object):
        SINGLE = 'G'
        DUAL_LEFT = 'G_L'
        DUAL_RIGHT = 'G_R'
        ALL = (SINGLE, DUAL_LEFT, DUAL_RIGHT)

    class Types(object):
        SINGLE = 'gunInsignia'
        DUAL_LEFT = 'gunInsigniaL'
        DUAL_RIGHT = 'gunInsigniaR'
        ALL = (SINGLE, DUAL_LEFT, DUAL_RIGHT)

    class Indexes(object):
        SINGLE = -1
        DUAL_LEFT = -2
        DUAL_RIGHT = -3
        ALL = (SINGLE, DUAL_LEFT, DUAL_RIGHT)


class ModelStickers(object):

    def __init__(self, spaceID, componentIdx, stickerPacks, vDesc, emblemSlots):
        self.__componentIdx = componentIdx
        self.__stickerPacks = stickerPacks
        for slot in emblemSlots:
            if slot.type in self.__stickerPacks:
                stickerPackTuple = self.__stickerPacks[slot.type]
                for stickerPack in stickerPackTuple:
                    stickerPack.bind(componentIdx, slot)

        self.__model = None
        self.__partIdx = None
        self.__toPartRootMatrix = math_utils.createIdentityMatrix()
        self.__parentNode = None
        self.__isDamaged = False
        self.__modelComponentLink = None
        self.__partIdxOverriden = False
        self.__stickerModel = BigWorld.WGStickerModel(spaceID)
        self.__stickerModel.setLODDistance(vDesc.type.emblemsLodDist)
        return

    def __destroy__(self):
        self.__isLoadingClanEmblems = False
        self.detachStickers()

    @property
    def partIdx(self):
        return self.__partIdx

    @property
    def partIdxOverriden(self):
        return self.__partIdxOverriden

    def attachStickers(self, model, partIdx, parentNode, isDamaged, toPartRootMatrix=None):
        self.detachStickers()
        self.__model = model
        self.__partIdx = partIdx
        if toPartRootMatrix is not None:
            self.__toPartRootMatrix = toPartRootMatrix
        self.__parentNode = parentNode
        self.__isDamaged = isDamaged
        self.__stickerModel.setupSuperModel(self.__model, self.__toPartRootMatrix)
        self.__parentNode.attach(self.__stickerModel)
        stickerPacks = set()
        for stickerPackTuple in viewvalues(self.__stickerPacks):
            stickerPacks.update(stickerPackTuple)

        for stickerPack in stickerPacks:
            stickerPack.attach(self.__componentIdx, self.__stickerModel, isDamaged)

        return

    def attachInsigniaSticker(self, modelLink, partIdx, offsetToRootMatrix):
        self.__modelComponentLink = modelLink
        self.__model = modelLink.getRootSuperModel()
        self.__partIdx = partIdx
        self.__toPartRootMatrix = math_utils.createIdentityMatrix()
        self.__partIdxOverriden = True
        self.__stickerModel.setupSuperModel(self.__model, self.__toPartRootMatrix)
        modelLink.attachToCompound(self.__stickerModel)
        insigniaStickerPacks = set(self.__stickerPacks[SlotTypes.INSIGNIA] + self.__stickerPacks[SlotTypes.INSIGNIA_ON_GUN])
        for insigniaStickerPack in insigniaStickerPacks:
            insigniaStickerPack.attach(self.__componentIdx, self.__stickerModel, self.__isDamaged, offsetToRootMatrix)

    def detachStickers(self):
        if self.__model is None:
            return
        else:
            if self.__stickerModel.attached:
                if self.__parentNode is not None:
                    self.__parentNode.detach(self.__stickerModel)
                if self.__modelComponentLink:
                    self.__modelComponentLink.detachFromCompound(self.__stickerModel)
            for stickerPackTuple in viewvalues(self.__stickerPacks):
                for stickerPack in stickerPackTuple:
                    stickerPack.detach(self.__componentIdx, self.__stickerModel)

            self.__stickerModel.clear()
            self.__model = None
            self.__partIdx = None
            self.__parentNode = None
            self.__modelComponentLink = None
            self.__partIdxOverriden = False
            return

    def bindReceiver(self, receiverId):
        if receiverId != GpuDecals.INVALID_BLOCK_IDX:
            self.__stickerModel.setReceiverId(receiverId)

    def unbindReceiver(self):
        self.__stickerModel.resetReceiverId()

    def addDamageSticker(self, stickerID, data):
        return 0 if self.__model is None else self.__stickerModel.addDamageSticker(stickerID, data.segStart, data.segEnd)

    def delDamageSticker(self, handle):
        if self.__model is not None:
            self.__stickerModel.delSticker(handle)
        return

    def updateClanSticker(self):
        clanStickerPackTuple = self.__stickerPacks[SlotTypes.CLAN]
        if self.__model is not None:
            for clanStickerPack in clanStickerPackTuple:
                clanStickerPack.detach(self.__componentIdx, self.__stickerModel)
                clanStickerPack.attach(self.__componentIdx, self.__stickerModel, self.__isDamaged)

        return

    def updateInsigniaSticker(self):
        insigniaStickerPacks = set(self.__stickerPacks[SlotTypes.INSIGNIA] + self.__stickerPacks[SlotTypes.INSIGNIA_ON_GUN])
        if self.__model is not None:
            for insigniaStickerPack in insigniaStickerPacks:
                insigniaStickerPack.detach(self.__componentIdx, self.__stickerModel)
                insigniaStickerPack.update(self.__componentIdx)
                insigniaStickerPack.attach(self.__componentIdx, self.__stickerModel, self.__isDamaged)

        return

    def setAlpha(self, stickersAlpha):
        self.__stickerModel.setAlpha(stickersAlpha)


class ComponentStickers(object):

    def __init__(self, stickers, damageStickers, alpha):
        self.stickers = stickers
        self.damageStickers = damageStickers
        self.alpha = alpha


DamageStickerData = typing.NamedTuple('DamageStickerData', (('componentIdx', int),
 ('segStart', Math.Vector3),
 ('segEnd', Math.Vector3),
 ('caliber', float),
 ('hitType', int),
 ('shellType', int)))

def resizeSegment(segStart, segEnd, segLength):
    segment = segEnd - segStart
    segLen = segLength if segLength else segment.lengthSquared
    if segLen != 0:
        segStart -= 0.25 * segment / math.sqrt(segLen)
    return (segStart, segEnd)


class DamageSticker(object):

    def __init__(self, stickerID, handle, data):
        self.stickerID = stickerID
        self.handle = handle
        self.data = data


class StickerPack(object):
    _ALLOWED_PART_IDX = ()

    def __init__(self, vDesc, outfit):
        self._outfit = outfit
        self._data = {idx:[] for idx in self._ALLOWED_PART_IDX}
        self._handles = {idx:{} for idx in self._ALLOWED_PART_IDX}

    def getData(self, componentIdx):
        return self._data[componentIdx]

    def bind(self, componentIdx, componentSlot):
        raise NotImplementedError

    def attach(self, componentIdx, stickerModel, isDamaged, offsetToRootMatrix=None):
        if not self._isValidComponentIdx(componentIdx):
            return
        params = self._data[componentIdx]
        for idx, param in enumerate(params):
            slot, sticker, emissionParams = param
            if not sticker or slot.hideIfDamaged and isDamaged:
                continue
            texName, bumpTexName, _ = sticker
            if texName == '' and not self._useTexture():
                continue
            sizes = self._getStickerSize(slot)
            stickerAttributes = self._getStickerAttributes(slot, sticker)
            rayStart = offsetToRootMatrix.applyPoint(slot.rayStart) if offsetToRootMatrix else slot.rayStart
            rayEnd = offsetToRootMatrix.applyPoint(slot.rayEnd) if offsetToRootMatrix else slot.rayEnd
            sizes = sizes * offsetToRootMatrix.scale.z if offsetToRootMatrix else sizes
            handle = stickerModel.addSticker(texName, bumpTexName, rayStart, rayEnd, sizes, slot.rayUp, stickerAttributes, emissionParams)
            self._handles[componentIdx][idx] = handle

    def detach(self, componentIdx, stickerModel):
        if not self._isValidComponentIdx(componentIdx):
            return
        for handle in self._handles[componentIdx]:
            stickerModel.delSticker(handle)

        self._handles = {idx:{} for idx in self._ALLOWED_PART_IDX}

    def _isValidComponentIdx(self, componentIdx):
        return componentIdx in self._ALLOWED_PART_IDX

    def _useTexture(self):
        return False

    def _getStickerSize(self, slot):
        return Math.Vector2(slot.size, slot.size)

    def _getStickerAttributes(self, slot, sticker):
        stickerAttributes = 0
        if slot.isMirrored and sticker.mirror:
            stickerAttributes |= StickerAttributes.IS_MIRRORED
        if slot.isUVProportional:
            stickerAttributes |= StickerAttributes.IS_UV_PROPORTIONAL
        return stickerAttributes


class FixedEmblemStickerPack(StickerPack):
    _ALLOWED_PART_IDX = (TankPartIndexes.HULL, TankPartIndexes.TURRET, TankPartIndexes.GUN)

    def bind(self, componentIdx, componentSlot):
        if not self._isValidComponentIdx(componentIdx):
            return
        else:
            params = self._data[componentIdx]
            stickerParam = self._getDefaultParams(componentSlot.emblemId)
            params.append(_StickerSlotPair(componentSlot, stickerParam, None))
            return

    def _getDefaultParams(self, stickerID):
        item = items.vehicles.g_cache.customization20().decals.get(stickerID)
        return (None, None) if item is None else _TextureParams(item.texture, '', item.canBeMirrored)


class EmblemStickerPack(StickerPack):
    _ALLOWED_PART_IDX = (TankPartIndexes.HULL, TankPartIndexes.TURRET, TankPartIndexes.GUN)

    def bind(self, componentIdx, componentSlot):
        if not self._isValidComponentIdx(componentIdx):
            return
        else:
            container = self._outfit.getContainer(componentIdx)
            slot = container.slotFor(GUI_ITEM_TYPE.EMBLEM)
            params = self._data[componentIdx]
            slotIdx = len(params)
            intCD = slot.getItemCD(slotIdx)
            if intCD:
                item = getItemByCompactDescr(intCD)
                stickerParam = self.__convertToParams(item)
                emissionParams = getEmissionParams(item)
            else:
                stickerParam = None
                emissionParams = None
            params.append(_StickerSlotPair(componentSlot, stickerParam, emissionParams))
            return

    def __convertToParams(self, item):
        return _TextureParams(item.texture, '', item.canBeMirrored)


class FixedInscriptionStickerPack(FixedEmblemStickerPack):
    _ALLOWED_PART_IDX = (TankPartIndexes.HULL, TankPartIndexes.TURRET, TankPartIndexes.GUN)

    def _getStickerSize(self, slot):
        return Math.Vector2(slot.size, slot.size * 0.5)

    def _getStickerAttributes(self, slot, sticker):
        stickerAttributes = super(FixedInscriptionStickerPack, self)._getStickerAttributes(slot, sticker)
        return stickerAttributes | StickerAttributes.IS_INSCRIPTION


class InscriptionStickerPack(StickerPack):
    _ALLOWED_PART_IDX = (TankPartIndexes.HULL, TankPartIndexes.TURRET, TankPartIndexes.GUN)

    def bind(self, componentIdx, componentSlot):
        if not self._isValidComponentIdx(componentIdx):
            return
        else:
            container = self._outfit.getContainer(componentIdx)
            slot = container.slotFor(GUI_ITEM_TYPE.INSCRIPTION)
            params = self._data[componentIdx]
            slotIdx = len(params)
            intCD = slot.getItemCD(slotIdx)
            stickerParam = None
            emissionParams = None
            if intCD:
                item = getItemByCompactDescr(intCD)
                if hasattr(item, 'type') and item.type == DecalType.INSCRIPTION:
                    stickerParam = self._convertToParams(item)
                    emissionParams = getEmissionParams(item)
            params.append(_StickerSlotPair(componentSlot, stickerParam, emissionParams))
            return

    def _convertToParams(self, item):
        return _TextureParams(item.texture, '', item.canBeMirrored)

    def _getStickerSize(self, slot):
        return Math.Vector2(slot.size, slot.size * 0.5)

    def _getStickerAttributes(self, slot, sticker):
        stickerAttributes = super(InscriptionStickerPack, self)._getStickerAttributes(slot, sticker)
        return stickerAttributes | StickerAttributes.IS_INSCRIPTION


class PersonalNumStickerPack(StickerPack):
    _ALLOWED_PART_IDX = (TankPartIndexes.HULL, TankPartIndexes.TURRET, TankPartIndexes.GUN)

    def bind(self, componentIdx, componentSlot):
        if not self._isValidComponentIdx(componentIdx):
            return
        else:
            container = self._outfit.getContainer(componentIdx)
            slot = container.slotFor(GUI_ITEM_TYPE.PERSONAL_NUMBER)
            params = self._data[componentIdx]
            slotIdx = len(params)
            component = slot.getComponent(slotIdx)
            intCD = slot.getItemCD(slotIdx)
            stickerParam = None
            if intCD:
                item = getItemByCompactDescr(intCD)
                if component and item.itemType == CustomizationType.PERSONAL_NUMBER:
                    stickerParam = self._convertToParams(item, component)
            params.append(_StickerSlotPair(componentSlot, stickerParam, None))
            return

    def _convertToParams(self, item, component):
        return _PersonalNumberTexParams(textureName=item.fontInfo.texture, textureMap=item.fontInfo.alphabet, text=component.number, fontMask=item.fontInfo.mask, digitsCount=item.digitsCount)

    def _getStickerSize(self, slot):
        return Math.Vector2(slot.size, slot.size * 0.5)

    def attach(self, componentIdx, stickerModel, isDamaged, offsetToRootMatrix=None):
        if not self._isValidComponentIdx(componentIdx):
            return
        params = self._data[componentIdx]
        for idx, param in enumerate(params):
            slot, sticker, _ = param
            if not sticker or slot.hideIfDamaged and isDamaged:
                continue
            if sticker.textureName == '' and not self._useTexture():
                continue
            sizes = self._getStickerSize(slot)
            handle = stickerModel.addCounterSticker((sticker.textureName,
             sticker.textureMap,
             sticker.text,
             slot.rayStart,
             slot.rayEnd,
             sizes,
             slot.rayUp,
             sticker.fontMask,
             1,
             sticker.digitsCount,
             True))
            self._handles[componentIdx][idx] = handle


class ClanStickerPack(StickerPack):
    _ALLOWED_PART_IDX = (TankPartIndexes.HULL, TankPartIndexes.TURRET, TankPartIndexes.GUN)
    _NO_CLAN_ID = 0
    lobbyContext = dependency.descriptor(ILobbyContext)

    def __init__(self, vDesc, clanId=_NO_CLAN_ID):
        super(ClanStickerPack, self).__init__(vDesc, None)
        self._clanId = clanId
        return

    def setClanId(self, clanId):
        clanId = clanId or self._NO_CLAN_ID
        if self._clanId == clanId:
            return False
        self._clanId = clanId
        return True

    def bind(self, componentIdx, componentSlot):
        self._data[componentIdx].append(_StickerSlotPair(componentSlot, _TextureParams('', '', False), None))
        return

    def attach(self, componentIdx, stickerModel, isDamaged, offsetToRootMatrix=None):
        if IS_EDITOR:
            self.__onClanEmblemLoaded(None, None, componentIdx, stickerModel, isDamaged)
            return
        elif not self._isValidComponentIdx(componentIdx):
            return
        elif not self._data[componentIdx]:
            return
        else:
            if not IS_EDITOR:
                replayCtrl = BattleReplay.g_replayCtrl
                if replayCtrl.isPlaying and replayCtrl.isOffline:
                    return
            serverSettings = self.lobbyContext.getServerSettings()
            if serverSettings is not None and serverSettings.roaming.isInRoaming():
                return
            accountRep = _getAccountRepository()
            if not accountRep:
                LOG_WARNING('Failed to attach clan sticker to the vehicle - account repository is not initialized')
                return
            fileCache = accountRep.customFilesCache
            fileServerSettings = accountRep.fileServerSettings
            clanEmblems = fileServerSettings.get('clan_emblems')
            if clanEmblems is None:
                return
            try:
                url = clanEmblems['url_template'] % self._clanId
            except Exception:
                LOG_ERROR('Failed to attach stickers to the vehicle - server returned incorrect url format: %s' % clanEmblems['url_template'])
                return

            clanCallback = stricted_loading.makeCallbackWeak(self.__onClanEmblemLoaded, componentIdx=componentIdx, stickerModel=weakref.proxy(stickerModel), isDamaged=isDamaged)
            fileCache.get(url, clanCallback)
            return

    def _isValidComponentIdx(self, componentIdx):
        return super(ClanStickerPack, self)._isValidComponentIdx(componentIdx) if IS_EDITOR else self._clanId != ClanStickerPack._NO_CLAN_ID and super(ClanStickerPack, self)._isValidComponentIdx(componentIdx)

    def _useTexture(self):
        return False if IS_EDITOR else True

    def __onClanEmblemLoaded(self, _, data, componentIdx, stickerModel, isDamaged):
        if not IS_EDITOR:
            if data is None:
                return
            if imghdr.what(None, data) is None:
                return
            stickerModel.setTextureData(data)
        super(ClanStickerPack, self).attach(componentIdx, stickerModel, isDamaged)
        return


class InsigniaStickerPack(StickerPack):
    _ALLOWED_PART_IDX = (TankPartIndexes.HULL, TankPartIndexes.TURRET) + Insignia.Indexes.ALL
    _NO_INSIGNIA_RANK = 0

    def __init__(self, vDesc, outfit, insigniaRank):
        super(InsigniaStickerPack, self).__init__(vDesc, outfit)
        self._insigniaRank = insigniaRank
        self._customizationNationID = vDesc.type.customizationNationID
        self._useCustomInsignia = False
        self._useOldInsignia = True

    def setInsigniaRank(self, insigniaRank):
        if self._insigniaRank == insigniaRank:
            return False
        self._insigniaRank = insigniaRank
        return True

    def bind(self, componentIdx, componentSlot):
        params = self._data[componentIdx]
        slotIdx = len(params)
        if componentIdx in Insignia.Indexes.ALL:
            if IS_EDITOR:
                defaultParams = _TextureParams('', '', False)
                item = items.vehicles.g_cache.customization20().insignias.get(componentSlot.edResourceId)
                stickerParam = defaultParams if item is None else self._convertToInsignia(item)
            else:
                container = self._outfit.getContainer(TankPartIndexes.GUN)
                slot = container.slotFor(GUI_ITEM_TYPE.INSIGNIA)
                intCD = slot.getItemCD(slotIdx)
                if intCD:
                    item = getItemByCompactDescr(intCD)
                    stickerParam = self._convertToInsignia(item)
                    self._useCustomInsignia = True
                else:
                    stickerParam = self._getDefaultParams()
        else:
            container = self._outfit.getContainer(componentIdx)
            slot = container.slotFor(GUI_ITEM_TYPE.INSIGNIA)
            intCD = slot.getItemCD(slotIdx)
            if intCD:
                item = getItemByCompactDescr(intCD)
                stickerParam = self._convertToCounter(item)
                self._useOldInsignia = False
            else:
                stickerParam = None
        params.append(_StickerSlotPair(componentSlot, stickerParam, None))
        return

    def attach(self, componentIdx, stickerModel, isDamaged, offsetToRootMatrix=None):
        if not self._isValidComponentIdx(componentIdx):
            return
        if componentIdx in Insignia.Indexes.ALL:
            if self._useOldInsignia or self._useCustomInsignia:
                super(InsigniaStickerPack, self).attach(componentIdx, stickerModel, isDamaged, offsetToRootMatrix)
            return
        params = self._data[componentIdx]
        for idx, param in enumerate(params):
            slot, sticker, _ = param
            if not sticker or slot.hideIfDamaged and isDamaged:
                continue
            size = self._getStickerSize(slot)
            value = _INSIGNIA_LETTER * self._insigniaRank
            handle = stickerModel.addCounterSticker((sticker.atlas,
             sticker.alphabet,
             value,
             slot.rayStart,
             slot.rayEnd,
             size,
             slot.rayUp,
             '',
             1,
             3,
             True))
            self._handles[componentIdx][idx] = handle

    def update(self, componentIdx):
        if not self._isValidComponentIdx(componentIdx):
            return
        params = self._data.pop(componentIdx, [])
        self._data[componentIdx] = []
        for param in params:
            slot, _, _ = param
            self.bind(componentIdx, slot)

    def _isValidComponentIdx(self, componentIdx):
        return False if self._insigniaRank == self._NO_INSIGNIA_RANK else super(InsigniaStickerPack, self)._isValidComponentIdx(componentIdx)

    def _getDefaultParams(self):
        defaultParams = _TextureParams('', '', False)
        defaultInsignia = items.vehicles.g_cache.customization20().defaultInsignias.get(self._customizationNationID)
        if defaultInsignia is None:
            return defaultParams
        else:
            item = items.vehicles.g_cache.customization20().insignias.get(defaultInsignia)
            return defaultParams if item is None else self._convertToInsignia(item)

    def _getStickerAttributes(self, slot, sticker):
        stickerAttributes = StickerAttributes.DOUBLESIDED
        if slot.applyToFabric:
            stickerAttributes |= StickerAttributes.APPLY_TO_FABRIC
        return stickerAttributes | super(InsigniaStickerPack, self)._getStickerAttributes(slot, sticker)

    def _convertToInsignia(self, item):
        constantPart, delimiterPart, changeablePart = item.texture.rpartition('_')
        _, dotPart, extensionPart = changeablePart.partition('.')
        textureName = constantPart + delimiterPart + str(self._insigniaRank) + dotPart + extensionPart
        return _TextureParams(textureName, '', item.canBeMirrored)

    def _convertToCounter(self, item):
        return _CounterParams(item.atlas, item.alphabet, item.canBeMirrored)


class DebugStickerPack(StickerPack):
    _ALLOWED_PART_IDX = TankPartIndexes.ALL + Insignia.Indexes.ALL

    def bind(self, componentIdx, componentSlot):
        if not self._isValidComponentIdx(componentIdx):
            return
        else:
            params = self._data[componentIdx]
            stickerParam = _TextureParams(DEBUG_STICKER_TEXTURE, '', True)
            params.append(_StickerSlotPair(componentSlot, stickerParam, None))
            return

    def setClanId(self, clanId):
        pass

    def setInsigniaRank(self, insigniaRank):
        pass

    def _getStickerSize(self, slot):
        return Math.Vector2(slot.size, slot.size * 0.5) if slot.type in (SlotTypes.INSCRIPTION, SlotTypes.FIXED_INSCRIPTION) else super(DebugStickerPack, self)._getStickerSize(slot)

    def _getStickerAttributes(self, slot, sticker):
        stickerAttributes = super(DebugStickerPack, self)._getStickerAttributes(slot, sticker)
        if slot.type in (SlotTypes.INSIGNIA, SlotTypes.INSIGNIA_ON_GUN):
            stickerAttributes |= StickerAttributes.DOUBLESIDED
            if slot.applyToFabric:
                stickerAttributes |= StickerAttributes.APPLY_TO_FABRIC
        return stickerAttributes


class VehicleStickers(object):

    def setClanID(self, clanID):
        clanStickerPackTuple = self.__stickerPacks[SlotTypes.CLAN]
        for clanStickerPack in clanStickerPackTuple:
            if clanStickerPack.setClanId(clanID):
                for componentStickers in viewvalues(self.__stickers):
                    componentStickers.stickers.updateClanSticker()

    def setInsigniaRank(self, insigniaRank):
        self.__currentInsigniaRank = insigniaRank
        insigniaStickerPacks = set(self.__stickerPacks[SlotTypes.INSIGNIA] + self.__stickerPacks[SlotTypes.INSIGNIA_ON_GUN])
        for insigniaStickerPack in insigniaStickerPacks:
            if insigniaStickerPack.setInsigniaRank(insigniaRank):
                for componentStickers in viewvalues(self.__stickers):
                    componentStickers.stickers.updateInsigniaSticker()

    def __setAlpha(self, alpha):
        multipliedAlpha = alpha * self.__defaultAlpha
        for componentStickers in viewvalues(self.__stickers):
            actualAlpha = multipliedAlpha if self.__show else 0.0
            componentStickers.stickers.setAlpha(actualAlpha)
            componentStickers.alpha = multipliedAlpha

    alpha = property(lambda self: self.__stickers[TankPartNames.HULL].alpha, __setAlpha)

    def __setShow(self, show):
        self.__show = show
        for componentStickers in viewvalues(self.__stickers):
            alpha = componentStickers.alpha if show else 0.0
            componentStickers.stickers.setAlpha(alpha)

    show = property(lambda self: self.__show, __setShow)

    def __init__(self, spaceID, go, vehicleDesc, insigniaRank=0, outfit=None, currentModelsSet=None):
        self.__defaultAlpha = vehicleDesc.type.emblemsAlpha
        self.__show = True
        self.__animateGunInsignia = vehicleDesc.gun.animateEmblemSlots
        self.__currentInsigniaRank = insigniaRank
        self.__go = go
        self.__vDesc = vehicleDesc
        self.__componentNames = [(TankPartNames.HULL, TankPartNames.HULL), (TankPartNames.TURRET, TankPartNames.TURRET), (TankPartNames.GUN, TankNodeNames.GUN_INCLINATION)]
        if outfit is None:
            outfit = Outfit(vehicleCD=vehicleDesc.makeCompactDescr())
        modelsSet = currentModelsSet if IS_EDITOR else outfit.modelsSet
        componentSlots = self._createComponentSlots(vehicleDesc, vehicleDesc.turret.showEmblemsOnGun, modelsSet)
        if not isUseDebugStickers():
            self.__stickerPacks = self._createStickerPacks(vehicleDesc, outfit, insigniaRank)
        else:
            self.__stickerPacks = self._createDebugStickerPacks(vehicleDesc, outfit, insigniaRank)
        self.__childPartDamageStickers = {}
        self.__parametrizedDamageStickers = {}
        self.__pendingParametrizedDamageStickers = {}
        self.__stickers = {}
        for componentName, emblemSlots in componentSlots:
            if componentName == Insignia.Types.SINGLE:
                componentIdx = Insignia.Indexes.SINGLE
            elif componentName == Insignia.Types.DUAL_LEFT:
                componentIdx = Insignia.Indexes.DUAL_LEFT
            elif componentName == Insignia.Types.DUAL_RIGHT:
                componentIdx = Insignia.Indexes.DUAL_RIGHT
            else:
                componentIdx = TankPartNames.getIdx(componentName)
            modelStickers = ModelStickers(spaceID, componentIdx, self.__stickerPacks, vehicleDesc, emblemSlots)
            self.__stickers[componentName] = ComponentStickers(modelStickers, {}, 1.0)

        return

    def getCurrentInsigniaRank(self):
        return self.__currentInsigniaRank

    def getStickerPack(self, packType):
        return self.__stickerPacks[packType]

    def attach(self, compoundModel, isDamaged, showDamageStickers, isDetachedTurret=False, attachChildPart=False, collisionComponent=None):
        stickerSystem = CGF.getSystem(self.__go.spaceID, VehicleStickersSystem)
        for componentName, attachNodeName in self.__componentNames:
            partIdx = DetachedTurretPartNames.getIdx(componentName) if isDetachedTurret else TankPartNames.getIdx(componentName)
            node = compoundModel.node(attachNodeName)
            if node is None:
                continue
            if partIdx is None:
                node = compoundModel.node(componentName + ('_normal' if not isDamaged else '_destroyed'))
                partIdx = compoundModel.findPartHandleByNode(node)
            geometryLink = compoundModel.getPartGeometryLink(partIdx)
            receiverId = stickerSystem.getReceiverId(self.__go, partIdx)
            componentStickers = self.__stickers[componentName]
            componentStickers.stickers.attachStickers(geometryLink, partIdx, node, isDamaged)
            componentStickers.stickers.bindReceiver(receiverId)
            if showDamageStickers:
                for damageSticker in viewvalues(componentStickers.damageStickers):
                    if damageSticker.handle is not None:
                        componentStickers.stickers.delDamageSticker(damageSticker.handle)
                        damageSticker.handle = None
                        LOG_WARNING('Adding %s damage sticker to occupied slot' % componentName)
                    damageSticker.handle = componentStickers.stickers.addDamageSticker(damageSticker.stickerID, damageSticker.data)

        if showDamageStickers and attachChildPart:
            for code, sticker in self.__childPartDamageStickers.items():
                if sticker.handle is not None:
                    sticker.handle.destroy()
                sticker.handle = self.__addDamageStickerGO(code, sticker.stickerID, sticker.data, self.__go.spaceID)

        gunPartIdx = DetachedTurretPartIndexes.GUN if isDetachedTurret else TankPartIndexes.GUN
        gunGeometry = compoundModel.getPartGeometryLink(gunPartIdx)
        gunReceiverId = stickerSystem.getReceiverId(self.__go, gunPartIdx)
        for key in set(Insignia.Types.ALL) & set(self.__stickers.keys()):
            gunNode, toPartRoot = self.__getInsigniaAttachNode(key, isDamaged, compoundModel)
            if gunNode is None:
                return
            componentStickers = self.__stickers[key]
            componentStickers.stickers.attachStickers(gunGeometry, gunPartIdx, gunNode, isDamaged, toPartRoot)
            componentStickers.stickers.bindReceiver(gunReceiverId)

        if collisionComponent:
            for code, sticker in self.__parametrizedDamageStickers.items():
                prefabEffIndex, hitType = resolveDamageStickerPrefab(sticker.stickerID, sticker.data.hitType)
                self.__addParametrizedDamageSticker(code, prefabEffIndex, hitType, sticker.data, collisionComponent, True, False)

        return

    def detach(self):
        for componentStickers in viewvalues(self.__stickers):
            componentStickers.stickers.detachStickers()
            for dmgSticker in viewvalues(componentStickers.damageStickers):
                dmgSticker.handle = None

        for dmgSticker in viewvalues(self.__childPartDamageStickers):
            if dmgSticker.handle:
                dmgSticker.handle.destroy()
            dmgSticker.handle = None

        for sticker in viewvalues(self.__parametrizedDamageStickers):
            if sticker is not None and sticker.handle is not None:
                self.__delParametrizedDamageSticker(sticker.handle)
                sticker.handle = None

        return

    def attachInsigniaReceiverStickers(self, vehiclePart, modelLink, offsetToRootMatrix, componentID):
        if vehiclePart in self.__stickers:
            componentStickers = self.__stickers[vehiclePart]
            componentStickers.stickers.detachStickers()
            componentStickers.stickers.attachInsigniaSticker(modelLink, 0, offsetToRootMatrix)
            componentStickers.stickers.bindReceiver(componentID)

    def bindReceiver(self, partIdx, receiverId):
        for componentStickers in viewvalues(self.__stickers):
            if componentStickers.stickers.partIdx == partIdx and not componentStickers.stickers.partIdxOverriden:
                componentStickers.stickers.bindReceiver(receiverId)

    def unbindReceiver(self, partIdx):
        for componentStickers in viewvalues(self.__stickers):
            if componentStickers.stickers.partIdx == partIdx and not componentStickers.stickers.partIdxOverriden:
                componentStickers.stickers.unbindReceiver()

    def addDamageSticker(self, code, stickerID, prefabEffIndex, data, collisionComponent, isCompositionReady, isActive):
        prefabEffIndex, hitType = resolveDamageStickerPrefab(prefabEffIndex, data.hitType)
        if prefabEffIndex != INVALID_EFFECT_INDEX and hitType != VEHICLE_HIT_EFFECT.INVALID:
            self.__addParametrizedDamageSticker(code, prefabEffIndex, hitType, data, collisionComponent, isCompositionReady, isActive)
            return
        elif data.componentIdx > collisionComponent.maxStaticPartIndex:
            self.__addChildPartDamageSticker(code, stickerID, data, collisionComponent.spaceID)
            return
        else:
            componentName = TankPartIndexes.getName(data.componentIdx)
            if not componentName:
                return
            componentStickers = self.__stickers.get(componentName)
            if componentStickers is None or code in componentStickers.damageStickers:
                return
            handle = componentStickers.stickers.addDamageSticker(stickerID, data)
            componentStickers.damageStickers[code] = DamageSticker(stickerID, handle, data)
            return

    def delDamageSticker(self, code):
        for componentStickers in viewvalues(self.__stickers):
            damageSticker = componentStickers.damageStickers.pop(code, None)
            if damageSticker is not None:
                if damageSticker.handle is not None:
                    componentStickers.stickers.delDamageSticker(damageSticker.handle)
                return

        childPartSticker = self.__childPartDamageStickers.pop(code, None)
        if childPartSticker is not None:
            childPartSticker.handle.destroy()
        data = self.__parametrizedDamageStickers.pop(code, None)
        if data is not None and data.handle is not None:
            self.__delParametrizedDamageSticker(data.handle)
        return

    @classmethod
    def _createComponentSlots(cls, vehicleDesc, showEmblemsOnGun, modelsSet):
        showEmblemsOnGun = vehicleDesc.turret.showEmblemsOnGun
        skipDefault = cls._hasModelsSetClanSlots(vehicleDesc, modelsSet)
        componentSlots = ((TankPartNames.HULL, cls._filterClanEmblems(vehicleDesc.hull.emblemSlots, modelsSet, skipDefault)), (TankPartNames.GUN if showEmblemsOnGun else TankPartNames.TURRET, cls._filterClanEmblems(vehicleDesc.turret.emblemSlots, modelsSet, skipDefault)), (TankPartNames.TURRET if showEmblemsOnGun else TankPartNames.GUN, cls._filterClanEmblems([ slot for slot in vehicleDesc.gun.emblemSlots if slot.type != 'insigniaOnGun' ], modelsSet, skipDefault)))
        gunSlots = cls._createGunSlots(vehicleDesc, modelsSet)
        if gunSlots:
            componentSlots += gunSlots
        return componentSlots

    @classmethod
    def _hasModelsSetClanSlots(cls, vehicleDesc, modelsSet):
        if modelsSet == '':
            modelsSet = SLOT_DEFAULT_ALLOWED_MODEL
        return any((slot.type == 'clan' and modelsSet in slot.compatibleModels for slot in chain(vehicleDesc.hull.emblemSlots, vehicleDesc.turret.emblemSlots, vehicleDesc.gun.emblemSlots)))

    @classmethod
    def _filterClanEmblems(cls, emblemSlots, modelsSet, skipDefault=False):
        clanSlots = []
        nonClanSlots = []
        for slot in emblemSlots:
            if slot.type == 'clan':
                clanSlots.append(slot)
            nonClanSlots.append(slot)

        filteredSlots = []
        for slot in clanSlots:
            if modelsSet is not None:
                if modelsSet == '':
                    modelsSet = SLOT_DEFAULT_ALLOWED_MODEL
                if modelsSet in slot.compatibleModels:
                    filteredSlots.append(slot)

        if not filteredSlots and not skipDefault:
            for slot in clanSlots:
                if not slot.compatibleModels:
                    filteredSlots.append(slot)

        return nonClanSlots + filteredSlots

    @classmethod
    def _createGunSlots(cls, vehicleDesc, modelsSet):
        gunEmblemSlots = vehicleDesc.gun.emblemSlots
        compatibleGunSlots = []
        if modelsSet:
            for gSlot in gunEmblemSlots:
                if modelsSet in gSlot.compatibleModels:
                    compatibleGunSlots.append(gSlot)

        if not compatibleGunSlots:
            for gSlot in gunEmblemSlots:
                if not gSlot.compatibleModels:
                    compatibleGunSlots.append(gSlot)

        if vehicleDesc.gun.multiGun and len(vehicleDesc.gun.multiGun) == 2:
            slotsCount = len(compatibleGunSlots)
            if slotsCount >= 2:
                midIndex = slotsCount // 2
                i = slotsCount - 1
                secondHalf = []
                while i >= midIndex:
                    secondHalf.append(compatibleGunSlots.pop())
                    i = i - 1

                return ((Insignia.Types.DUAL_LEFT, compatibleGunSlots), (Insignia.Types.DUAL_RIGHT, secondHalf))
            if 'battle_royale' in vehicleDesc.type.tags:
                return ((Insignia.Types.SINGLE, compatibleGunSlots),)
            _logger.warning('Dual gun vehicle has less then two slots for marks on gun!')
        else:
            return ((Insignia.Types.SINGLE, compatibleGunSlots),)
        return None

    def _createStickerPacks(self, vehicleDesc, outfit, insigniaRank):
        insignias = InsigniaStickerPack(vehicleDesc, outfit, insigniaRank)
        return {SlotTypes.PLAYER: (EmblemStickerPack(vehicleDesc, outfit),),
         SlotTypes.FIXED_EMBLEM: (FixedEmblemStickerPack(vehicleDesc, outfit),),
         SlotTypes.INSCRIPTION: (InscriptionStickerPack(vehicleDesc, outfit), PersonalNumStickerPack(vehicleDesc, outfit)),
         SlotTypes.FIXED_INSCRIPTION: (FixedInscriptionStickerPack(vehicleDesc, outfit),),
         SlotTypes.INSIGNIA: (insignias,),
         SlotTypes.INSIGNIA_ON_GUN: (insignias,),
         SlotTypes.CLAN: (ClanStickerPack(vehicleDesc),)}

    def _createDebugStickerPacks(self, vehicleDesc, outfit, insigniaRank):
        debugStickerPack = DebugStickerPack(vehicleDesc, outfit)
        return {SlotTypes.PLAYER: (debugStickerPack,),
         SlotTypes.FIXED_EMBLEM: (debugStickerPack,),
         SlotTypes.INSCRIPTION: (debugStickerPack,),
         SlotTypes.FIXED_INSCRIPTION: (debugStickerPack,),
         SlotTypes.INSIGNIA: (debugStickerPack,),
         SlotTypes.INSIGNIA_ON_GUN: (debugStickerPack,),
         SlotTypes.CLAN: (debugStickerPack,)}

    def __getInsigniaAttachNode(self, insigniaType, isDamaged, compoundModel):
        if isDamaged:
            toPartRoot = math_utils.createIdentityMatrix()
            gunNode = compoundModel.node(TankPartNames.GUN)
        else:
            if self.__animateGunInsignia:
                idx = Insignia.Types.ALL.index(insigniaType)
                gunNode = compoundModel.node(Insignia.NodeNames.ALL[idx])
            else:
                gunNode = compoundModel.node(TankNodeNames.GUN_INCLINATION)
            if gunNode is None:
                return (None, None)
            toPartRoot = Math.Matrix(gunNode)
            toPartRoot.invert()
            toPartRoot.preMultiply(compoundModel.node(TankNodeNames.GUN_INCLINATION))
        return (gunNode, toPartRoot)

    def __addChildPartDamageSticker(self, code, stickerID, data, spaceID):
        sticker = self.__childPartDamageStickers.get(code)
        if sticker is not None and sticker.handle is not None:
            return
        else:
            go = self.__addDamageStickerGO(code, stickerID, data, spaceID)
            if go is not None:
                self.__childPartDamageStickers[code] = DamageSticker(stickerID, go, data)
            return

    @staticmethod
    def __addDamageStickerGO(code, stickerID, data, spaceID):
        childPartGO, _ = VehicleStickers.__getDamageStickerGoByNetworkId(code, spaceID)
        if childPartGO is None:
            _logger.info('[DamageSticker] Cannot find game object by network ID')
            return
        else:
            queue = CGF.CommandQueue(childPartGO.spaceID)
            childStickerGO = queue.createGameObject()
            queue.createComponent(childStickerGO, CGF.HierarchyComponent, childPartGO)
            queue.createComponent(childStickerGO, CGF.TransformComponent, Math.Matrix())
            queue.createComponent(childStickerGO, GenericComponents.DynamicDamageSticker, stickerID, data.segStart, data.segEnd, True)
            queue.activateGameObject(childStickerGO)
            return childStickerGO

    @staticmethod
    def __getDamageStickerGoByNetworkId(code, spaceID):
        networkID = DamageFromShotDecoder.getNetworkIDFromEncodedHitPoint(code)
        childPartGO = cgf_network.getGameObjectByNetworkID(spaceID, networkID)
        return (childPartGO, networkID) if childPartGO.valid else (None, networkID)

    def __getSlotGoByComponentIdx(self, componentIdx):
        componentName = TankPartIndexes.getName(componentIdx)
        componentName = TankPartNames.getActualNodeNameByPartName(componentName)
        if not componentName:
            _logger.error('Unable find componentName by id: %i', componentIdx)
            return None
        else:
            return GenericComponents.findSlot(self.__go, componentName)

    def __addParametrizedDamageSticker(self, code, prefabEffIndex, hitType, data, collisionComponent, isCompositionReady, isActive=False):
        stickerID = resolvePrefabStickerID(prefabEffIndex, hitType)
        if stickerID == INVALID_EFFECT_INDEX:
            return
        elif not isCompositionReady:
            self.__pendingParametrizedDamageStickers[code] = DamageSticker(prefabEffIndex, None, data)
            return
        else:
            curSticker = self.__parametrizedDamageStickers.get(code, None)
            if curSticker is not None and curSticker.handle is not None:
                return
            compIdx = data.componentIdx
            if compIdx < 0:
                return
            targetGo, networkID = (None, 0)
            if compIdx != TankPartIndexes.GUN:
                targetGo, networkID = VehicleStickers.__getDamageStickerGoByNetworkId(code, collisionComponent.spaceID)
            targetGoValid = targetGo is not None and targetGo.valid
            if targetGoValid:
                compIdx = collisionComponent.getPartIndexByGameObject(targetGo)
            if not targetGoValid:
                targetGo = self.__getSlotGoByComponentIdx(compIdx)
            if targetGo is None or not targetGo.valid:
                if networkID > 0:
                    self.__pendingParametrizedDamageStickers[code] = DamageSticker(prefabEffIndex, None, data)
                else:
                    _logger.error('Unable to find parametrized damage sticker target game object')
                return
            elif not collisionComponent.isAttachmentReady(compIdx):
                self.__pendingParametrizedDamageStickers[code] = DamageSticker(prefabEffIndex, None, data)
                return
            collisionResult = DamageFromShotDecoder.collideHitPoint(compIdx, data.segStart, data.segEnd, collisionComponent)
            if collisionResult is None:
                _logger.warning('Unable to add parametrized damage sticker. Collision result is None.')
                return
            uid = hash(code)
            hitPoint, hitDir, normal = collisionResult
            CGF.postEvent(collisionComponent.spaceID, game_events.AddDamageStickerEvent(uid, targetGo.uuid, hitPoint, hitDir, normal, game_events.GunShellInfo(data.caliber, data.shellType), hitType, isActive, stickerID))
            _logger.debug('Parametrized damage sticker add with uid: %i', uid)
            self.__parametrizedDamageStickers[code] = DamageSticker(prefabEffIndex, uid, data)
            return

    def __delParametrizedDamageSticker(self, uid):
        CGF.postEvent(self.__go.spaceID, game_events.RemoveDamageStickerEvent(uid))

    def processPendingDamageStickers(self, collisionComponent, isCompositionReady):
        if not isCompositionReady or not self.__pendingParametrizedDamageStickers:
            return
        pending = self.__pendingParametrizedDamageStickers
        self.__pendingParametrizedDamageStickers = {}
        for code, sticker in pending.items():
            prefabEffIndex, hitType = resolveDamageStickerPrefab(sticker.stickerID, sticker.data.hitType)
            self.__addParametrizedDamageSticker(code, prefabEffIndex, hitType, sticker.data, collisionComponent, isCompositionReady, False)


class VehicleStickersSystem(CGF.System):
    StickerActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(SlotMarkerComponent), CGF.ReactRw(GpuDecals.GpuDecalsReceiverComponent))
    StickerDeactivated = CGF.DeactivateReaction(CGF.GameObject, CGF.ReactRw(SlotMarkerComponent), CGF.ReactRw(GpuDecals.GpuDecalsReceiverComponent))
    ReceiverAccess = CGF.AccessReaction(CGF.Rw(GpuDecals.GpuDecalsReceiverComponent))
    Reactions = CGF.Reactions(StickerActivated, StickerDeactivated, ReceiverAccess)

    def update(self):
        for go, slot, receiver in self.reaction(self.StickerDeactivated):
            appearance = vehicle_composition.findParentVehicleAppearance(go)
            if appearance is not None:
                partIdx = TankPartNames.getIdx(slot.slotName)
                if appearance.vehicleStickers is not None:
                    appearance.vehicleStickers.unbindReceiver(partIdx)

        for go, slot, receiver in self.reaction(self.StickerActivated):
            appearance = vehicle_composition.findParentVehicleAppearance(go)
            if appearance is not None:
                partIdx = TankPartNames.getIdx(slot.slotName)
                if appearance.vehicleStickers is not None:
                    appearance.vehicleStickers.bindReceiver(partIdx, receiver.blockIdx)

        return

    def getReceiverId(self, gameObject, partIdx):
        if gameObject.valid:
            partGO = GenericComponents.findSlot(gameObject, TankPartIndexes.getName(partIdx))
            if partGO is not None and partGO:
                receiverAccess = self.reaction(self.ReceiverAccess)
                receiver = receiverAccess.find(partGO)
                if receiver is not None:
                    return receiver.blockIdx
        return GpuDecals.INVALID_BLOCK_IDX
