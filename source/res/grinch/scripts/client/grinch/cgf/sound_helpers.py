# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/sound_helpers.py
from __future__ import absolute_import
import logging
import WWISE
import BigWorld
import CGF
import SoundGroups
from Math import Matrix
from constants import IS_CLIENT
from shared_utils import findFirst
if IS_CLIENT:
    from Vehicle import Vehicle
_logger = logging.getLogger(__name__)

def getVehicle(go, spaceID):
    hierarchy = CGF.findHierarchySingleton(spaceID)
    parent = hierarchy.getTopMostParent(go)
    return parent.findRead(Vehicle) if parent else None


def play2d(soundName):
    SoundGroups.g_instance.playSound2D(soundName)


def play3d(soundName, go, spaceID):
    hierarchy = CGF.findHierarchySingleton(spaceID)
    parent = hierarchy.getTopMostParent(go)
    transform = parent.findRead(CGF.TransformComponent)
    if transform is not None:
        SoundGroups.g_instance.playSoundPos(soundName, transform.worldPosition)
    return


def playSoundPos(soundName, position):
    SoundGroups.g_instance.playSoundPos(soundName, position)


def getPlayerVehicleDistToGO(spaceID, goPosition=None, go=None):
    if goPosition is None and go is None:
        return
    if goPosition is None and go:
        hierarchy = CGF.findHierarchySingleton(spaceID)
        parent = hierarchy.getTopMostParent(go)
        transform = parent.findRead(CGF.TransformComponent)
        goPosition = transform.worldPosition
    avatar = BigWorld.player()
    vehicle = avatar.getVehicleAttached()
    if vehicle:
        vehiclePos = vehicle.position
        return vehiclePos.distTo(goPosition)
    else:
        return


def isPlayerVehicle(vehicle):
    playerVehicle = getPlayerVehicle()
    if playerVehicle:
        if vehicle.id == playerVehicle.id:
            return True
    return False


def getPlayerVehicle():
    avatar = BigWorld.player()
    vehicle = avatar.getVehicleAttached()
    return vehicle


def isPlayerTeam(vehicle):
    return vehicle.publicInfo.team == BigWorld.player().team if vehicle else False


def createSoundObject(soundObjectName, position):
    mProv = Matrix()
    mProv.translation = position
    soundObject = SoundGroups.g_instance.WWgetSoundObject(soundObjectName, mProv)
    return soundObject


def get3DSound(soundObjectName, soundEventName, pos):
    sound = SoundGroups.g_instance.WWgetSoundPos(soundEventName, soundObjectName, pos)
    return sound


def getSoundObject(sound):
    return sound.getSoundObject() if sound else None


def playVehiclePart(soundName, vehicle, partIndex):
    appearance = vehicle.appearance
    if appearance is None:
        _logger.warning("Couldn't play sound. Appearance is None. Part index: %s", partIndex)
        return
    else:
        engineAudition = appearance.engineAudition
        if engineAudition:
            engineAudition.getSoundObject(partIndex).play(soundName)
        else:
            SoundGroups.g_instance.playSoundPos(soundName, vehicle.position)
        return


def playNotification(notificationName):
    soundNotifications = getattr(BigWorld.player(), 'soundNotifications', None)
    if soundNotifications is not None:
        soundNotifications.play(notificationName)
    return


def _getVehicleSoundComponent(vehicle):
    from .sound_components import VehicleSoundComponent
    if vehicle is not None and vehicle.appearance is not None and vehicle.isAlive():
        vehicleSoundComponent = vehicle.appearance.findComponentByType(VehicleSoundComponent)
        if not vehicleSoundComponent:
            vehicleSoundComponent = VehicleSoundComponent(vehicle)
            vehicle.appearance.addTempGameObject(vehicleSoundComponent, 'sound_object')
        return vehicleSoundComponent
    else:
        return


def playVehicleSound(event, vehicle):
    soundComponent = _getVehicleSoundComponent(vehicle)
    if soundComponent is not None:
        soundComponent.play(event)
    return


def hasVehicleSound(event, vehicle):
    soundComponent = _getVehicleSoundComponent(vehicle)
    return False if soundComponent is None else bool(findFirst(lambda soundObj: soundObj.name == event, soundComponent.soundObjects))


def setState(name, value):
    WWISE.WW_setState(name, value)


def setRTCP(name, value):
    WWISE.WW_setRTCPGlobal(name, value)


def getEventInfo(eventName, param):
    soundNotifications = getattr(BigWorld.player(), 'soundNotifications', None)
    return soundNotifications.getEventInfo(eventName, param) if soundNotifications is not None else None
