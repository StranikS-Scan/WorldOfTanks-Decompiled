# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/cgf_components/lobby_customization_components.py
from __future__ import absolute_import
import logging
import BigWorld
import CGF
import Math
import typing
from GenericComponents import AnimatorComponent
from cgf_script.registration import ComponentProperty, registerComponent
from constants import IS_EDITOR
from helpers import dependency
from helpers.CallbackDelayer import CallbackDelayer
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common.ho_constants import INVALID_TOY_ID
from holiday_ops_common.items import collectibles, holiday_ops
_logger = logging.getLogger(__name__)

@registerComponent
class NySlotComponent(object):
    editorTitle = 'Customization Slot'
    category = 'New Year'
    id = ComponentProperty(type=CGF.PropertyType.Int, editorName='ID', value=-1)
    toyType = ComponentProperty(type=CGF.PropertyType.String, editorName='Toy type', value='')
    hoverEffect = ComponentProperty(type=CGF.PropertyType.String, editorName='Hover effect', value='', annotations={'path': '*.seq'})
    defaultToy = ComponentProperty(type=CGF.PropertyType.Int, editorName='Default Toy', value=-1)


_CacheItem = typing.NamedTuple('CacheItem', [('gameObject', typing.Optional[CGF.GameObject]), ('nodes', typing.List[CGF.GameObject])])

@registerComponent
class NyToyInfoHandlerComponent(object):
    editorTitle = 'Toy Info Handler'
    category = 'New Year'
    type = ComponentProperty(type=CGF.PropertyType.String, editorName='Type', value='')
    showHighlight = ComponentProperty(type=CGF.PropertyType.Bool, editorName='Show highlight', value=True)


@registerComponent
class NyToyInfoComponent(object):
    editorTitle = 'Toy Info'
    category = 'New Year'
    type = ComponentProperty(type=CGF.PropertyType.String, editorName='Type', value='')


@registerComponent
class AppearanceDelayComponent(object):
    editorTitle = 'Appearance delay'
    category = 'New Year'
    delay = ComponentProperty(type=CGF.PropertyType.Float, editorName='Delay', value=0, annotations={'minMax': Math.Vector2(0, 10)})


@registerComponent
class HangEffectsOwner(object):
    editorTitle = 'Hanging effect owner'
    category = 'New Year'


class GraphicsPreference(object):
    DEFERRED = 'Deferred'
    FORWARD = 'Forward'
    ALL = (DEFERRED, FORWARD)


@registerComponent
class GraphicsPreferenceComponent(object):
    editorTitle = 'Graphics preference'
    category = 'New Year'
    graphicsPreset = ComponentProperty(type=CGF.PropertyType.String, value=GraphicsPreference.DEFERRED, annotations={'comboBox': {GraphicsPreference.DEFERRED: GraphicsPreference.DEFERRED,
                  GraphicsPreference.FORWARD: GraphicsPreference.FORWARD}})


@registerComponent
class NewYearTagComponent(object):
    editorTitle = 'NY Tag'
    category = 'New Year'
    tag = ComponentProperty(type=CGF.PropertyType.String, editorName='Tag', value='')


