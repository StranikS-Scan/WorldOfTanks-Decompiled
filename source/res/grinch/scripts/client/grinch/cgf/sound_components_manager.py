# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/sound_components_manager.py
from __future__ import absolute_import
import BigWorld
import CGF
import logging
from . import sound_helpers
from helpers import isPlayerAvatar
from .sound_components import SoundNotification, ConditionalSound2D, ConditionalSound3D, VehicleSound
_logger = logging.getLogger(__name__)

class SoundComponentSystem(CGF.System):
    __TIME_BEETWEN_UNIQUE_EVENT = 0.5
    NotificationRemoved = CGF.RemoveReaction(CGF.ReactRo(SoundNotification), CGF.GameObject)
    Sound2DRemoved = CGF.RemoveReaction(CGF.ReactRo(ConditionalSound2D))
    Sound3DRemoved = CGF.RemoveReaction(CGF.ReactRo(ConditionalSound3D), CGF.GameObject)
    VehicleSoundRemoved = CGF.RemoveReaction(CGF.ReactRo(VehicleSound))
    NotificationCreated = CGF.CreateReaction(CGF.ReactRo(SoundNotification), CGF.GameObject)
    Sound2DCreated = CGF.CreateReaction(CGF.ReactRo(ConditionalSound2D))
    Sound3DCreated = CGF.CreateReaction(CGF.ReactRo(ConditionalSound3D), CGF.GameObject)
    VehicleSoundCreated = CGF.CreateReaction(CGF.ReactRw(VehicleSound), CGF.GameObject)
    Reactions = CGF.Reactions(NotificationRemoved, Sound2DRemoved, Sound3DRemoved, VehicleSoundRemoved, NotificationCreated, Sound2DCreated, Sound3DCreated, VehicleSoundCreated)

    def __init__(self):
        super(SoundComponentSystem, self).__init__()
        self.__pendingVehicles = None
        self.__lastUniqueEventTimeExecution = {}
        return

    def onMappingUnloaded(self):
        self.__pendingVehicles = None
        self.__lastUniqueEventTimeExecution = {}
        if isPlayerAvatar():
            playerAvatar = BigWorld.player()
            playerAvatar.onVehicleEnterWorld -= self.__onVehicleEnterWorld
        return

    def update(self):
        for sound, go in self.reaction(self.NotificationRemoved):
            self.__playNotification(sound.onExitNotification, sound.conditions)

        for sound in self.reaction(self.Sound2DRemoved):
            self.__play2d(sound.onExitSound, sound.conditions)

        for sound, go in self.reaction(self.Sound3DRemoved):
            self.__play3d(sound.onExitSound, go, sound.conditions)

        for sound in self.reaction(self.VehicleSoundRemoved):
            self.__onExitVehicleSound(sound)

        for sound, go in self.reaction(self.NotificationCreated):
            if sound.onlyForPlayerVehicle:
                vehicle = sound_helpers.getVehicle(go, self.spaceID)
                if vehicle and not vehicle.isPlayerVehicle:
                    continue
            self.__playNotification(sound.onEnterNotification, sound.conditions, sound.isUnique)

        for sound in self.reaction(self.Sound2DCreated):
            self.__play2d(sound.onEnterSound, sound.conditions)

        for sound, go in self.reaction(self.Sound3DCreated):
            self.__play3d(sound.onEnterSound, go, sound.conditions)

        for sound, go in self.reaction(self.VehicleSoundCreated):
            self.__onEnterVehicleSound(sound, go)

    def __onEnterVehicleSound(self, sound, go):
        vehicle = sound_helpers.getVehicle(go, self.spaceID)
        if not vehicle:
            _logger.warning("onEnterVehicleSound: Couldn't find vehicle! go=%s, spaceID=%s", go, self.spaceID)
            return
        else:
            sound.vehicle = vehicle
            soundObjIndex = sound.getSoundObjectIndex()
            enterSound = sound.onEnterSound
            if not vehicle.isPlayerVehicle and sound.onEnterSoundNPC:
                enterSound = sound.onEnterSoundNPC
            soundConditions = sound.conditions
            if not hasattr(vehicle, 'appearance') or vehicle.appearance is None:
                if soundObjIndex is not None:
                    self.__registerPendingVehicle(vehicle.id, self.__playVehiclePart, (enterSound, soundObjIndex, soundConditions))
                else:
                    self.__registerPendingVehicle(vehicle.id, self.__playVehicleRoot, (enterSound, soundConditions))
            elif soundObjIndex is not None:
                self.__playVehiclePart(vehicle, enterSound, soundObjIndex, soundConditions)
            else:
                self.__playVehicleRoot(vehicle, enterSound, soundConditions)
            return

    def __onExitVehicleSound(self, sound):
        vehicle = sound.vehicle
        if not vehicle:
            _logger.warning("onExitVehicleSound:Couldn't find vehicle! spaceID=%s", self.spaceID)
            return
        else:
            soundObjIndex = sound.getSoundObjectIndex()
            if not hasattr(vehicle, 'appearance') or vehicle.appearance is None:
                _logger.info("Couldn't find appearance in the vehicle id=%d", vehicle.id)
            else:
                onExitSound = sound.onExitSound
                if not vehicle.isPlayerVehicle and sound.onExitSoundNPC:
                    onExitSound = sound.onExitSoundNPC
                if soundObjIndex is not None:
                    self.__playVehiclePart(vehicle, onExitSound, soundObjIndex, sound.conditions)
                else:
                    self.__playVehicleRoot(vehicle, onExitSound, sound.conditions)
            return

    def __checkConditions(self, conditionsStr, vehicle=None):
        if not conditionsStr:
            return True
        conditions = conditionsStr.split()
        for condition in conditions:
            if not self.__checkAvatarCondition(condition, vehicle):
                return False

        return True

    def __checkAvatarCondition(self, condition, vehicle=None):
        if condition == 'only_for_player':
            return sound_helpers.isPlayerVehicle(vehicle)
        if condition == 'player_team_only':
            return sound_helpers.isPlayerTeam(vehicle)
        _logger.warning('Found unknown condition: %s', condition)
        return False

    def __playNotification(self, notificationName, conditionsStr, isUnique=False):
        isPlay = True
        if isUnique:
            lastTime = self.__lastUniqueEventTimeExecution.get(notificationName, 0)
            self.__lastUniqueEventTimeExecution[notificationName] = BigWorld.time()
            isPlay = BigWorld.time() - lastTime > self.__TIME_BEETWEN_UNIQUE_EVENT
        if notificationName and self.__checkConditions(conditionsStr) and isPlay:
            sound_helpers.playNotification(notificationName)

    def __play2d(self, soundName, conditionsStr):
        if soundName and self.__checkConditions(conditionsStr):
            sound_helpers.play2d(soundName)

    def __play3d(self, soundName, go, conditionsStr):
        if soundName and self.__checkConditions(conditionsStr):
            sound_helpers.play3d(soundName, go, self.spaceID)

    def __playVehicleRoot(self, vehicle, soundName, conditionsStr):
        if soundName and vehicle and self.__checkConditions(conditionsStr, vehicle):
            sound_helpers.playVehicleSound(soundName, vehicle)

    def __playVehiclePart(self, vehicle, soundName, partIndex, conditionsStr):
        if soundName and vehicle and self.__checkConditions(conditionsStr, vehicle):
            sound_helpers.playVehiclePart(soundName, vehicle, partIndex)

    def __registerPendingVehicle(self, vehicleID, cb, arguments):
        if self.__pendingVehicles is None:
            self.__pendingVehicles = {}
            BigWorld.player().onVehicleEnterWorld += self.__onVehicleEnterWorld
        self.__pendingVehicles[vehicleID] = (cb, arguments)
        return

    def __onVehicleEnterWorld(self, vehicle):
        vehicleId = vehicle.id
        if vehicleId in self.__pendingVehicles:
            cb, args = self.__pendingVehicles[vehicleId]
            _logger.info('Play postponed sound for vehicleID=%s, callback=%cb, arguments=%s', vehicleId, cb, args)
            cb(vehicle, *args)
            del self.__pendingVehicles[vehicleId]
