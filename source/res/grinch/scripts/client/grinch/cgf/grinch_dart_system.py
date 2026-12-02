# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/grinch_dart_system.py
from __future__ import absolute_import
import CGF
import GenericComponents
from Math import Vector3
from typing import TYPE_CHECKING
from grinch.cgf.components import ExpirableGrinchGlue
from grinch.cgf.utils import getVehicleFromGO, getDerivedUUID
if TYPE_CHECKING:
    from typing import Tuple
    from CGF import GameObject
    from Vehicle import Vehicle
VEHICLE_NAME_SLOT_PREFAB_LOOKUP = {'china:Ch48_BZ_75_grinch': {'chassis': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_chinese_tank.prefab',
                             'turret': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_chinese_turret.prefab',
                             'Gun': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_chinese_gun.prefab'},
 'france:F88_AMX_13_105_grinch': {'chassis': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_french_tank.prefab',
                                  'turret': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_french_turret.prefab',
                                  'Gun': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_french_gun.prefab'},
 'germany:G89_Leopard1_grinch': {'chassis': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_german_tank.prefab',
                                 'turret': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_german_turret.prefab',
                                 'Gun': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_german_gun.prefab'},
 'germany:G89_Leopard1_npc_grinch': {'chassis': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_german_tank.prefab',
                                     'turret': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_german_turret.prefab',
                                     'Gun': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_german_npc_gun.prefab'},
 'germany:G00_Pillbox_grinch': {'chassis': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_hit_turret.prefab'},
 'germany:G00_Pillbox_grinch_big_bot': {'chassis': 'content/CGFPrefabs/grinch/abilities/ability_goo_shot_hit_turret.prefab'}}
ZERO_POINT = Vector3(0, 0, 0)
SLOT_NAMES = frozenset({'chassis', 'turret', 'Gun'})

class GrinchDartStunnedVehicleStatusEffectSystem(CGF.System):
    Removed = CGF.RemoveReaction(CGF.GameObject, CGF.ReactRo(ExpirableGrinchGlue))
    Activated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRo(ExpirableGrinchGlue))
    Reactions = CGF.Reactions(Removed, Activated)

    def update(self):
        for go, _ in self.reaction(self.Removed):
            self._onComponentRemoved(go)

        for go, _ in self.reaction(self.Activated):
            self._onComponentAdded(go)

    def _onComponentAdded(self, componentGO):
        vehicle = getVehicleFromGO(self.spaceID, componentGO)
        vehicleName = vehicle.typeDescriptor.name
        self._loadPrefabOnVehicleSlots(vehicle.entityGameObject, vehicleName, componentUUID=componentGO.uuid)

    def _loadPrefabOnVehicleSlots(self, vehicleGO, vehicleName, componentUUID):
        for slotName, path in VEHICLE_NAME_SLOT_PREFAB_LOOKUP.get(vehicleName, {}).items():
            slotGO = GenericComponents.findSlot(vehicleGO, slotName)
            CGF.loadAndCreatePrefabWithParent(path, slotGO, ZERO_POINT, uuid=getDerivedUUID(componentUUID, slotName))

    def _onComponentRemoved(self, componentGO):
        q = CGF.CommandQueue(self.gom)
        baseUUID = self.gom.gameObjectUuid(componentGO)
        for slotName in SLOT_NAMES:
            go = self.gom.gameObject(getDerivedUUID(baseUUID, slotName))
            if go is not None and go.valid:
                q.removeGameObject(go)

        q.submit()
        return