class LobbyCustomizableObjectsSystem(CGF.System):
    _hoController = dependency.descriptor(IHolidayOpsController)
    SlotActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(NySlotComponent))
    SlotDeactivated = CGF.DeactivateReaction(CGF.GameObject, CGF.ReactRw(NySlotComponent))
    GunEffectsActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(HangEffectsOwner))
    PreferencesActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(GraphicsPreferenceComponent))
    ToyInfoActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(NyToyInfoComponent))
    DelayActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(AppearanceDelayComponent))
    DelayDeactivated = CGF.DeactivateReaction(CGF.GameObject, CGF.ReactRw(AppearanceDelayComponent))
    SlotComponentAccess = CGF.AccessReaction(CGF.Ro(NySlotComponent))
    ToyInfoHandlerAccess = CGF.AccessReaction(CGF.Ro(NyToyInfoHandlerComponent))
    Reactions = CGF.Reactions(SlotActivated, SlotDeactivated, GunEffectsActivated, DelayActivated, DelayDeactivated, PreferencesActivated, ToyInfoActivated, ToyInfoHandlerAccess, SlotComponentAccess)

    def __init__(self):
        super(LobbyCustomizableObjectsSystem, self).__init__()
        self.__slotsCache = {}
        self.__callbacksCache = {}
        self.__installedToys = {}
        self.__noEffectNodeIds = set()
        self.__callbackDelayer = CallbackDelayer()
        self.__highlightGameObjects = []

    def onMappingLoaded(self):
        self.__installedToys.clear()
        self._hoController.setHangToyEffectEnabled(False)
        self._hoController.onUpdateSlots += self.updateSlots

    def onMappingUnloaded(self):
        self._hoController.onUpdateSlots -= self.updateSlots
        self.__slotsCache = {}
        self.__installedToys.clear()
        self.__noEffectNodeIds.clear()
        self.__clearToys()
        self.__callbackDelayer.clearCallbacks()
        self.__callbacksCache = {}
        q = CGF.CommandQueue(self.gom)
        for gameObject in self.__highlightGameObjects:
            q.removeComponent(gameObject, AnimatorComponent)

        self.__highlightGameObjects = []

    def update(self):
        for go, slotComponent in self.reaction(self.SlotDeactivated):
            self.onCustomizableSlotRemoved(slotComponent, go)

        for go, slotComponent in self.reaction(self.SlotActivated):
            self.onCustomizableSlotAdded(slotComponent, go)

        for go, _ in self.reaction(self.GunEffectsActivated):
            self.onHangEffectsOwnerAdded(go)

        for go, graphicsPreference in self.reaction(self.PreferencesActivated):
            self.onGraphicsPreferenceAdded(go, graphicsPreference)

        toyInfoHandlerAccess = self.reaction(self.ToyInfoHandlerAccess)
        for go, toyInfo in self.reaction(self.ToyInfoActivated):
            self.onToyInfoAdded(toyInfo, go, toyInfoHandlerAccess)

        if not IS_EDITOR:
            for go, _ in self.reaction(self.DelayDeactivated):
                self.onAppearanceDelayRemoved(go)

            for go, delay in self.reaction(self.DelayActivated):
                self.onAppearanceDelayAdded(go, delay)

    def onCustomizableSlotAdded(self, slotComponent, go):
        nodeGameObjects = self.hierarchy.getDirectChildren(go)
        nodes = []
        if nodeGameObjects:
            for nodeGameObject in nodeGameObjects:
                nodes.append(nodeGameObject)

        else:
            nodes.append(go)
        if slotComponent.id in self.__slotsCache:
            self.__slotsCache[slotComponent.id].nodes.extend(nodes)
        else:
            self.__slotsCache[slotComponent.id] = _CacheItem(go, nodes)
        self.updateSlot(slotComponent.id, self._hoController.getInstalledToyInSlot(slotComponent.id), playEffect=False)

    def onCustomizableSlotRemoved(self, slotComponent, go):
        slotInfo = self.__slotsCache.pop(slotComponent.id, None)
        if slotInfo:
            for node in slotInfo.nodes:
                self.__installedToys.pop(node.id, None)
                self.__noEffectNodeIds.discard(node.id)

        return

    def onAppearanceDelayAdded(self, go, delay):
        children = self.hierarchy.getDirectChildrenIncludingInactive(go)
        if not children:
            return
        queue = CGF.CommandQueue(self.gom)
        func = self.__callbacksCache[go.id] = lambda q, gos: None if list(map(q.activateGameObject, gos)) else None
        self.__callbackDelayer.delayCallback(delay.delay, func, queue, children)

    def onAppearanceDelayRemoved(self, go):
        func = self.__callbacksCache.pop(go.id, None)
        if func:
            self.__callbackDelayer.stopCallback(func)
        return

    def onHangEffectsOwnerAdded(self, go):
        if not self._hoController.getHangToyEffectEnabled() or self.__isUnderNoEffectNode(go):
            return
        children = self.hierarchy.getDirectChildrenIncludingInactive(go)
        if not children:
            return
        q = CGF.CommandQueue(self.gom)
        for child in children:
            q.activateGameObject(child)

    def onGraphicsPreferenceAdded(self, go, graphicsPreference):
        graphicsPreset = GraphicsPreference.ALL.index(graphicsPreference.graphicsPreset)
        operation = 'deactivate'
        if graphicsPreset == BigWorld.getGraphicsSetting('RENDER_PIPELINE'):
            operation = 'activate'
        children = self.hierarchy.getDirectChildrenIncludingInactive(go)
        if not children:
            return
        q = CGF.CommandQueue(self.gom)
        for child in children:
            if operation == 'deactivate':
                q.deactivateGameObject(child)
            if operation == 'activate':
                q.activateGameObject(child)

    def onToyInfoAdded(self, toyInfo, go, toyInfoHandlerAccess):
        parentGO = self.hierarchy.getParent(go)
        while not toyInfoHandlerAccess.contains(parentGO):
            parentGO = self.hierarchy.getParent(parentGO)
            if not parentGO.valid:
                return

        handlerComponent = toyInfoHandlerAccess.find(parentGO)
        if handlerComponent.type == toyInfo.type:
            children = self.hierarchy.getDirectChildrenIncludingInactive(go)
            if not children:
                return
            q = CGF.CommandQueue(self.gom)
            for child in children:
                q.activateGameObject(child)

    def updateSlots(self, slotsInfoList):
        slotComponentAccess = self.reaction(self.SlotComponentAccess)
        playEffect = not self._hoController.isRestoringSlots()
        for slotId, toyId in slotsInfoList:
            self.updateSlot(slotId, toyId, slotComponentAccess=slotComponentAccess, playEffect=playEffect)

    def updateSlot(self, slotId, toyId, slotComponentAccess=None, playEffect=True):
        slotInfo = self.__slotsCache.get(slotId)
        if slotInfo is None:
            return
        else:
            if slotComponentAccess is None:
                slotComponentAccess = self.reaction(self.SlotComponentAccess)
            toy = None
            if toyId == INVALID_TOY_ID:
                defaultToy = slotComponentAccess.find(slotInfo.gameObject).defaultToy
                if defaultToy is not None and defaultToy != INVALID_TOY_ID:
                    toy = collectibles.g_cache.defaultToys.toys.get(defaultToy)
            else:
                toy = holiday_ops.g_cache.toys.get(toyId)
            for node in slotInfo.nodes:
                nodeId = node.id
                if nodeId in self.__installedToys and self.__installedToys[nodeId] == toyId:
                    continue
                self.__removeToys(slotId, nodeId)
                if playEffect:
                    self.__noEffectNodeIds.discard(nodeId)
                else:
                    self.__noEffectNodeIds.add(nodeId)
                if toy is not None:
                    self.__loadToys(slotId, nodeId, toy)
                self.__installedToys[nodeId] = toyId

            return

    def updateSlotHighlight(self, slotId, isEnabled):
        slotInfo = self.__slotsCache.get(slotId)
        if slotInfo is None:
            _logger.info('Could not find slot "%d"', slotId)
            return
        else:
            slotComponentAccess = self.reaction(self.SlotComponentAccess)
            slotComponent = slotComponentAccess.find(slotInfo.gameObject)
            if not slotComponent.hoverEffect:
                return
            toyInfoHandlerAccess = self.reaction(self.ToyInfoHandlerAccess)
            q = CGF.CommandQueue(self.gom)
            if isEnabled:
                nodes = slotInfo.nodes
                for node in nodes:
                    infoHandler = toyInfoHandlerAccess.find(node)
                    if infoHandler and not infoHandler.showHighlight:
                        continue
                    q.createComponent(node, AnimatorComponent, slotComponent.hoverEffect, 0, 1, -1, True, '')
                    self.__highlightGameObjects.append(node)

            else:
                for gameObject in self.__highlightGameObjects:
                    q.removeComponent(gameObject, AnimatorComponent)

                self.__highlightGameObjects = []
            return

    def __loadToys(self, slotId, nodeId, toyDesc):
        if toyDesc is None or not toyDesc.hasPrefab():
            _logger.error('Could not find toy "%d" or toy prefab is not specified')
            return
        else:
            for nodeGO in self.__slotsCache.get(slotId, _CacheItem(None, ())).nodes:
                if nodeGO.id == nodeId:
                    CGF.loadAndCreatePrefabWithParent(toyDesc.prefab, nodeGO, Math.Vector3(0, 0, 0))

            return

    def __removeToys(self, slotId, nodeId=None):
        q = CGF.CommandQueue(self.gom)
        for nodeGO in self.__slotsCache.get(slotId, _CacheItem(None, ())).nodes:
            if nodeId is None or nodeGO.id == nodeId:
                toRemoveGOs = self.hierarchy.getDirectChildren(nodeGO)
                if toRemoveGOs:
                    for gameObject in toRemoveGOs:
                        q.removeGameObject(gameObject)

        return

    def __isUnderNoEffectNode(self, go):
        if not self.__noEffectNodeIds:
            return False
        parentGO = self.hierarchy.getParent(go)
        while parentGO.valid:
            if parentGO.id in self.__noEffectNodeIds:
                return True
            parentGO = self.hierarchy.getParent(parentGO)

        return False

    def __clearToys(self):
        for slotId in self.__slotsCache:
            self.__removeToys(slotId)
