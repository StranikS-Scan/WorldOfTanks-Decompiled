# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/ui_veh_status_effects.py
from __future__ import absolute_import
import logging
import BigWorld
import CGF
from CGF import GameObject
from typing import TYPE_CHECKING
from constants import IS_CLIENT, IS_EDITOR
from grinch.cgf.components import ExpirableGrinchGlue, ExpirableGrinchFrost, ExpirableGrinchSonarMarked, ExpirableBase, ExpirableGrinchSonarRevealed, ExpirableChasedByMissile, ExpirableHealingInterrupted
from grinch.cgf.utils import getVehicleFromGO
from grinch_common.grinch_constants import FREEZER_EXPIRABLE, DART_EXPIRABLE, SONAR_EXPIRABLE
from helpers import dependency
from . import sound_helpers
if IS_EDITOR:

    class Vehicle(object):
        id = 0


else:
    from Vehicle import Vehicle
if TYPE_CHECKING:
    from typing import Set, Any
    from Avatar import PlayerAvatar
_logger = logging.getLogger(__name__)
if IS_CLIENT:
    from skeletons.gui.battle_session import IBattleSessionProvider
    from gui.battle_control import battle_constants
    from grinch.gui.battle_control import grinch_battle_constants
else:

    class IBattleSessionProvider(object):
        pass


    class battle_constants(object):

        class DestroyTimerViewState(object):

            def __init__(self, *args, **kwargs):
                pass

        class VEHICLE_VIEW_STATE(object):
            STEALTH_RADAR = 17592186044416L
            SHOT_PASSION = 2251799813685248L
            DANGER_ZONE = 590295810358705651712L

        class TIMER_VIEW_STATE(object):
            CRITICAL = 'critical'
            WARNING = 'warning'


    class grinch_battle_constants(object):

        class DestroyTimerViewState(object):

            def __init__(self, *args, **kwargs):
                pass

        class VEHICLE_VIEW_STATE(object):
            SONAR = 618970019642690137449562112L
            DART_STUN = 1237940039285380274899124224L
            HEALING_INTERRUPTED = 2475880078570760549798248448L
            BEING_CHASED_BY_MISSILE = 4951760157141521099596496896L


def _setupExpirableCmp(expirableCmp, expirableGO, spaceID, playerAvatar):
    vehicle = getVehicleFromGO(spaceID, expirableGO)
    if not vehicle:
        logging.warning("Couldn't find vehicle to setup '%s'!", expirableCmp.dynComponentName)
        return
    if vehicle.id != getattr(playerAvatar, 'playerVehicleID', 0):
        return
    expirableCmp.vehId = vehicle.id


class GrinchDynComponentTrackerSystem(CGF.System):
    GlueCreated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(ExpirableGrinchGlue))
    FrostCreated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(ExpirableGrinchFrost))
    SonarCreated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(ExpirableGrinchSonarMarked))
    RevealCreated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(ExpirableGrinchSonarRevealed))
    HealingInterruptedCreated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(ExpirableHealingInterrupted))
    GlueIterate = CGF.IterateReaction(CGF.GameObject, CGF.Rw(ExpirableGrinchGlue))
    FrostIterate = CGF.IterateReaction(CGF.GameObject, CGF.Rw(ExpirableGrinchFrost))
    SonarIterate = CGF.IterateReaction(CGF.GameObject, CGF.Rw(ExpirableGrinchSonarMarked))
    RevealIterate = CGF.IterateReaction(CGF.GameObject, CGF.Rw(ExpirableGrinchSonarRevealed))
    HealingInterruptedIterate = CGF.IterateReaction(CGF.GameObject, CGF.Rw(ExpirableHealingInterrupted))
    Reactions = CGF.Reactions(GlueCreated, FrostCreated, SonarCreated, RevealCreated, HealingInterruptedCreated, GlueIterate, FrostIterate, SonarIterate, RevealIterate, HealingInterruptedIterate)

    def commonUpdate(self):
        for go, component in self.reaction(self.GlueCreated):
            self._onUpdate(go, component)

        for go, component in self.reaction(self.FrostCreated):
            self._onUpdate(go, component)

        for go, component in self.reaction(self.SonarCreated):
            self._onUpdate(go, component)

        for go, component in self.reaction(self.RevealCreated):
            self._onUpdate(go, component)

        for go, component in self.reaction(self.HealingInterruptedCreated):
            self._onUpdate(go, component)

    def periodUpdate(self):
        for go, component in self.reaction(self.GlueIterate):
            self._onUpdate(go, component)

        for go, component in self.reaction(self.FrostIterate):
            self._onUpdate(go, component)

        for go, component in self.reaction(self.SonarIterate):
            self._onUpdate(go, component)

        for go, component in self.reaction(self.RevealIterate):
            self._onUpdate(go, component)

        for go, component in self.reaction(self.HealingInterruptedIterate):
            self._onUpdate(go, component)

    def _onUpdate(self, go, component):
        vehicle = getVehicleFromGO(self.spaceID, go)
        dynComponent = vehicle.dynamicComponents.get(component.dynComponentName)
        if dynComponent and dynComponent.endtime != component.endTime:
            component.endTime = dynComponent.endtime
            component.startTime = dynComponent.startTime
            component.hasBeenChanged = True


