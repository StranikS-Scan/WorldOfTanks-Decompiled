# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/common/grinch_common/cgf/heal_ability.py
from __future__ import absolute_import
import typing
import BigWorld
import CGF
import Triggers
from cgf_script.registration import registerComponent, ComponentProperty
if typing.TYPE_CHECKING:
    from typing import List, Optional

@registerComponent
class GrinchHealZoneTriggerComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchHealZoneTriggerComponent'
    domain = CGF.Domain.All
    trigger = ComponentProperty(type=CGF.PropertyType.Link, editorName='AreaTrigger', value=Triggers.AreaTriggerComponent)

    def __init__(self):
        self.enterReactionId = None
        self.exitReactionId = None
        self._affectedVehicles = []
        return

    def affectedVehicles(self):
        for vehicleID in self._affectedVehicles:
            vehicle = BigWorld.entities.get(vehicleID)
            if vehicle:
                yield vehicle

    def addAffectedVehicle(self, vehicleID):
        self._affectedVehicles.append(vehicleID)

    def removeAffectedVehicle(self, vehicleID):
        if vehicleID in self._affectedVehicles:
            self._affectedVehicles.remove(vehicleID)


@registerComponent
class GrinchHealZoneConfigComponent(object):
    category = 'Grinch'
    editorTitle = 'Grinch Heal Config Component'
    domain = CGF.Domain.All
    team = ComponentProperty(type=CGF.PropertyType.Int, editorName='team', value=-1)
    ownerID = ComponentProperty(type=CGF.PropertyType.Int, editorName='ownerID', value=-1)
    healAmount = ComponentProperty(type=CGF.PropertyType.Int, editorName='healAmount', value=-1)
    blockers = ComponentProperty(type=CGF.PropertyType.StringList, editorName='blockers', value=[])
    factorNames = ComponentProperty(type=CGF.PropertyType.StringList, editorName='factorNames', value=[])
    factorOperations = ComponentProperty(type=CGF.PropertyType.StringList, editorName='factorOperations', value=[])
    factorValues = ComponentProperty(type=CGF.PropertyType.FloatList, editorName='factorValues', value=[])

    def getFactors(self):
        return list(zip(self.factorNames, self.factorOperations, self.factorValues))
