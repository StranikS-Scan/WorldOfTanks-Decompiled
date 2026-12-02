# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/prb_control/entities/random/pre_queue/vehicles_watcher.py
from constants import BATTLE_MODE_VEH_TAGS_EXCEPT_REGULAR
from gui.prb_control.entities.base.pre_queue.vehicles_watcher import BaseVehiclesWatcher

class RegularVehiclesWatcher(BaseVehiclesWatcher):
    _BATTLE_MODE_VEHICLE_TAGS = BATTLE_MODE_VEH_TAGS_EXCEPT_REGULAR