GRINCH_STATE_TO_VIEW_STATE_ID = {DART_EXPIRABLE: (grinch_battle_constants.VEHICLE_VIEW_STATE.DART_STUN, battle_constants.TIMER_VIEW_STATE.CRITICAL),
 SONAR_EXPIRABLE: (grinch_battle_constants.VEHICLE_VIEW_STATE.SONAR, battle_constants.TIMER_VIEW_STATE.CRITICAL),
 FREEZER_EXPIRABLE: (battle_constants.VEHICLE_VIEW_STATE.DANGER_ZONE, battle_constants.TIMER_VIEW_STATE.CRITICAL)}

class GrinchVehicleStatusEffectSystem(CGF.System):
    RemovedGlue = CGF.RemoveReaction(CGF.ReactRo(ExpirableGrinchGlue))
    RemovedFrost = CGF.RemoveReaction(CGF.ReactRo(ExpirableGrinchFrost))
    RemovedSonar = CGF.RemoveReaction(CGF.ReactRo(ExpirableGrinchSonarMarked))
    CreatedGlue = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(ExpirableGrinchGlue))
    CreatedFrost = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(ExpirableGrinchFrost))
    CreatedSonar = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(ExpirableGrinchSonarMarked))
    IterateGlue = CGF.IterateReaction(CGF.Rw(ExpirableGrinchGlue))
    IterateFrost = CGF.IterateReaction(CGF.Rw(ExpirableGrinchFrost))
    IterateSonar = CGF.IterateReaction(CGF.Rw(ExpirableGrinchSonarMarked))
    Reactions = CGF.Reactions(RemovedGlue, RemovedFrost, RemovedSonar, CreatedGlue, CreatedFrost, CreatedSonar, IterateGlue, IterateFrost, IterateSonar)
    guiSessionProvider = dependency.descriptor(IBattleSessionProvider)

    def commonUpdate(self):
        playerAvatar = BigWorld.player()
        if not playerAvatar:
            return
        for expirable in self.reaction(self.RemovedGlue):
            self._onRemoveComponent(expirable, playerAvatar)

        for expirable in self.reaction(self.RemovedFrost):
            self._onRemoveComponent(expirable, playerAvatar)

        for expirable in self.reaction(self.RemovedSonar):
            self._onRemoveComponent(expirable, playerAvatar)

        for vehicleGO, expirable in self.reaction(self.CreatedGlue):
            self._setupAndShowStatusEffect(vehicleGO, expirable, playerAvatar)

        for vehicleGO, expirable in self.reaction(self.CreatedFrost):
            self._setupAndShowStatusEffect(vehicleGO, expirable, playerAvatar)

        for vehicleGO, expirable in self.reaction(self.CreatedSonar):
            self._setupAndShowStatusEffect(vehicleGO, expirable, playerAvatar)

    def periodUpdate(self):
        playerAvatar = BigWorld.player()
        if not playerAvatar:
            return
        for expirable in self.reaction(self.IterateGlue):
            self._checkAndShowStatusEffect(expirable, playerAvatar)

        for expirable in self.reaction(self.IterateFrost):
            self._checkAndShowStatusEffect(expirable, playerAvatar)

        for expirable in self.reaction(self.IterateSonar):
            self._checkAndShowStatusEffect(expirable, playerAvatar)

    def _onRemoveComponent(self, expirable, playerAvatar):
        if expirable.dynComponentName not in GRINCH_STATE_TO_VIEW_STATE_ID:
            return
        elif expirable.vehId != getattr(playerAvatar, 'playerVehicleID', 0):
            return
        else:
            vehicleViewState, _ = GRINCH_STATE_TO_VIEW_STATE_ID[expirable.dynComponentName]
            self.guiSessionProvider.invalidateVehicleState(vehicleViewState, battle_constants.DestroyTimerViewState(vehicleViewState, 0.0, None))
            return

    def _setupAndShowStatusEffect(self, vehicleGO, expirable, playerAvatar):
        _setupExpirableCmp(expirable, vehicleGO, self.spaceID, playerAvatar)
        self._checkAndShowStatusEffect(expirable, playerAvatar)

    def _checkAndShowStatusEffect(self, expirable, playerAvatar):
        if not expirable.hasBeenChanged:
            return
        if expirable.dynComponentName not in GRINCH_STATE_TO_VIEW_STATE_ID:
            return
        if expirable.vehId != getattr(playerAvatar, 'playerVehicleID', 0):
            return
        vehicleViewState, timerViewState = GRINCH_STATE_TO_VIEW_STATE_ID[expirable.dynComponentName]
        self._showStatusEffect(expirable, vehicleViewState, timerViewState)
        expirable.hasBeenChanged = False

    def _showStatusEffect(self, expirable, status, level):
        endtime = expirable.endTime
        startTime = BigWorld.serverTime()
        if startTime <= endtime:
            timeLeft = endtime - startTime
            self.guiSessionProvider.invalidateVehicleState(status, battle_constants.DestroyTimerViewState(status, level=level, startTime=startTime, totalTime=timeLeft))


