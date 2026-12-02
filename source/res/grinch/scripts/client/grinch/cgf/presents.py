# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/presents.py
from __future__ import absolute_import
import weakref
from typing import TYPE_CHECKING
import CGF
import Math
import math_utils
from EntitySync import EntityGOSync
from cgf_script.registration import registerComponent, ComponentProperty
from helpers import isPlayerAvatar
if TYPE_CHECKING:
    from GrinchScoreComponent import GrinchScoreComponent
    from typing import Optional, List
    from Vehicle import Vehicle
presentAngleVector = Math.Vector3()

def getScoreComponent():
    import BigWorld
    player = BigWorld.player()
    return None if not (player and isPlayerAvatar() and player.arena and player.arena.arenaInfo) else player.arena.arenaInfo.dynamicComponents.get('GrinchScoreComponent')


@registerComponent
class PresentComponent(object):
    category = 'Grinch'
    editorTitle = 'PresentComponent'
    top = ComponentProperty(type=CGF.PropertyType.Link, editorName='topSlot', value=CGF.GameObject)
    rotationTarget = ComponentProperty(type=CGF.PropertyType.Link, editorName='rotationTarget', value=CGF.GameObject)
    present = ComponentProperty(type=CGF.PropertyType.Link, editorName='present', value=CGF.GameObject)
    bigPresent = ComponentProperty(type=CGF.PropertyType.Link, editorName='bigPresent', value=CGF.GameObject)
    topY = ComponentProperty(type=CGF.PropertyType.Float, editorName='topY', value=1)
    topYBig = ComponentProperty(type=CGF.PropertyType.Float, editorName='topYBig', value=1)

    def __init__(self):
        self.vehicle = None
        return

    def setVehicle(self, vehicle):
        self.vehicle = weakref.ref(vehicle) if vehicle else None
        return

    def getVehicle(self):
        return self.vehicle() if self.vehicle else None


@registerComponent
class PresentStackComponent(object):
    category = 'Grinch'
    editorTitle = 'PresentStackComponent'
    appearance = ComponentProperty(type=CGF.PropertyType.Link, editorName='appearanceLink', value=CGF.GameObject)


class PresentCarrySystem(CGF.System):
    StackActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRo(PresentStackComponent))
    PresentActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(PresentComponent))
    PresentIterate = CGF.IterateReaction(CGF.Ro(PresentComponent))
    EntitySyncAccess = CGF.AccessReaction(CGF.Ro(EntityGOSync))
    TransformAccess = CGF.AccessReaction(CGF.Rw(CGF.TransformComponent))
    Reactions = CGF.Reactions(StackActivated, PresentActivated, PresentIterate, EntitySyncAccess, TransformAccess)

    def update(self):
        for go, _ in self.reaction(self.StackActivated):
            vehicle = self.__getVehicle(go)
            if not vehicle:
                continue
            scoreComponent = getScoreComponent()
            if not scoreComponent:
                continue
            presents = scoreComponent.getVehiclePresents(vehicle.id)
            self.setCounter(go, presents)

        for go, present in self.reaction(self.PresentActivated):
            present.setVehicle(self.__getVehicle(go))

        transformAccess = self.reaction(self.TransformAccess)
        for present in self.reaction(self.PresentIterate):
            targetTransform = transformAccess.find(present.rotationTarget)
            speed = 0.0
            vehicle = present.getVehicle()
            if vehicle is not None and hasattr(vehicle, 'appearance') and vehicle.appearance.filter is not None:
                speed = vehicle.appearance.filter.averageSpeed
            val = math_utils.clamp(-1.0, 1.0, speed / 45.0) * -0.5
            presentAngleVector.y = val
            if presentAngleVector.distTo(targetTransform.rotationPYR) < 0.01:
                continue
            targetTransform.transform = Math.createRTMatrix(presentAngleVector, targetTransform.transform.translation)

        return

    def setCounter(self, go, presents):
        totalValue = len(presents)
        for presentComp in CGF.findInHierarchyWithComponent(go, PresentComponent):
            presentGO = presentComp.object
            index = int(presentGO.name.split('_')[-1])
            if index <= totalValue:
                presentGO.activate()
                self.__setPresentType(presentComp, presents[index - 1])
            presentGO.deactivate()

    def __setPresentType(self, present, isBig):
        if isBig:
            self.gom.gameObject(present.bigPresent).activate()
            self.gom.gameObject(present.present).deactivate()
        else:
            self.gom.gameObject(present.present).activate()
            self.gom.gameObject(present.bigPresent).deactivate()
        transformComponent = self.reaction(self.TransformAccess).find(present.top)
        oldPosition = transformComponent.position
        val = Math.Vector3(oldPosition.x, present.topYBig if isBig else present.topY, oldPosition.z)
        newTransform = Math.Matrix()
        newTransform.setTranslate(val)
        transformComponent.transform = newTransform

    def __getVehicle(self, gameObject):
        hierarchy = self.hierarchy
        rootGameObject = hierarchy.getTopMostParent(gameObject)
        goSyncComponent = self.reaction(self.EntitySyncAccess).find(rootGameObject)
        return None if goSyncComponent is None else goSyncComponent.entity
