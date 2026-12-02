# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/GrinchCapturePointOccupancyComponent.py
from __future__ import absolute_import
from cgf_client_common.entity_dyn_components import ReplicableDynamicScriptComponent
from grinch_common.grinch_constants import GRINCH_CAPTURABLE_POINT_COMPONENT
from shared_utils import nextTick
from vehicle_systems.stricted_loading import makeCallbackWeak

class GrinchCapturePointOccupancyComponent(ReplicableDynamicScriptComponent):

    def set_occupancyState(self, _):
        capturablePoint = self.entity.dynamicComponents.get(GRINCH_CAPTURABLE_POINT_COMPONENT)
        if capturablePoint is not None:
            nextTick(makeCallbackWeak(capturablePoint._sendEvent))()
        return