class GrinchHudGrinchHealingInterruptedStatusEffectSystem(CGF.System):
    _VIEW_STATE_ID = grinch_battle_constants.VEHICLE_VIEW_STATE.HEALING_INTERRUPTED
    _guiSessionProvider = dependency.descriptor(IBattleSessionProvider)
    Removed = CGF.RemoveReaction(CGF.GameObject, CGF.ReactRo(ExpirableHealingInterrupted))
    Activated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(ExpirableHealingInterrupted))
    Iterate = CGF.IterateReaction(CGF.Rw(ExpirableHealingInterrupted))
    Reactions = CGF.Reactions(Removed, Activated, Iterate)

    def commonUpdate(self):
        playerAvatar = BigWorld.player()
        if not playerAvatar:
            return
        else:
            for expirableGO, expirable in self.reaction(self.Removed):
                if expirable.vehId != getattr(playerAvatar, 'playerVehicleID', 0):
                    continue
                self._guiSessionProvider.invalidateVehicleState(self._VIEW_STATE_ID, battle_constants.DestroyTimerViewState(self._VIEW_STATE_ID, 0.0, None))

            for expirableGO, expirable in self.reaction(self.Activated):
                _setupExpirableCmp(expirable, expirableGO, self.spaceID, playerAvatar)
                self._updateHealingInterrupt(expirable)

            return

    def periodUpdate(self):
        playerAvatar = BigWorld.player()
        if not playerAvatar:
            return
        for expirable in self.reaction(self.Iterate):
            if expirable.vehId != getattr(playerAvatar, 'playerVehicleID', 0):
                continue
            self._updateHealingInterrupt(expirable)

    def _updateHealingInterrupt(self, expirable):
        endtime = expirable.endTime
        if expirable.currentEndTime != endtime:
            expirable.currentEndTime = endtime
            startTime = expirable.startTime
            timeLeft = endtime - startTime
            self._guiSessionProvider.invalidateVehicleState(self._VIEW_STATE_ID, battle_constants.DestroyTimerViewState(self._VIEW_STATE_ID, level=battle_constants.TIMER_VIEW_STATE.CRITICAL, startTime=startTime, totalTime=timeLeft))


