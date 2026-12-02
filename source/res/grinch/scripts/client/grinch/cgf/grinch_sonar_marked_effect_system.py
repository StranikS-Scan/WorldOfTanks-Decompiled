# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/grinch_sonar_marked_effect_system.py
from __future__ import absolute_import
import CGF
from Math import Vector3
from typing import TYPE_CHECKING
from grinch.cgf.components import ExpirableGrinchSonarMarked
from grinch.cgf.utils import getVehicleFromGO, getDerivedUUID
if TYPE_CHECKING:
    from typing import Tuple
    from CGF import GameObject
    from Vehicle import Vehicle
VEHICLE_NAME_PREFAB_POSITION_LOOKUP = {'germany:G00_Pillbox_grinch_big_bot': Vector3(0, 2.3, 0)}
DEFAULT_PREFAB_POSITION = Vector3(0, 0, 0)
SONAR_PREFAB = 'content/CGFPrefabs/grinch/abilities/sonar_marked.prefab'
SONAR_MARKED = 'sonar_marked'

class GrinchSonarMarkedEffectSystem(CGF.System):
    Removed = CGF.RemoveReaction(CGF.GameObject, CGF.ReactRo(ExpirableGrinchSonarMarked))
    Activated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRo(ExpirableGrinchSonarMarked))
    Reactions = CGF.Reactions(Removed, Activated)

    def update(self):
        for vehicleGO, _ in self.reaction(self.Removed):
            self._onComponentRemoved(vehicleGO)

        for vehicleGO, _ in self.reaction(self.Activated):
            self._onComponentAdded(vehicleGO)

    def _onComponentAdded(self, expirableGO):
        vehicle = getVehicleFromGO(self.spaceID, expirableGO)
        vehicleName = vehicle.typeDescriptor.name
        position = VEHICLE_NAME_PREFAB_POSITION_LOOKUP.get(vehicleName, DEFAULT_PREFAB_POSITION)
        CGF.loadAndCreatePrefabWithParent(SONAR_PREFAB, expirableGO, position, uuid=getDerivedUUID(expirableGO.uuid, SONAR_MARKED))

    def _onComponentRemoved(self, componentGO):
        q = CGF.CommandQueue(self.gom)
        baseUUID = self.gom.gameObjectUuid(componentGO)
        go = self.gom.gameObject(getDerivedUUID(baseUUID, SONAR_MARKED))
        if go is not None and go.valid:
            q.removeGameObject(go)
        q.submit()
        return
