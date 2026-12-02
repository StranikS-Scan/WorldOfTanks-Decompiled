# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/AutoShootGunController.py
import functools
import logging
import typing
import weakref
import BigWorld
import CGF
import Math
from ReloadEffect import playByName
from auto_shoot_guns.auto_shoot_guns_common import AutoShootGunState
from constants import SERVER_TICK_LENGTH
from gui.battle_control.controllers.auto_shoot_guns.auto_shoot_wrappers import checkStateStatus
from gui.battle_control.controllers.sound_ctrls.common import getGunSoundObject
from helpers import dependency
from helpers.CallbackDelayer import CallbackDelayer
from PlayerEvents import g_playerEvents
from helpers.EffectsList import EffectsListPlayer
from helpers.events_handler import EventsHandler
from skeletons.gui.battle_session import IBattleSessionProvider
from vehicle_systems.model_assembler import loadAppearancePrefab
from vehicle_systems.tankStructure import TankNodeNames
if typing.TYPE_CHECKING:
    from cgf_components.auto_shoot_guns_component import AutoShootingGunBurstPixie
    from GenericComponents import ParticleComponent
    from Vehicular import GunRecoilAnimator
_logger = logging.getLogger(__name__)
_RTPC_SHELLS_REMAIN = 'RTPC_ext_autoguns_counter'
_RTPC_RATE = 'RTPC_ext_autoguns_medium_rate'

def getPlayerVehicleAutoShootGunController():
    vehicle = BigWorld.player().getVehicleAttached()
    return vehicle.dynamicComponents.get('autoShootGunController', None) if vehicle is not None and vehicle.isPlayerVehicle and vehicle.isAlive() else None


