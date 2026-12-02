# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/rocket_acceleration.py
from __future__ import absolute_import
import CGF
from GenericComponents import VSEComponent
from cgf_components.rocket_acceleration_component import SoundEvents
from cgf_script.registration import ComponentProperty, registerComponent

@registerComponent
class RocketAccelerationAbilityStateListener(object):
    editorTitle = 'Rocket Accelerator Ability State Listener'
    category = 'Rocket Accelerator Ability'
    domain = CGF.Domain.Client
    vseComponent = ComponentProperty(type=CGF.PropertyType.Link, editorName='VS Plan', value=VSEComponent)
    start = ComponentProperty(type=CGF.PropertyType.Link, editorName='Start Object', value=CGF.GameObject)
    idle = ComponentProperty(type=CGF.PropertyType.Link, editorName='Idle Object', value=CGF.GameObject)
    end = ComponentProperty(type=CGF.PropertyType.Link, editorName='Stop Object', value=CGF.GameObject)
    sound_l = ComponentProperty(type=CGF.PropertyType.Link, editorName='Left Sound', value=CGF.GameObject)
    sound_r = ComponentProperty(type=CGF.PropertyType.Link, editorName='Right Sound', value=CGF.GameObject)
    startDuration = ComponentProperty(type=CGF.PropertyType.Float, editorName='Start Duration', value=0.2)
    endDuration = ComponentProperty(type=CGF.PropertyType.Float, editorName='End Duration', value=0.2)
    soundReady = ComponentProperty(type=CGF.PropertyType.String, editorName='Ready sound', value=SoundEvents.ROCKET_ACCELERATION_READY)
    soundActivePC = ComponentProperty(type=CGF.PropertyType.String, editorName='Active PC sound', value=SoundEvents.ROCKET_ACCELERATION_ACTIVE_PC)
    soundActiveNPC = ComponentProperty(type=CGF.PropertyType.String, editorName='Active NPC sound', value=SoundEvents.ROCKET_ACCELERATION_ACTIVE_NPC)
    soundStopPC = ComponentProperty(type=CGF.PropertyType.String, editorName='Stop PC sound', value=SoundEvents.ROCKET_ACCELERATION_STOP_PC)
    soundStopNPC = ComponentProperty(type=CGF.PropertyType.String, editorName='Stop NPC sound', value=SoundEvents.ROCKET_ACCELERATION_STOP_NPC)
    soundDisable = ComponentProperty(type=CGF.PropertyType.String, editorName='Disable sound', value=SoundEvents.ROCKET_ACCELERATION_DISABLE)
    soundEmpty = ComponentProperty(type=CGF.PropertyType.String, editorName='Empty sound', value=SoundEvents.ROCKET_ACCELERATION_EMPTY)
