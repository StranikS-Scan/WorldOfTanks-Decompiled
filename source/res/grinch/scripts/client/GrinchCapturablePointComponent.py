# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/GrinchCapturablePointComponent.py
from __future__ import absolute_import
from __future__ import division
from grinch.gui.shared.events import CapturablePointEvent
from grinch_common.cgf.capturable_point import GrinchCapturablePointComponentDescr as CapturablePointCommonDescr
from grinch_common.grinch_constants import GRINCH_OCCUPANCY_COMPONENT_KEY, GrinchOccupancyState, GrinchOwnershipState
from typing import TYPE_CHECKING
from cgf_client_common.entity_dyn_components import DynamicScriptComponentStub
from cgf_script.registration import registerReplicableComponent
from constants import IS_EDITOR
from functools import wraps
from gui.shared import g_eventBus
from gui.shared.event_bus import EVENT_BUS_SCOPE, EventPriority
from script_component.DynamicScriptComponent import DynamicScriptComponent
from shared_utils import nextTick
from vehicle_systems.stricted_loading import makeCallbackWeak
if TYPE_CHECKING:
    from typing import Any

class GrinchCapturablePointComponentDescr(CapturablePointCommonDescr):
    pass


def capturablePointEventWrapper(func):

    @wraps(func)
    def wrapper(self, *args, **kwargs):
        nextTick(makeCallbackWeak(self._sendEvent))()
        return func(self, *args, **kwargs)

    return wrapper


_ComponentBase = DynamicScriptComponent if not IS_EDITOR else DynamicScriptComponentStub

@registerReplicableComponent
class GrinchCapturablePointComponent(_ComponentBase, GrinchCapturablePointComponentDescr):
    editorTitle = 'GrinchCapturablePointComponent'

    def __init__(self):
        super(GrinchCapturablePointComponent, self).__init__()
        g_eventBus.addListener(CapturablePointEvent.UPDATE_REQUEST, self._onUpdateRequested, EVENT_BUS_SCOPE.BATTLE, EventPriority.HIGH)

    def onDestroy(self):
        g_eventBus.removeListener(CapturablePointEvent.UPDATE_REQUEST, self._onUpdateRequested, EVENT_BUS_SCOPE.BATTLE)
        super(GrinchCapturablePointComponent, self).onDestroy()

    @capturablePointEventWrapper
    def set_invadersCount(self, _):
        pass

    @capturablePointEventWrapper
    def set_capturablePointOwnerTeam(self, _):
        pass

    @capturablePointEventWrapper
    def set_invadingTeam(self, _):
        pass

    @capturablePointEventWrapper
    def set_currentPoints(self, _):
        pass

    @capturablePointEventWrapper
    def set_isContested(self, _):
        pass

    @capturablePointEventWrapper
    def set_ownershipState(self, _):
        pass

    def calculatePercentage(self):
        return float(self.currentPoints) / self.maxPoints * 100

    def calculatePointsPerSecond(self):
        return self.pointsForInvader * (self.invadersCount or 1)

    def calculateEstTimeLeft(self):
        return (self.maxPoints - self.currentPoints) // self.calculatePointsPerSecond()

    def _sendEvent(self):
        occupancyComponent = self.entity.dynamicComponents.get(GRINCH_OCCUPANCY_COMPONENT_KEY)
        occupancyState = occupancyComponent.occupancyState if occupancyComponent else GrinchOccupancyState.EMPTY.value
        g_eventBus.handleEvent(CapturablePointEvent(eventType=CapturablePointEvent.CAPTURABLE_POINT_UPDATE, capturablePointName=self.capturablePointName, invadersTeam=self.invadingTeam, invadersCount=self.invadersCount, ownersTeam=self.capturablePointOwnerTeam, isContested=self.isContested, captureProgressPercent=self.calculatePercentage(), estTimeLeft=self.calculateEstTimeLeft(), captureState=self.ownershipState, occupancyState=occupancyState, isCaptured=self.ownershipState == GrinchOwnershipState.CAPTURED.value), scope=EVENT_BUS_SCOPE.BATTLE)

    def _onUpdateRequested(self, _):
        self._sendEvent()
