# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/common/grinch_common/cgf/register_cgf_components.py
from __future__ import absolute_import
from CGF import registerModule
from .capturable_point import GrinchAnnouncementCooldownComponent, GrinchBaseTurretComponent, GrinchBaseTurretSpawnTarget, GrinchPointPenalty, GrinchDefenceTurretEmplacement
from .common_components import GrinchTeamComponent, GrinchVulnerabilityConfigComponent
from .freezing import AwaitingFreezingComponent, GrinchFreezingConfigComponent, GrinchFreezingTriggerComponent
from .heal_ability import GrinchHealZoneConfigComponent, GrinchHealZoneTriggerComponent
from .healing_base import GrinchHealingBaseComponent, IsAtHealBaseComponent
from .missiles import OnMissileDisappearComponent, GrinchMissileCollisionComponent, ExplosionAreaTriggerComponent, GrinchMissileLauncherComponent, GrinchMissileLauncherStateComponent, GrinchTrackerComponent, MissilePivotPoint
from .presents import StolenPresentsComponent, DeliveredPresentComponent, PresentDeliverableComponent, BigPresentDeliverableComponent, IsAtHomebaseComponent, GrinchNavmeshPositionTrackerComponent, GrinchNavmeshPositionHolderComponent, PresentDeliveryAreaTriggerComponent, GrinchPresentInAbyss, GrinchPresentMidgameSpawnTarget, HomebaseComponent, PresentPickupAreaTriggerComponent, PresentSunflowerHolder, PresentSunflowerSeed, GrinchPresentCoreSpawnTarget, GrinchPresentEarlygameSpawnTargetA, GrinchPresentEarlygameSpawnTargetB, GrinchPresentEarlygameSpawnTargetC, GrinchPresentEarlygameSpawnTarget, GrinchPresentLategameSpawnTarget, GrinchPresentIslandSpawnTarget, GrinchCaptureRewardSpawnTarget, GrinchPresentCenterSpawnTarget, GrinchPresentOutskirtSpawnTarget, GrinchBigPresentSpawnTarget, GrinchBotSpawnTarget
from .snowstorm import GrinchSnowstormTriggerComponent, GrinchSnowstormTarget
from .sonar import GrinchSonarComponent, GrinchSonarTriggerComponent, GrinchChainedActivationComponent, GrinchChainedActivationControllerComponent

@registerModule
class GrinchCommonCGFSystems(object):
    name = 'Grinch Common Module'
    desc = 'Grinch common-side systems'
    group = 'Battle'
    components = [GrinchPointPenalty,
     GrinchDefenceTurretEmplacement,
     GrinchBaseTurretSpawnTarget,
     GrinchBaseTurretComponent,
     GrinchAnnouncementCooldownComponent,
     GrinchTeamComponent,
     GrinchVulnerabilityConfigComponent,
     GrinchFreezingTriggerComponent,
     GrinchFreezingConfigComponent,
     AwaitingFreezingComponent,
     GrinchHealZoneTriggerComponent,
     GrinchHealZoneConfigComponent,
     GrinchHealingBaseComponent,
     IsAtHealBaseComponent,
     GrinchTrackerComponent,
     GrinchMissileCollisionComponent,
     ExplosionAreaTriggerComponent,
     OnMissileDisappearComponent,
     GrinchMissileLauncherStateComponent,
     GrinchMissileLauncherComponent,
     MissilePivotPoint,
     PresentSunflowerHolder,
     PresentSunflowerSeed,
     PresentPickupAreaTriggerComponent,
     PresentDeliveryAreaTriggerComponent,
     PresentDeliverableComponent,
     BigPresentDeliverableComponent,
     HomebaseComponent,
     IsAtHomebaseComponent,
     DeliveredPresentComponent,
     StolenPresentsComponent,
     GrinchPresentCoreSpawnTarget,
     GrinchPresentEarlygameSpawnTargetA,
     GrinchPresentEarlygameSpawnTargetB,
     GrinchPresentEarlygameSpawnTargetC,
     GrinchPresentEarlygameSpawnTarget,
     GrinchPresentMidgameSpawnTarget,
     GrinchPresentLategameSpawnTarget,
     GrinchPresentIslandSpawnTarget,
     GrinchCaptureRewardSpawnTarget,
     GrinchPresentCenterSpawnTarget,
     GrinchPresentOutskirtSpawnTarget,
     GrinchBigPresentSpawnTarget,
     GrinchBotSpawnTarget,
     GrinchNavmeshPositionTrackerComponent,
     GrinchNavmeshPositionHolderComponent,
     GrinchPresentInAbyss,
     GrinchSnowstormTriggerComponent,
     GrinchSnowstormTarget,
     GrinchSonarComponent,
     GrinchChainedActivationControllerComponent,
     GrinchChainedActivationComponent,
     GrinchSonarTriggerComponent]
    systems = []
