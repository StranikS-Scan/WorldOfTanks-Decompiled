# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/missiles.py
from __future__ import absolute_import
import CGF
from typing import Dict, Optional
from debug_utils import LOG_DEBUG
from grinch.cgf.utils import getVehicleFromGO
from grinch_common.grinch_constants import MissileLauncherStatuses
from grinch_common.cgf.missiles import LAUNCHER_CONTROLLER_COMPONENT_NAME, GrinchMissileLauncherComponent
from helpers.CallbackDelayer import CallbackDelayer

class MissileLauncherSystem(CGF.System):
    _UPDATE_PERIOD = 0.1
    Removed = CGF.RemoveReaction(CGF.GameObject, CGF.ReactRw(GrinchMissileLauncherComponent))
    Created = CGF.CreateReaction(CGF.GameObject, CGF.ReactHas(GrinchMissileLauncherComponent))
    LauncherAccess = CGF.AccessReaction(CGF.Rw(GrinchMissileLauncherComponent))
    Reactions = CGF.Reactions(Removed, Created, LauncherAccess)

    def __init__(self):
        super(MissileLauncherSystem, self).__init__()
        self._launchersMap = {}
        self._vehGOsToProcess = set()
        self._delayer = CallbackDelayer()

    def update(self):
        for go, missileComponent in self.reaction(self.Removed):
            if go not in self._vehGOsToProcess:
                missileComponent.setState(go, MissileLauncherStatuses.IDLE)
                self._unsubscribe(go)
                self._removeFromMap(go)
            self._vehGOsToProcess.discard(go)

        for go in self.reaction(self.Created):
            self._vehGOsToProcess.add(go)
            self._delayer.delayCallback(self._UPDATE_PERIOD, self._processVehicleGOs)

    def _onStateChanged(self, vehicleID, newState):
        missileLauncherInfo = self._getMissileLauncherCache(vehicleID)
        if not missileLauncherInfo:
            return
        vehicleGO = missileLauncherInfo['gameObject']
        missileComponent = self.reaction(self.LauncherAccess).find(vehicleGO)
        if not missileComponent:
            return
        missileComponent.setState(vehicleGO, newState)

    def _unsubscribe(self, vehicleGO):
        vehicle = getVehicleFromGO(self.spaceID, vehicleGO)
        if not vehicle:
            return
        else:
            component = vehicle.dynamicComponents.get(LAUNCHER_CONTROLLER_COMPONENT_NAME, None)
            if component:
                component.onLauncherStateChanged -= self._onStateChanged
            return

    def _removeFromMap(self, vehicleGO):
        for vehicleID, info in list(self._launchersMap.items()):
            if info['gameObject'] == vehicleGO:
                self._launchersMap.pop(vehicleID, None)
                return

        return

    def _getMissileLauncherCache(self, vehicleID):
        missileLauncherInfo = self._launchersMap.get(vehicleID)
        return missileLauncherInfo

    def _processVehicleGOs(self):
        processedVehGOs = set()
        for vehicleGO in self._vehGOsToProcess:
            vehicle = getVehicleFromGO(self.spaceID, vehicleGO)
            if not vehicle:
                LOG_DEBUG("Couldn't find vehicle")
                continue
            missileComponent = self.reaction(self.LauncherAccess).find(vehicleGO)
            if not missileComponent:
                LOG_DEBUG("Couldn't find missile launcher component for vehicle ID = ", vehicle.id)
                continue
            component = vehicle.dynamicComponents.get(LAUNCHER_CONTROLLER_COMPONENT_NAME, None)
            if not component:
                LOG_DEBUG("Couldn't find tracker component for vehicle ID = ", vehicle.id)
                continue
            component.onLauncherStateChanged += self._onStateChanged
            missileComponent.updateVisual(vehicleGO, component)
            self._launchersMap[vehicle.id] = {'gameObject': vehicleGO}
            processedVehGOs.add(vehicleGO)

        self._vehGOsToProcess.difference_update(processedVehGOs)
        return self._UPDATE_PERIOD if self._vehGOsToProcess else None
