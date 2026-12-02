# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/visual_script_client/sound_blocks.py
from __future__ import absolute_import
import logging
import BigWorld
from visual_script import ASPECT
from visual_script.block import Block, Meta
from visual_script.dependency import dependencyImporter
from visual_script.misc import errorVScript, EDITOR_TYPE
from visual_script.slot_types import SLOT_TYPE, arrayOf
BattleReplay, SoundGroups, MusicControllerWWISE, helpers, Vehicular, tankStructure = dependencyImporter('BattleReplay', 'SoundGroups', 'MusicControllerWWISE', 'helpers', 'Vehicular', 'vehicle_systems.tankStructure')
_logger = logging.getLogger(__name__)

class SoundMeta(Meta):

    @classmethod
    def blockColor(cls):
        pass

    @classmethod
    def blockCategory(cls):
        pass

    @classmethod
    def blockIcon(cls):
        pass

    @classmethod
    def blockAspects(cls):
        return [ASPECT.CLIENT, ASPECT.HANGAR]


class PlaySound(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(PlaySound, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._sound = self._makeDataInputSlot('soundToPlay', SLOT_TYPE.SOUND)
        self._out = self._makeEventOutputSlot('out')
        self._onSoundStop = self._makeEventOutputSlot('onSoundStop')

    def _execute(self):
        sound = self._sound.getValue()
        if sound:
            sound.setCallback(self.__onSoundEnd)
            if not sound.play():
                self._onSoundStop.call()
        self._out.call()

    def __onSoundEnd(self, sound):
        self._onSoundStop.call()


class StopSound(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(StopSound, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._sound = self._makeDataInputSlot('sound', SLOT_TYPE.SOUND)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        sound = self._sound.getValue()
        if sound:
            sound.stop()
        self._out.call()


class Create2DSound(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(Create2DSound, self).__init__(*args, **kwargs)
        self._soundName = self._makeDataInputSlot('soundName', SLOT_TYPE.STR)
        self._sound = self._makeDataOutputSlot('sound', SLOT_TYPE.SOUND, self._execute)

    def _execute(self):
        sound = SoundGroups.g_instance.getSound2D(self._soundName.getValue())
        if sound:
            self._sound.setValue(sound)


class Create3DSound(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(Create3DSound, self).__init__(*args, **kwargs)
        self._soundName = self._makeDataInputSlot('soundName', SLOT_TYPE.STR)
        self._soundObjectName = self._makeDataInputSlot('soundObjectName', SLOT_TYPE.STR)
        self._position = self._makeDataInputSlot('position', SLOT_TYPE.VECTOR3)
        self._sound = self._makeDataOutputSlot('sound', SLOT_TYPE.SOUND, self._execute)

    def _execute(self):
        sound = SoundGroups.g_instance.WWgetSoundPos(self._soundName.getValue(), self._soundObjectName.getValue(), self._position.getValue())
        if sound:
            self._sound.setValue(sound)


class SetMutedSounds(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(SetMutedSounds, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._soundNames = self._makeDataInputSlot('soundNames', arrayOf(SLOT_TYPE.STR))
        self._out = self._makeEventOutputSlot('out')

    def validate(self):
        return super(SetMutedSounds, self).validate()

    def _execute(self):
        avatar = BigWorld.player()
        if avatar:
            if self._soundNames.hasValue():
                avatar.muteSounds(self._soundNames.getValue())
            else:
                avatar.muteSounds(())
        self._out.call()

    @classmethod
    def blockAspects(cls):
        return [ASPECT.CLIENT]


class PlayCombatMusic(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(PlayCombatMusic, self).__init__(*args, **kwargs)
        self._play = self._makeEventInputSlot('play', self._doPlay)
        self._stop = self._makeEventInputSlot('stop', self._doMute)
        self._musicId = self._makeDataInputSlot('music', SLOT_TYPE.STR, EDITOR_TYPE.ENUM_SELECTOR)
        self._musicId.setEditorData(['wwmusicLoading',
         'wwmusicRelaxed',
         'wwmusicIntensive',
         'wwmusicStop',
         'wwmusicEndbattleStop',
         'wwmusicResultWin',
         'wwmusicResultDrawn',
         'wwmusicResultDefeat'])
        self._out = self._makeEventOutputSlot('out')

    def _doPlay(self):
        self._execute(True)
        self._out.call()

    def _doMute(self):
        self._execute(False)
        self._out.call()

    def _execute(self, play):
        if helpers.isPlayerAvatar():
            avatar = BigWorld.player()
            arenaType = avatar.arena.arenaType
            if arenaType.wwmusicSetup is not None:
                musicId = self._musicId.getValue()
                soundEventName = arenaType.wwmusicSetup.get(musicId, None)
                if soundEventName:
                    self.__combatMusic = SoundGroups.g_instance.getSound2D(soundEventName)
                    if self.__combatMusic is not None:
                        if play:
                            if not self.__combatMusic.isPlaying and not BattleReplay.g_replayCtrl.isTimeWarpInProgress:
                                self.__combatMusic.play()
                        elif self.__combatMusic.isPlaying:
                            self.__combatMusic.stop()
                        return
                elif musicId in arenaType.wwmusicSetup:
                    return
        errorVScript(self, "Can't play combat music")
        return

    @classmethod
    def blockAspects(cls):
        return [ASPECT.CLIENT]


class SetMusicSkipArenaChanges(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(SetMusicSkipArenaChanges, self).__init__(*args, **kwargs)
        self._set = self._makeEventInputSlot('play', self._execute)
        self._skip = self._makeDataInputSlot('skip', SLOT_TYPE.BOOL)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        MusicControllerWWISE.g_musicController.skipArenaChanges = self._skip.getValue()
        self._out.call()

    @classmethod
    def blockAspects(cls):
        return [ASPECT.CLIENT]


class SetSoundRTPC(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(SetSoundRTPC, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._setValue)
        self._out = self._makeEventOutputSlot('out')
        self._soundIn = self._makeDataInputSlot('soundIn', SLOT_TYPE.SOUND)
        self._soundOut = self._makeDataOutputSlot('soundOut', SLOT_TYPE.SOUND, None)
        self._rtpcName = self._makeDataInputSlot('rtpcName', SLOT_TYPE.STR)
        self._rtpcValue = self._makeDataInputSlot('rtpcValue', SLOT_TYPE.FLOAT)
        return

    def _setValue(self):
        sound = self._soundIn.getValue()
        if sound:
            sound.setRTPC(self._rtpcName.getValue(), self._rtpcValue.getValue())
        self._soundOut.setValue(sound)
        self._out.call()


class SetGlobalSoundRTPC(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(SetGlobalSoundRTPC, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._setValue)
        self._out = self._makeEventOutputSlot('out')
        self._rtpcName = self._makeDataInputSlot('rtpcName', SLOT_TYPE.STR)
        self._rtpcValue = self._makeDataInputSlot('rtpcValue', SLOT_TYPE.FLOAT)

    def _setValue(self):
        SoundGroups.g_instance.setGlobalRTPC(self._rtpcName.getValue(), self._rtpcValue.getValue())
        self._out.call()


class SetSoundSwitch(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(SetSoundSwitch, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._setValue)
        self._out = self._makeEventOutputSlot('out')
        self._soundIn = self._makeDataInputSlot('soundIn', SLOT_TYPE.SOUND)
        self._soundOut = self._makeDataOutputSlot('soundOut', SLOT_TYPE.SOUND, None)
        self._switchName = self._makeDataInputSlot('switchName', SLOT_TYPE.STR)
        self._switchValue = self._makeDataInputSlot('switchValue', SLOT_TYPE.STR)
        return

    def _setValue(self):
        sound = self._soundIn.getValue()
        if sound:
            sound.setSwitch(self._switchName.getValue(), self._switchValue.getValue())
        self._soundOut.setValue(sound)
        self._out.call()


class GetSoundName(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(GetSoundName, self).__init__(*args, **kwargs)
        self._sound = self._makeDataInputSlot('sound', SLOT_TYPE.SOUND)
        self._name = self._makeDataOutputSlot('name', SLOT_TYPE.STR, self._execute)

    def _execute(self):
        sound = self._sound.getValue()
        if sound:
            self._name.setValue(sound.name)
        else:
            self._name.setValue('')


class IsSoundPlaying(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(IsSoundPlaying, self).__init__(*args, **kwargs)
        self._sound = self._makeDataInputSlot('sound', SLOT_TYPE.SOUND)
        self._isPlaying = self._makeDataOutputSlot('isPlaying', SLOT_TYPE.BOOL, self._execute)

    def _execute(self):
        sound = self._sound.getValue()
        if sound:
            self._isPlaying.setValue(sound.isPlaying)
        else:
            self._isPlaying.setValue(False)


class PlayGlobalSound(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(PlayGlobalSound, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._sound = self._makeDataInputSlot('soundToPlay', SLOT_TYPE.STR)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        SoundGroups.g_instance.playSound2D(self._sound.getValue())
        self._out.call()


class SetGlobalSoundSwitch(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(SetGlobalSoundSwitch, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._setValue)
        self._out = self._makeEventOutputSlot('out')
        self._switchName = self._makeDataInputSlot('switchName', SLOT_TYPE.STR)
        self._switchValue = self._makeDataInputSlot('switchValue', SLOT_TYPE.STR)

    def _setValue(self):
        SoundGroups.g_instance.setSwitch(self._switchName.getValue(), self._switchValue.getValue())
        self._out.call()


class SetGlobalSoundState(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(SetGlobalSoundState, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._setValue)
        self._out = self._makeEventOutputSlot('out')
        self._stateGroupName = self._makeDataInputSlot('stateGroupName', SLOT_TYPE.STR)
        self._stateName = self._makeDataInputSlot('stateName', SLOT_TYPE.STR)

    def _setValue(self):
        SoundGroups.g_instance.setState(self._stateGroupName.getValue(), self._stateName.getValue())
        self._out.call()


class TriggerSoundOnEngine(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(TriggerSoundOnEngine, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._object = self._makeDataInputSlot('gameObjectLink', SLOT_TYPE.GAME_OBJECT)
        self._eventName = self._makeDataInputSlot('soundToPlay', SLOT_TYPE.STR)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        vehicleGameObject = self._object.getValue()
        if vehicleGameObject is not None:
            audition = vehicleGameObject.findWrite(Vehicular.VehicleAudition)
            if audition is not None:
                soundName = self._eventName.getValue()
                soundObj = audition.getSoundObject(tankStructure.TankSoundObjectsIndexes.ENGINE)
                if soundObj is not None:
                    soundObj.play(soundName)
                else:
                    _logger.warning('Could not find audition sound object for %s', soundName)
            else:
                _logger.debug('Could not find vehicle audition component')
        else:
            _logger.debug('Vehicle game object is None')
        self._out.call()
        return


class ScheduleDelayedSound2D(Block, SoundMeta):

    def __init__(self, *args, **kwargs):
        super(ScheduleDelayedSound2D, self).__init__(*args, **kwargs)
        self._start = self._makeEventInputSlot('start', self.__start)
        self._stop = self._makeEventInputSlot('stop', self.__stop)
        self._remainingTime = self._makeDataInputSlot('remainingTime', SLOT_TYPE.FLOAT)
        self._timeBeforeEnd = self._makeDataInputSlot('timeBeforeEnd', SLOT_TYPE.FLOAT)
        self._threshold = self._makeDataInputSlot('threshold', SLOT_TYPE.FLOAT)
        self._sound = self._makeDataInputSlot('sound', SLOT_TYPE.SOUND)
        self._startOut = self._makeEventOutputSlot('startOut')
        self._stopOut = self._makeEventOutputSlot('stopOut')
        self.__timerCallbackID = None
        self.__initDefaults()
        return

    def captionText(self):
        pass

    def onFinishScript(self):
        self.__stopSound()
        self.__cancelTimer()

    def __initDefaults(self):
        self._remainingTime.setDefaultValue(0.0)
        self._timeBeforeEnd.setDefaultValue(0.0)
        self._threshold.setDefaultValue(0.0)

    def __start(self):
        remainingTime = self._remainingTime.getValue()
        timeBeforeEnd = self._timeBeforeEnd.getValue()
        threshold = self._threshold.getValue()
        self.__cancelTimer()
        if remainingTime >= threshold:
            delay = remainingTime - timeBeforeEnd
            if delay > 0.0:
                self.__startTimer(delay)
            else:
                self.__playSound()
        self._startOut.call()

    def __stop(self):
        self.__cancelTimer()
        self._stopOut.call()

    def __startTimer(self, delay):
        self.__timerCallbackID = BigWorld.callback(delay, self.__playSoundAfterDelay)

    def __cancelTimer(self):
        if self.__timerCallbackID is not None:
            BigWorld.cancelCallback(self.__timerCallbackID)
            self.__timerCallbackID = None
        return

    def __playSoundAfterDelay(self):
        self.__timerCallbackID = None
        self.__playSound()
        return

    def __playSound(self):
        sound = self._sound.getValue()
        if sound.isPlaying:
            return
        sound.play()

    def __stopSound(self):
        sound = self._sound.getValue()
        sound.stop()


class PlaySoundOnVehicleSoundObject(Block, SoundMeta):
    _TANK_SOUND_OBJ_NAME_TO_INDEX = {'chassis': tankStructure.TankSoundObjectsIndexes.CHASSIS,
     'engine': tankStructure.TankSoundObjectsIndexes.ENGINE,
     'gun': tankStructure.TankSoundObjectsIndexes.GUN,
     'hit': tankStructure.TankSoundObjectsIndexes.HIT,
     'count': tankStructure.TankSoundObjectsIndexes.COUNT}

    def __init__(self, *args, **kwargs):
        super(PlaySoundOnVehicleSoundObject, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._vehicle = self._makeDataInputSlot('vehicle', SLOT_TYPE.VEHICLE)
        self._soundObjId = self._makeDataInputSlot('soundObjID', SLOT_TYPE.STR, EDITOR_TYPE.ENUM_SELECTOR)
        self._soundObjId.setEditorData(list(self._TANK_SOUND_OBJ_NAME_TO_INDEX.keys()))
        self._sndName = self._makeDataInputSlot('soundName', SLOT_TYPE.STR)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        vehicle = self._vehicle.getValue()
        if vehicle and vehicle.appearance and vehicle.appearance.engineAudition:
            soundObjectIndex = self._TANK_SOUND_OBJ_NAME_TO_INDEX.get(self._soundObjId.getValue(), None)
            if soundObjectIndex is None:
                soundObjectIndex = tankStructure.TankSoundObjectsIndexes.CHASSIS
            soundObject = vehicle.appearance.engineAudition.getSoundObject(soundObjectIndex)
            if soundObject:
                soundObject.play(self._sndName.getValue())
        self._out.call()
        return
