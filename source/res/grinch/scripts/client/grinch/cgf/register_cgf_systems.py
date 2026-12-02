# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/register_cgf_systems.py
from __future__ import absolute_import
import CGF
from GrinchCapturablePointComponent import GrinchCapturablePointComponent
from cgf_script.registration import registerModule
from grinch.cgf.base_healing import GrinchBaseHealingComponent, GrinchBaseHealingSystem
from grinch.cgf.components import ExpirableGrinchGlue, ExpirableGrinchFrost, ExpirableGrinchSonarMarked, ExpirableGrinchSonarRevealed, ExpirableChasedByMissile, ExpirableHealingInterrupted, ExpirableStealth, ExpirableRage, ExpirableUndead
from grinch.cgf.grinch_dart_system import GrinchDartStunnedVehicleStatusEffectSystem
from grinch.cgf.grinch_frozen_effect_system import GrinchFrozenEffectSystem
from grinch.cgf.grinch_sonar_marked_effect_system import GrinchSonarMarkedEffectSystem
from grinch.cgf.grinch_sonar_reveal_system import GrinchSonarRevealEffectSystem
from grinch.cgf.grinch_sounds_manager import GiftPickupAndDeliverSoundSystem, LanguageSwitchSystem, GrinchMusicSystem, GameplayEnterSoundSystem
from grinch.cgf.grinch_stealth_system import GrinchStealthSystem
from grinch.cgf.grinch_rage_system import GrinchRageSystem
from grinch.cgf.grinch_undead_system import GrinchUndeadSystem
from grinch.cgf.missiles import MissileLauncherSystem
from grinch.cgf.presents import PresentStackComponent, PresentComponent, PresentCarrySystem
from grinch.cgf.rocket_acceleration import RocketAccelerationAbilityStateListener
from grinch.cgf.snowstorm_hint import SnowstormHintSystem
from grinch.cgf.sound_components import SoundNotification, ConditionalSound2D, ConditionalSound3D, VehicleSound
from grinch.cgf.sound_components_manager import SoundComponentSystem
from grinch.cgf.ui import GrinchHomebaseMarker, GrinchDeployMarker, GrinchSonarMarker, GrinchDartStunMarker, GrinchRageUndeadMarker, GrinchMinimapMarker, GrinchCapturableMinimapMarker, GrinchHudHomebaseMarkerSystem, GrinchHudMinimapSystem, GrinchHudDeployMarkerSystem, GrinchHudCapturablePointSystem, GrinchHudRageUndeadMarkerSystem, GrinchHudMarkerSystem
from grinch.cgf.ui_veh_status_effects import GrinchHudGrinchHealingInterruptedStatusEffectSystem, GrinchHudChasedByMissileVehicleStatusEffectSystem, GrinchVehicleStatusEffectSystem, GrinchDynComponentTrackerSystem
from grinch.cgf.utils import makeComponentOnParamsPredicate, _grinchPredicate
from grinch_common.grinch_constants import ARENA_BONUS_TYPE_CAPS
_presentCarryPredicate = makeComponentOnParamsPredicate(ARENA_BONUS_TYPE_CAPS.GRINCH, [])

@registerModule
class GrinchClientCGFSystems(object):
    name = 'Grinch Client Module'
    desc = 'Grinch client-side systems'
    group = 'Battle'
    components = [GrinchBaseHealingComponent,
     PresentComponent,
     PresentStackComponent,
     RocketAccelerationAbilityStateListener,
     SoundNotification,
     ConditionalSound2D,
     ConditionalSound3D,
     VehicleSound,
     GrinchHomebaseMarker,
     GrinchDeployMarker,
     GrinchSonarMarker,
     GrinchDartStunMarker,
     GrinchRageUndeadMarker,
     GrinchMinimapMarker,
     GrinchCapturableMinimapMarker,
     GrinchCapturablePointComponent,
     ExpirableGrinchGlue,
     ExpirableGrinchFrost,
     ExpirableGrinchSonarMarked,
     ExpirableGrinchSonarRevealed,
     ExpirableChasedByMissile,
     ExpirableHealingInterrupted,
     ExpirableStealth,
     ExpirableRage,
     ExpirableUndead]
    systems = [CGF.RegisterSystem(GrinchDynComponentTrackerSystem, domain=CGF.Domain.Client, updatePeriod=0.1, predicate=_grinchPredicate),
     CGF.RegisterSystem(GrinchBaseHealingSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate),
     CGF.RegisterSystem(LanguageSwitchSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate),
     CGF.RegisterSystem(GrinchMusicSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate),
     CGF.RegisterSystem(GiftPickupAndDeliverSoundSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate),
     CGF.RegisterSystem(GameplayEnterSoundSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate),
     CGF.RegisterSystem(MissileLauncherSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate),
     CGF.RegisterSystem(PresentCarrySystem, domain=CGF.Domain.Client, predicate=_presentCarryPredicate),
     CGF.RegisterSystem(SnowstormHintSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate),
     CGF.RegisterSystem(GrinchHudHomebaseMarkerSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate),
     CGF.RegisterSystem(GrinchHudCapturablePointSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate),
     CGF.RegisterSystem(GrinchHudMinimapSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate),
     CGF.RegisterSystem(GrinchHudDeployMarkerSystem, domain=CGF.Domain.Client, updatePeriod=0.1, predicate=_grinchPredicate),
     CGF.RegisterSystem(SoundComponentSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate),
     CGF.RegisterSystem(GrinchHudRageUndeadMarkerSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,)),
     CGF.RegisterSystem(GrinchHudMarkerSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,)),
     CGF.RegisterSystem(GrinchHudGrinchHealingInterruptedStatusEffectSystem, domain=CGF.Domain.Client, updatePeriod=0.1, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,)),
     CGF.RegisterSystem(GrinchHudChasedByMissileVehicleStatusEffectSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,)),
     CGF.RegisterSystem(GrinchDartStunnedVehicleStatusEffectSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,)),
     CGF.RegisterSystem(GrinchFrozenEffectSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,)),
     CGF.RegisterSystem(GrinchSonarMarkedEffectSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,)),
     CGF.RegisterSystem(GrinchSonarRevealEffectSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,)),
     CGF.RegisterSystem(GrinchStealthSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,)),
     CGF.RegisterSystem(GrinchRageSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,)),
     CGF.RegisterSystem(GrinchUndeadSystem, domain=CGF.Domain.Client, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,)),
     CGF.RegisterSystem(GrinchVehicleStatusEffectSystem, domain=CGF.Domain.Client, updatePeriod=0.3, predicate=_grinchPredicate, updateAfter=(GrinchDynComponentTrackerSystem,))]