class AutoShootGunShootingAnimator(CallbackDelayer, EventsHandler):
    __sessionProvider = dependency.descriptor(IBattleSessionProvider)

    def __init__(self, vehicle, controller):
        super(AutoShootGunShootingAnimator, self).__init__()
        self.__vehicle = weakref.proxy(vehicle)
        self.__controller = weakref.proxy(controller)
        self.__activationSound = self.__deactivationSound = ''
        self.__burstParticles = dict()
        self.__recoilAnimators = set()
        self.__shotObjects = list()
        self.__loadedShells = dict()
        self._subscribe()

    def _getEvents(self):
        ammo = self.__sessionProvider.shared.ammo
        return ((ammo.onShellsUpdated, self.__onShellsUpdated), (ammo.onShellsAdded, self.__onShellsAdded)) if ammo is not None else super(AutoShootGunShootingAnimator, self)._getEvents()

    def initSoundParams(self, isPlayerVehicle, activationSounds, deactivationSounds, switchShellEjection):
        soundIndex = 0 if isPlayerVehicle else 1
        self.__activationSound = activationSounds.getEvents()[soundIndex]
        self.__deactivationSound = deactivationSounds.getEvents()[soundIndex]
        gunSoundObject = getGunSoundObject(self.__vehicle)
        gunSoundObject.setSwitch('SWITCH_ext_shell_ejection_autoshoot', switchShellEjection)

    def destroy(self):
        self.__vehicle = None
        self.__controller = None
        self.__shotObjects = []
        self.__burstParticles.clear()
        self.__recoilAnimators.clear()
        self.__activationSound = self.__deactivationSound = ''
        self.__loadedShells.clear()
        self._unsubscribe()
        super(AutoShootGunShootingAnimator, self).destroy()
        return

    def addBurstParticleComponent(self, particleConfig, particleComponent):
        self.__burstParticles[particleConfig] = particleComponent
        particleComponent.setEmissionRate(particleConfig.rateFactor * self.__controller.getShootRatePerSecond())

    def addRecoilAnimator(self, recoilAnimator):
        self.__recoilAnimators.add(recoilAnimator)
        burstRate = self.__controller.getShootRatePerSecond()
        if burstRate > 0.0:
            recoilAnimator.shotsPerSec = burstRate
            recoilAnimator.enableLoop(0)

    def addShotGameObject(self, shotGameObject):
        self.__shotObjects.append(shotGameObject)

    def removeBurstParticleComponent(self, particleConfig, particleComponent):
        self.__burstParticles.pop(particleConfig, particleComponent)

    def removeRecoilAnimator(self, recoilAnimator):
        self.__recoilAnimators.discard(recoilAnimator)

    def removeShotGameObject(self, shotGameObject):
        self.__shotObjects.remove(shotGameObject)

    def receiveShotsImpulse(self, dt):
        appearance = self.__vehicle.appearance
        if appearance is None or appearance.compoundModel is None:
            return
        else:
            shootRatePerSecond = self.__controller.getShootRatePerSecond()
            if shootRatePerSecond == 0.0:
                return
            gunNode = appearance.compoundModel.node(TankNodeNames.GUN_INCLINATION)
            if gunNode is not None:
                appearance.receiveShotImpulse(Math.Matrix(gunNode).applyVector(Math.Vector3(0, 0, -1)), appearance.typeDescriptor.gun.impulse * shootRatePerSecond * dt)
            return dt

    def updateAutoShootingStatus(self, stateStatus, gunIndex):
        burstInProgress = self.hasDelayedCallback(self.__updateBurst)
        if stateStatus is None or stateStatus.state != AutoShootGunState.SHOOT:
            self.stopCallback(self.__updateBurst)
            self.stopCallback(self.receiveShotsImpulse)
            BigWorld.callback(SERVER_TICK_LENGTH / 4, lambda *args: self.stopCallback(self.__showShooting))
            self.__deactivateBurst(burstInProgress)
            return
        elif not burstInProgress:
            self.delayCallback(SERVER_TICK_LENGTH, self.__updateBurst)
            self.delayCallback(SERVER_TICK_LENGTH / 2, self.receiveShotsImpulse, SERVER_TICK_LENGTH / 2)
            shotInterval = self.__vehicle.typeDescriptor.gun.autoShoot.shotInterval
            self.delayCallback(shotInterval, self.__showShooting, shotInterval)
            self.__activateBurst(gunIndex)
            return
        else:
            self.__updateBurst()
            return

    def __showShooting(self, interval):
        vehicle = self.__vehicle
        stages, effects, _ = vehicle.typeDescriptor.gun.effects
        if not stages:
            return
        data = {'entity': vehicle}
        effListPlayer = EffectsListPlayer(effects, stages, **data)
        data['effPlayer'] = effListPlayer
        effListPlayer.play(vehicle.appearance.compoundModel, callbackFunc=functools.partial(self.__stopSound, data))
        return interval

    def __stopSound(self, data):
        if data.get('effPlayer') is not None:
            data['effPlayer'].stop()
        return

    def __activateBurst(self, gunIndex):
        self.__showBurstStart(gunIndex)
        self.__updateBurst()
        gunSoundObject = getGunSoundObject(self.__vehicle)
        gunSoundObject.play(self.__activationSound)
        self.__showShooting(0)

    def __deactivateBurst(self, burstInProgress):
        getGunSoundObject(self.__vehicle).play(self.__deactivationSound if burstInProgress else '')
        self.__updateBurstParticles(0.0)
        for recoilAnimator in self.__recoilAnimators:
            recoilAnimator.disableLoop()

    def __showBurstStart(self, gunIndex):
        if len(self.__shotObjects) > gunIndex >= 0:
            shotGameObject = self.__shotObjects[gunIndex]
            shotGameObject.deactivate()
            shotGameObject.activate()
        for recoilAnimator in self.__recoilAnimators:
            recoilAnimator.enableLoop(gunIndex)

    def __updateBurst(self):
        rate = self.__controller.getShootRatePerSecond()
        self.__updateBurstRecoil(rate)
        self.__updateBurstParticles(rate)
        return SERVER_TICK_LENGTH

    def __updateBurstParticles(self, rate):
        for particleConfig, particleComponent in self.__burstParticles.iteritems():
            particleComponent.setEmissionRate(rate * particleConfig.rateFactor)

    def __updateBurstRecoil(self, rate):
        for recoilAnimator in self.__recoilAnimators:
            recoilAnimator.shotsPerSec = rate

    def __onShellsUpdated(self, intCD, quantity, quantityInClip, *args):
        vehicle = self.__vehicle
        if not vehicle.isPlayerVehicle:
            return
        if vehicle.typeDescriptor.isClipGun:
            shellsPercent = self.__sessionProvider.shared.ammo.getClipPercentLeft()
        else:
            shells = self.__loadedShells.get(intCD, 0)
            shellsPercent = float(quantity) / shells if shells else 0.0
        getGunSoundObject(vehicle).setRTPC(_RTPC_SHELLS_REMAIN, shellsPercent * 100)
        reloadEffect = vehicle.typeDescriptor.gun.reloadEffect
        if quantityInClip == 1 and hasattr(reloadEffect, 'lastShell'):
            playByName(vehicle.typeDescriptor.gun.reloadEffect.lastShell)

    def __onShellsAdded(self, intCD, _, quantity, *args):
        self.__loadedShells[intCD] = quantity


