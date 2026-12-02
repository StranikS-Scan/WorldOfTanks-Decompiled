# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/common/grinch_common/cgf/missiles.py
from __future__ import absolute_import
import CGF
import Triggers
from cgf_script.registration import registerComponent, ComponentProperty
from grinch_common.cgf.common_components import OnLinkedDisappearPrefabSpawner
from grinch_common.grinch_constants import MissileLauncherStatuses
from GenericComponents import HomingMovementComponent
TRACKING_COMPONENT_NAME = 'target_locking_ability'
LAUNCHER_CONTROLLER_COMPONENT_NAME = 'launcher_controller'
CHASED_BY_MISSILE_COMPONENT_NAME = 'chased_by_missile'

@registerComponent
class GrinchTrackerComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchTrackerComponent'
    domain = CGF.Domain.All


@registerComponent
class GrinchMissileCollisionComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchMissileCollisionComponent'
    domain = CGF.Domain.All

    def __init__(self):
        self.vehicle = None
        self.attackerInfo = None
        return


@registerComponent
class ExplosionAreaTriggerComponent(object):
    category = 'Grinch'
    editorTitle = 'ExplosionAreaTriggerComponent'
    domain = CGF.Domain.All
    trigger = ComponentProperty(type=CGF.PropertyType.Link, editorName='AreaTrigger', value=Triggers.AreaTriggerComponent)
    maxDamage = ComponentProperty(type=CGF.PropertyType.Int, editorName='Max Damage', value=0)
    minDamage = ComponentProperty(type=CGF.PropertyType.Int, editorName='Min Damage', value=0)
    maxDamageRange = ComponentProperty(type=CGF.PropertyType.Int, editorName='Max Damage Range', value=0)
    ownerID = ComponentProperty(type=CGF.PropertyType.Int, editorName='Owner ID', value=0)

    def __init__(self):
        self.reactionID = None
        return


@registerComponent
class OnMissileDisappearComponent(OnLinkedDisappearPrefabSpawner):
    editorTitle = 'OnMissileDisappearComponent'
    linkedComponent = ComponentProperty(type=CGF.PropertyType.Link, editorName='Missile component link', value=HomingMovementComponent)


@registerComponent
class GrinchMissileLauncherStateComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchMissileLauncherStateComponent'
    state = ComponentProperty(type=CGF.PropertyType.Int, editorName='state', value=0)
    domain = CGF.Domain.All


@registerComponent
class GrinchMissileLauncherComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchMissileLauncherComponent'
    currentState = ComponentProperty(type=CGF.PropertyType.Int, editorName='currentState', value=MissileLauncherStatuses.IDLE)
    domain = CGF.Domain.All

    def setState(self, go, state):
        if state == self.currentState:
            return
        activationIsAllowed = go.isActive
        for stateComponent in CGF.findInHierarchyWithComponent(go, GrinchMissileLauncherStateComponent):
            gameObject = stateComponent.object
            if stateComponent.state == self.currentState:
                gameObject.deactivate()
            if stateComponent.state == state and activationIsAllowed:
                gameObject.activate()

        self.currentState = state

    def updateVisual(self, go, targetingComponent):
        self.setState(go, targetingComponent.launcherState)


@registerComponent
class MissilePivotPoint(object):
    category = 'Grinch'
    editorTitle = 'MissilePivotPoint'
    domain = CGF.Domain.All
