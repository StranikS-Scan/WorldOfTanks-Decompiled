# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/grinch_rage_system.py
from __future__ import absolute_import
import CGF
from Math import Vector3
from typing import TYPE_CHECKING
from grinch.cgf.components import ExpirableRage
from grinch.cgf.utils import getVehicleFromGO, getDerivedUUID
if TYPE_CHECKING:
    from typing import Tuple
    from CGF import GameObject
DEFAULT_PREFAB_POSITION = Vector3(0, 0, 0)
RAGE_PREFAB = 'content/CGFPrefabs/grinch/abilities/rage.prefab'
RAGE = 'rage'

class GrinchRageSystem(CGF.System):
    Removed = CGF.RemoveReaction(CGF.GameObject, CGF.ReactRo(ExpirableRage))
    Activated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRo(ExpirableRage))
    Reactions = CGF.Reactions(Removed, Activated)

    def update(self):
        for expirableGO, _ in self.reaction(self.Removed):
            self._onComponentRemoved(expirableGO)

        for expirableGO, _ in self.reaction(self.Activated):
            self._onComponentAdded(expirableGO)

    def _onComponentAdded(self, expirableGO):
        vehicle = getVehicleFromGO(self.spaceID, expirableGO)
        CGF.loadAndCreatePrefabWithParent(RAGE_PREFAB, vehicle.entityGameObject, DEFAULT_PREFAB_POSITION, uuid=getDerivedUUID(expirableGO.uuid, RAGE))

    def _onComponentRemoved(self, expirableGO):
        q = CGF.CommandQueue(self.gom)
        baseUUID = self.gom.gameObjectUuid(expirableGO)
        go = self.gom.gameObject(getDerivedUUID(baseUUID, RAGE))
        if go and go.valid:
            q.removeGameObject(go)
        q.submit()
