# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/snowstorm_hint.py
from __future__ import absolute_import
import CGF
from Triggers import AreaTriggerComponent
from grinch.cgf.utils import getVehicleFromGO
from grinch_common.cgf.snowstorm import GrinchSnowstormTriggerComponent
from helpers import dependency
from skeletons.gui.battle_session import IBattleSessionProvider

class SnowstormHintSystem(CGF.System):
    __guiSessionProvider = dependency.descriptor(IBattleSessionProvider)
    Deactivated = CGF.DeactivateReaction(CGF.ReactRw(GrinchSnowstormTriggerComponent))
    Activated = CGF.ActivateReaction(CGF.ReactRw(GrinchSnowstormTriggerComponent))
    TriggerAccess = CGF.AccessReaction(CGF.Rw(AreaTriggerComponent))
    Reactions = CGF.Reactions(Deactivated, Activated, TriggerAccess)

    def update(self):
        triggerAccess = self.reaction(self.TriggerAccess)
        for grinchSnowstormTriggerComponent in self.reaction(self.Deactivated):
            areaTrigger = triggerAccess.find(grinchSnowstormTriggerComponent.trigger)
            if not areaTrigger:
                continue
            if grinchSnowstormTriggerComponent.enterReactionId is not None:
                areaTrigger.removeEnterReaction(grinchSnowstormTriggerComponent.enterReactionId)
            if grinchSnowstormTriggerComponent.exitReactionId is not None:
                areaTrigger.removeExitReaction(grinchSnowstormTriggerComponent.exitReactionId)

        for grinchSnowstormTriggerComponent in self.reaction(self.Activated):
            areaTrigger = triggerAccess.find(grinchSnowstormTriggerComponent.trigger)
            if not areaTrigger:
                continue
            grinchSnowstormTriggerComponent.enterReactionId = areaTrigger.addEnterReaction(self.__onEnter)
            grinchSnowstormTriggerComponent.exitReactionId = areaTrigger.addExitReaction(self.__onExit)

        return

    def __onEnter(self, gameObject, snowstormGO):
        vehicle = getVehicleFromGO(self.spaceID, gameObject)
        if not vehicle:
            return
        if not vehicle.isAlive():
            return
        from gui.battle_control import avatar_getter
        if vehicle.id == avatar_getter.getPlayerVehicleID():
            from gui.battle_control import battle_constants
            self.__guiSessionProvider.invalidateVehicleState(battle_constants.VEHICLE_VIEW_STATE.WARNING_ZONE, battle_constants.DestroyTimerViewState(battle_constants.VEHICLE_VIEW_STATE.WARNING_ZONE, 0.0, battle_constants.TIMER_VIEW_STATE.WARNING, startTime=0.0))

    def __onExit(self, gameObject, snowstormGO):
        vehicle = getVehicleFromGO(self.spaceID, gameObject)
        if not vehicle:
            return
        from gui.battle_control import avatar_getter
        if vehicle.id == avatar_getter.getPlayerVehicleID():
            from gui.battle_control import battle_constants
            self.__guiSessionProvider.invalidateVehicleState(battle_constants.VEHICLE_VIEW_STATE.WARNING_ZONE, battle_constants.DestroyTimerViewState.makeCloseTimerState(battle_constants.VEHICLE_VIEW_STATE.WARNING_ZONE))
