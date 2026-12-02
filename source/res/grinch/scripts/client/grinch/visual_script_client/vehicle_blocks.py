# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/visual_script_client/vehicle_blocks.py
from __future__ import absolute_import
from visual_script.block import Block
from visual_script.vehicle_blocks import VehicleMeta
from visual_script.slot_types import SLOT_TYPE
from visual_script.misc import ASPECT

class HasDamagedModules(Block, VehicleMeta):

    def __init__(self, *args, **kwargs):
        super(HasDamagedModules, self).__init__(*args, **kwargs)
        self._outSlot = self._makeDataOutputSlot('res', SLOT_TYPE.BOOL, self._execute)

    def _execute(self):
        from gui.battle_control import avatar_getter, vehicle_getter
        from gui.battle_control.battle_constants import DEVICE_STATE_AS_DAMAGE
        iterator = vehicle_getter.VehicleDeviceStatesIterator(avatar_getter.getVehicleDeviceStates(), avatar_getter.getVehicleTypeDescriptor())
        damaged = [ name for name, state in iterator if state in DEVICE_STATE_AS_DAMAGE ]
        self._outSlot.setValue(bool(damaged))

    @classmethod
    def blockAspects(cls):
        return [ASPECT.CLIENT]
