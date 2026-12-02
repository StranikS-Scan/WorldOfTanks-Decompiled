# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/common/grinch_common/visual_script_common/vehicle_blocks.py
from __future__ import absolute_import
from visual_script.block import Block
from visual_script.slot_types import SLOT_TYPE
from visual_script.vehicle_blocks import VehicleMeta

class GetVehicleName(Block, VehicleMeta):

    def __init__(self, *args, **kwargs):
        super(GetVehicleName, self).__init__(*args, **kwargs)
        self._vehicle = self._makeDataInputSlot('vehicle', SLOT_TYPE.VEHICLE)
        self._name = self._makeDataOutputSlot('name', SLOT_TYPE.STR, self._getName)

    def _getName(self):
        vehicle = self._vehicle.getValue()
        name = vehicle.typeDescriptor.name
        self._name.setValue(name)