class AutoShootGunController(BigWorld.DynamicScriptComponent):
    __sessionProvider = dependency.descriptor(IBattleSessionProvider)

    def __init__(self):
        super(AutoShootGunController, self).__init__()
        self.__prefabRoot = None
        self.__appearanceInited = False
        self.__componentDestroyed = False
        self.__shootingPrefab = ''
        self.__shootingAnimator = AutoShootGunShootingAnimator(self.entity, self)
        self.__defaultShootRate = 0.0
        self.__gunIndex = 0
        self.__initAutoShootingAppearance()
        self.__initAutoShootingAvatar()
        return

    @property
    def shootingAnimator(self):
        return self.__shootingAnimator

    def isShooting(self):
        return self.stateStatus is not None and self.stateStatus.state == AutoShootGunState.SHOOT

    @checkStateStatus(states=(AutoShootGunState.SHOOT, AutoShootGunState.NOT_SHOOT), defReturn=0.0)
    def getShootDispersionFactor(self, stateStatus=None):
        serverTime = BigWorld.serverTime()
        if stateStatus.state == AutoShootGunState.NOT_SHOOT:
            if serverTime > self.__rebuildShotDispersionTime:
                return 0.0
            return stateStatus.dispersionFactor
        dt = max(serverTime - stateStatus.updateTime, 0.0)
        currDispersionFactor = stateStatus.dispersionFactor + dt * stateStatus.shotDispersionPerSec
        return min(currDispersionFactor, stateStatus.maxShotDispersion)

    @checkStateStatus(states=(AutoShootGunState.SHOOT,), defReturn=0.0)
    def getShootDuration(self, stateStatus):
        return max(BigWorld.serverTime() - stateStatus.stateActivationTime, 0.0)

    @checkStateStatus(states=(AutoShootGunState.SHOOT,), defReturn=0.0)
    def getShootRatePerSecond(self, _):
        return self.__defaultShootRate

    def set_stateStatus(self, _=None):
        if self.__isAvatarReady():
            self.__updateAutoShootingAvatar()
        if self.__appearanceInited and self.__isAppearanceReady():
            self.__updateAutoShootingAppearance()
        state = self.stateStatus.state if self.stateStatus is not None else AutoShootGunState.NONE
        self.entity.onAutoShootStateChange(state)
        return

    def onDestroy(self):
        self.entity.onAppearanceReady -= self.__onAppearanceReady
        g_playerEvents.onAvatarReady -= self.__onAvatarReady
        g_playerEvents.onShowShooterTracer -= self.__onShowShooterTracer
        self.__shootingAnimator.destroy()
        if self.__prefabRoot is not None:
            _logger.debug('QFG: removeGameObject (onDestroy) for %s', self.entity.id)
            CGF.removeGameObject(self.__prefabRoot)
            self.__prefabRoot = None
        self.__appearanceInited = False
        self.__componentDestroyed = True
        return

    def onLeaveWorld(self):
        self.onDestroy()

    def __isAvatarReady(self):
        player = BigWorld.player()
        return player is not None and player.userSeesWorld()

    def __isAppearanceReady(self):
        player = BigWorld.player()
        if player is None or player.isDisableRespawnMode:
            return False
        elif not self.entity.typeDescriptor.gun.autoShoot.shotInterval:
            return False
        else:
            appearance = self.entity.appearance
            return appearance is not None and appearance.isConstructed

    def __isPlayerVehicle(self, player=None):
        player = player or BigWorld.player()
        return player is not None and player.playerVehicleID == self.entity.id

    def __onAvatarReady(self):
        self.__updateAutoShootingAvatar()

    def __onAppearanceReady(self):
        if self.__appearanceInited:
            return
        else:
            params = self.entity.typeDescriptor.gun
            shotInterval = params.autoShoot.shotInterval
            self.__defaultShootRate = 1.0 / shotInterval
            _, effects, _ = params.effects
            autoShootEffect = effects.relatedEffects.get('autoShoot', None)
            if autoShootEffect is not None:
                autoShootEffectDescr = autoShootEffect.effectsList.descriptors()[0]
                self.__shootingPrefab = autoShootEffectDescr.effectsPrefab
                self.__shootingAnimator.initSoundParams(self.entity.isPlayerVehicle, autoShootEffectDescr.activationSound, autoShootEffectDescr.deactivationSound, autoShootEffectDescr.shellEjectionSwitch)
                appearance = self.entity.appearance
                loadAppearancePrefab(self.__shootingPrefab, appearance, self.__onShootingPrefabLoaded)
                _logger.debug('QFG: loadAppearancePrefab for %s', self.entity.id)
            self.__updateAutoShootingAppearance()
            self.__appearanceInited = True
            return

    def __onShootingPrefabLoaded(self, root):
        if not root.isValid:
            _logger.error('QFG: failed to load prefab: %s', self.__effectsPrefab)
            return
        if self.__componentDestroyed:
            _logger.debug('QFG: removeGameObject (onLoaded) for %s', self.entity.id)
            CGF.removeGameObject(root)
            return
        self.__prefabRoot = root

    def __onShowShooterTracer(self, shooter, gunIndex):
        if self.entity.id != shooter.id:
            return
        self.__gunIndex = gunIndex

    def __initAutoShootingAvatar(self):
        if self.__isAvatarReady():
            self.__onAvatarReady()
        else:
            g_playerEvents.onAvatarReady += self.__onAvatarReady
        g_playerEvents.onShowShooterTracer += self.__onShowShooterTracer

    def __initAutoShootingAppearance(self):
        forceReloading = self.entity.publicInfo.compDescr != self.entity.typeDescriptor.makeCompactDescr()
        if not forceReloading and self.__isAppearanceReady():
            self.__onAppearanceReady()
        self.entity.onAppearanceReady += self.__onAppearanceReady

    def __updateAutoShootingAvatar(self):
        player = BigWorld.player()
        delay = self.entity.typeDescriptor.gun.autoShoot.rebuildShotDispersionDelay
        if not self.__isPlayerVehicle(player):
            return
        else:
            if self.stateStatus is not None and self.stateStatus.state not in AutoShootGunState.SHOOTING_STATES:
                self.__rebuildShotDispersionTime = BigWorld.serverTime() + delay
            player.getOwnVehicleShotDispersionAngle(player.gunRotator.turretRotationSpeed)
            autoShootGunCtrl = self.__sessionProvider.shared.autoShootGunCtrl
            if autoShootGunCtrl is not None and self.stateStatus is not None:
                autoShootGunCtrl.burstPredictor.synchronizeShooting(self.stateStatus.state)
            return

    def __updateAutoShootingAppearance(self):
        self.__shootingAnimator.updateAutoShootingStatus(self.stateStatus, self.__gunIndex)
        if self.__defaultShootRate != 0:
            getGunSoundObject(self.entity).setRTPC(_RTPC_RATE, 1000.0 / self.__defaultShootRate)