class GrinchHudChasedByMissileVehicleStatusEffectSystem(CGF.System):
    _guiSessionProvider = dependency.descriptor(IBattleSessionProvider)
    _VIEW_STATE_ID = grinch_battle_constants.VEHICLE_VIEW_STATE.BEING_CHASED_BY_MISSILE
    _GRINCH_INCOMING_GUIDED_MISSILE_SOUND = 'ev_grinch_ui_ability_guided_missile_incoming'
    Reset = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRo(Vehicle))
    Removed = CGF.RemoveReaction(CGF.GameObject, CGF.ReactRo(ExpirableChasedByMissile))
    Activated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRo(ExpirableChasedByMissile))
    Reactions = CGF.Reactions(Removed, Activated, Reset)

    def __init__(self):
        super(GrinchHudChasedByMissileVehicleStatusEffectSystem, self).__init__()
        self._incomingMissileUUIDs = set()

    def onMappingLoaded(self):
        arena = getattr(BigWorld.player(), 'arena', None)
        if arena is not None:
            arena.onVehicleKilled += self._onVehicleKilled
        return

    def onMappingUnloaded(self):
        arena = getattr(BigWorld.player(), 'arena', None)
        if arena is not None:
            arena.onVehicleKilled -= self._onVehicleKilled
        self._incomingMissileUUIDs.clear()
        return

    def update(self):
        playerAvatar = BigWorld.player()
        if not playerAvatar:
            return
        for expirableGO, _ in self.reaction(self.Removed):
            self._onMissileRemoved(expirableGO)

        for _, vehicle in self.reaction(self.Reset):
            if self._isPlayerVehicle(vehicle, playerAvatar):
                self._resetIncomingMissiles()

        for expirableGO, _ in self.reaction(self.Activated):
            self._onMissileActivated(expirableGO, playerAvatar)

    @staticmethod
    def _isPlayerVehicle(vehicle, playerAvatar):
        return vehicle is not None and vehicle.id == getattr(playerAvatar, 'playerVehicleID', 0)

    def _onMissileActivated(self, expirableGO, playerAvatar):
        vehicle = getVehicleFromGO(self.spaceID, expirableGO)
        if not self._isPlayerVehicle(vehicle, playerAvatar) or not vehicle.isAlive():
            return
        if not self._incomingMissileUUIDs:
            self._guiSessionProvider.invalidateVehicleState(self._VIEW_STATE_ID, battle_constants.DestroyTimerViewState(self._VIEW_STATE_ID, 0.0, battle_constants.TIMER_VIEW_STATE.WARNING, startTime=0.0))
            sound_helpers.play2d(self._GRINCH_INCOMING_GUIDED_MISSILE_SOUND)
        self._incomingMissileUUIDs.add(expirableGO.uuid)

    def _onMissileRemoved(self, expirableGO):
        expirableUUID = expirableGO.uuid
        if expirableUUID not in self._incomingMissileUUIDs:
            return
        self._incomingMissileUUIDs.discard(expirableUUID)
        if not self._incomingMissileUUIDs:
            self._hideStatusEffect()

    def _onVehicleKilled(self, victimID, *_):
        if victimID != getattr(BigWorld.player(), 'playerVehicleID', 0):
            return
        self._incomingMissileUUIDs.clear()
        self._hideStatusEffect()

    def _resetIncomingMissiles(self):
        if not self._incomingMissileUUIDs:
            return
        self._incomingMissileUUIDs.clear()
        self._hideStatusEffect()

    def _hideStatusEffect(self):
        self._guiSessionProvider.invalidateVehicleState(self._VIEW_STATE_ID, battle_constants.DestroyTimerViewState(self._VIEW_STATE_ID, 0.0, None))
        return
