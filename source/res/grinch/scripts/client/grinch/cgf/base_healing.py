# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/base_healing.py
from __future__ import absolute_import
import logging
import typing
import BigWorld
import CGF
import GenericComponents
from cgf_script.registration import ComponentProperty, registerComponent
from grinch.cgf.utils import getVehicleFromGO
if typing.TYPE_CHECKING:
    from typing import Dict
    from Vehicle import Vehicle
_logger = logging.getLogger(__name__)

@registerComponent
class GrinchBaseHealingComponent(object):
    category = 'Grinch'
    editorTitle = 'Grinch Base Healing Component'
    animator = ComponentProperty(type=CGF.PropertyType.Link, editorName='animator', value=GenericComponents.AnimatorComponent)
    domain = CGF.Domain.Client

    def __init__(self):
        self.enabled = False
        self.vehicleID = None
        return


class GrinchBaseHealingSystem(CGF.System):
    HealingRemoved = CGF.RemoveReaction(CGF.GameObject, CGF.ReactRw(GrinchBaseHealingComponent))
    HealingActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(GrinchBaseHealingComponent))
    HealingAccess = CGF.AccessReaction(CGF.Rw(GrinchBaseHealingComponent))
    AnimatorAccess = CGF.AccessReaction(CGF.Rw(GenericComponents.AnimatorComponent))
    Reactions = CGF.Reactions(HealingRemoved, HealingActivated, HealingAccess, AnimatorAccess)

    def __init__(self):
        super(GrinchBaseHealingSystem, self).__init__()
        self._componentsMap = {}

    def onMappingLoaded(self):
        if hasattr(BigWorld.player(), 'arena'):
            BigWorld.player().arena.onVehicleHealthChanged += self._onHealthChanged

    def onMappingUnloaded(self):
        if hasattr(BigWorld.player(), 'arena'):
            BigWorld.player().arena.onVehicleHealthChanged -= self._onHealthChanged

    def update(self):
        for go, baseHealingComponent in self.reaction(self.HealingRemoved):
            self._componentsMap.pop(baseHealingComponent.vehicleID, None)

        for go, baseHealingComponent in self.reaction(self.HealingActivated):
            vehicle = getVehicleFromGO(self.spaceID, go)
            baseHealingComponent.vehicleID = vehicle.id
            self._componentsMap[vehicle.id] = go

        return

    def _onHealthChanged(self, vehicleID, attackerID, deltaHealth):
        healGO = self._componentsMap.get(vehicleID)
        if healGO is None:
            return
        else:
            healComponent = self.reaction(self.HealingAccess).find(healGO)
            if healComponent and deltaHealth < 0:
                healComponent.enabled = True
                self._updateVisual(healComponent)
            return

    def _updateVisual(self, healComponent):
        animator = self.reaction(self.AnimatorAccess).find(healComponent.animator)
        if not animator:
            return
        if healComponent.enabled:
            animator.start()
        else:
            animator.stop()
