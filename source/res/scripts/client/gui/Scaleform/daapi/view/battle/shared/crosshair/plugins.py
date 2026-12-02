# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/battle/shared/crosshair/plugins.py
from __future__ import absolute_import, division
import logging
import math
from collections import defaultdict, namedtuple, deque
from itertools import takewhile
from future.utils import viewitems
from typing import Dict, Iterable, List, Optional, Type, TYPE_CHECKING
import BigWorld
from enum import IntEnum
import BattleReplay
import SoundGroups
from account_helpers.settings_core.settings_constants import GRAPHICS, AIM, GAME, SPGAim
from AvatarInputHandler import gun_marker_ctrl
from AvatarInputHandler.spg_marker_helpers.spg_marker_helpers import SPGShotResultEnum
from events_containers.common.containers import ContainersListener
from PlayerEvents import g_playerEvents
from ReplayEvents import g_replayEvents
from aih_constants import CTRL_MODE_NAME
from constants import IS_DEVELOPMENT, VEHICLE_SIEGE_STATE as _SIEGE_STATE, DUALGUN_CHARGER_STATUS, SERVER_TICK_LENGTH, STATIONARY_RELOAD_STATE, VEHICLE_MISC_STATUS, LowChargeShotReloadingState, AUTORELOADER_SURGE_STATE
from events_handler import eventHandler
from gui import makeHtmlString, GUI_SETTINGS
from gui.Scaleform.daapi.view.battle.shared.crosshair.settings import SHOT_RESULT_TO_ALT_COLOR
from gui.Scaleform.daapi.view.battle.shared.crosshair.settings import SHOT_RESULT_TO_DEFAULT_COLOR
from gui.Scaleform.daapi.view.battle.shared.formatters import getHealthPercent
from gui.Scaleform.daapi.view.battle.shared.timers_common import PythonTimer
from gui.Scaleform.daapi.view.battle.shared.legacy_mechanics.dualgun_sounds import DualGunSoundEvents
from gui.Scaleform.genConsts.AUTOLOADERBOOSTVIEWSTATES import AUTOLOADERBOOSTVIEWSTATES
from gui.Scaleform.genConsts.CROSSHAIR_CONSTANTS import CROSSHAIR_CONSTANTS
from gui.Scaleform.genConsts.DUAL_GUN_MARKER_STATE import DUAL_GUN_MARKER_STATE
from gui.Scaleform.genConsts.GUN_MARKER_VIEW_CONSTANTS import GUN_MARKER_VIEW_CONSTANTS as _VIEW_CONSTANTS
from gui.Scaleform.genConsts.CLIP_RELOADING_TYPES import CLIP_RELOADING_TYPES
from gui.Scaleform.locale.INGAME_GUI import INGAME_GUI
from gui.battle_control import avatar_getter
from gui.battle_control.battle_constants import FEEDBACK_EVENT_ID as _FET, CROSSHAIR_VIEW_ID, SHELL_QUANTITY_UNKNOWN, ENTITY_IN_FOCUS_TYPE
from gui.battle_control.battle_constants import SHELL_SET_RESULT, VEHICLE_VIEW_STATE, NET_TYPE_OVERRIDE
from gui.battle_control.controllers import crosshair_proxy
from gui.battle_control.controllers.consumables.ammo_ctrl import AutoReloadingBoostStates
from gui.impl import backport
from gui.impl.gen import R
from gui.shared import g_eventBus, EVENT_BUS_SCOPE
from gui.shared.events import GameEvent
from gui.shared.utils.TimeInterval import TimeInterval
from gui.shared.utils.plugins import IPlugin, PluginsCollection
from gui.veh_mechanics.battle.updaters.current_shell_damage_updater import CurrentShellDamageUpdater
from gui.veh_mechanics.battle.updaters.mechanics.dual_accuracy_updater import IDualAccuracyView, DualAccuracyUpdater
from gui.veh_mechanics.battle.updaters.mechanics.mechanic_passenger_updater import IMechanicPassengerView, VehicleMechanicPassengerUpdater
from gui.veh_mechanics.battle.updaters.mechanics.mechanic_states_updater import VehicleMechanicStatesUpdater
from gui.veh_mechanics.battle.updaters.mechanics.tracked_mechanics_updater import IVehicleTrackedMechanicsView, VehicleTrackedMechanicsUpdater
from gui.veh_mechanics.battle.updaters.mechanics.twin_gun_updater import ITwinGunView, TwinGunUpdater
from gui.veh_mechanics.battle.updaters.shooting_updaters import IShootingReactionsView, ShootingReactionsUpdater
from gui.veh_mechanics.battle.updaters.updaters_common import ViewUpdatersCollection
from helpers import dependency
from helpers.time_utils import MS_IN_SECOND
from helpers_common import computeDamageAtDist
from items.vehicle_mechanics_types import VehicleMechanicKey, VehicleMechanicKeys
from math_common import decimal_round, round_py2_style_int
from skeletons.account_helpers.settings_core import ISettingsCore
from skeletons.gui.battle_session import IBattleSessionProvider
from soft_exception import SoftException
from vehicles.mechanics.mechanic_helpers import hasVehicleDescrMechanic
from vehicles.mechanics.mechanic_states import IMechanicStatesListenerLogic
if TYPE_CHECKING:
    from AccuracyStacksController import AccuracyStacksState
    from BattleFuryController import BattleFuryState
    from ChargeShotComponent import ChargeShotState
    from ChargeableBurstComponent import ChargeableBurstModeState
    from gui.battle_control.controllers.consumables.ammo_ctrl import ReloadingTimeSnapshot
    from gui.veh_mechanics.battle.updaters.updaters_common import IViewUpdater
    from items.components.gun_installation_components import GunInstallationSlot
    from items.vehicles import VehicleDescr
    from PillboxSiegeComponent import PillboxSiegeModeState
    from StanceDanceController import StanceDanceState
    from StationaryReloadController import StationaryReloadModeState
    from vehicles.mechanics.gun_mechanics.low_charge_shot.private import LowChargeShotMechanicState
    from vehicles.mechanics.gun_mechanics.temperature.heating_zones_gun import IHeatingZonesGunMechanicState
    from AutoreloaderSurgeController import AutoreloaderSurgeState
    from vehicles.mechanics.gun_mechanics.propellant_gun import IPropellantGunMechanicState
    from vehicles.mechanics.gun_mechanics.auxiliary_rocket_launcher import AuxiliaryRocketLauncherState
    from ShellCalibrationController import ShellCalibrationModeState
_logger = logging.getLogger(__name__)
_SETTINGS_KEY_TO_VIEW_ID = {AIM.ARCADE: CROSSHAIR_VIEW_ID.ARCADE,
 AIM.SNIPER: CROSSHAIR_VIEW_ID.SNIPER}
_VIEW_ID_TO_SETTINGS_KEY = {v:k for k, v in _SETTINGS_KEY_TO_VIEW_ID.items()}
_SETTINGS_KEYS = set(_SETTINGS_KEY_TO_VIEW_ID.keys())
_SETTINGS_VIEWS = set(_SETTINGS_KEY_TO_VIEW_ID.values())
_DEVICE_ENGINE_NAME = 'engine'
_DEVICE_REPAIRED = 'repaired'
_LISTENING_SETTINGS = {SPGAim.SPG_SCALE_WIDGET, GRAPHICS.COLOR_BLIND}
_TARGET_UPDATE_INTERVAL = 0.2

def createPlugins():
    resultPlugins = {'core': CorePlugin,
     'settings': SettingsPlugin,
     'events': EventBusPlugin,
     'ammo': AmmoPlugin,
     'vehicleState': VehicleStatePlugin,
     'aimDistance': AimDistancePlugin,
     'gunMarkersInvalidate': GunMarkersInvalidatePlugin,
     'shotResultIndicator': DevShotResultIndicatorPlugin if IS_DEVELOPMENT else ShotResultIndicatorPlugin,
     'shotDone': ShotDonePlugin,
     'speedometerWheeledTech': SpeedometerWheeledTech,
     'siegePlugin': SiegeModePlugin,
     'dualgun': DualGunPlugin,
     'artyCamDist': ArtyCameraDistancePlugin,
     'spgShotResultIndicator': SPGShotResultIndicatorPlugin,
     'mutableDamage': MutableDamagePlugin,
     'aimDamage': AimDamagePlugin,
     'cameraTransition': CameraTransitionPlugin,
     'vehicleMechanics': VehicleMechanicsPlugin}
    return resultPlugins


def chooseSetting(viewID):
    return viewID if viewID in _SETTINGS_VIEWS else _SETTINGS_KEY_TO_VIEW_ID[AIM.ARCADE]


def _makeSettingsVO(settingGetter):
    data = {}
    for mode in _SETTINGS_KEYS:
        settings = settingGetter(mode)
        if settings is not None:
            data[_SETTINGS_KEY_TO_VIEW_ID[mode]] = {'centerAlphaValue': settings['centralTag'] / 100.0,
             'centerType': settings['centralTagType'],
             'netAlphaValue': settings['net'] / 100.0,
             'netType': settings['netType'],
             'reloaderAlphaValue': settings['reloader'] / 100.0,
             'conditionAlphaValue': settings['condition'] / 100.0,
             'cassetteAlphaValue': settings['cassette'] / 100.0,
             'reloaderTimerAlphaValue': settings['reloaderTimer'] / 100.0,
             'zoomIndicatorAlphaValue': settings['zoomIndicator'] / 100.0,
             'gunTagAlpha': settings['gunTag'] / 100.0,
             'gunTagType': settings['gunTagType'],
             'mixingAlpha': settings['mixing'] / 100.0,
             'mixingType': settings['mixingType']}

    for view in _SETTINGS_VIEWS:
        commonSettings = data.get(view)
        if commonSettings is None:
            commonSettings = {}
            data[view] = commonSettings
        commonSettings.update({'spgScaleWidgetEnabled': settingGetter(SPGAim.SPG_SCALE_WIDGET),
         'isColorBlind': settingGetter(GRAPHICS.COLOR_BLIND)})

    return data


def _createAmmoSettings(gunSettings):
    ammoSettingsCls = _CassetteSettings if gunSettings.isRegularClip else _AmmoSettings
    return ammoSettingsCls(gunSettings)


class _AmmoSettings(object):
    __sessionProvider = dependency.descriptor(IBattleSessionProvider)

    def __init__(self, gunSettings):
        super(_AmmoSettings, self).__init__()
        self.__gunSettings = gunSettings

    @property
    def isUnlimitedClip(self):
        return self.__gunSettings.isUnlimitedClip

    @property
    def hasAutoReload(self):
        return self.__gunSettings.hasAutoReload()

    @property
    def hasAutoShoot(self):
        return self.__gunSettings.hasAutoShoot()

    @property
    def hasExtraShot(self):
        return self.__gunSettings.hasExtraShot()

    @property
    def hasControllableReload(self):
        return self.__gunSettings.isControllableReload

    @property
    def hasShellCalibration(self):
        return self.__gunSettings.isShellCalibration

    @property
    def reloadingType(self):
        if self.hasAutoReload:
            return CLIP_RELOADING_TYPES.AUTO_LOADER_CLIP
        if self.hasExtraShot:
            return CLIP_RELOADING_TYPES.EXTRA_SHOT_CLIP
        if self.hasControllableReload:
            return CLIP_RELOADING_TYPES.CONTROLLABLE_RELOAD
        if self.isUnlimitedClip:
            return CLIP_RELOADING_TYPES.UNLIMITED_CLIP
        if self.hasShellCalibration:
            if self.__sessionProvider.arenaVisitor.extra.isGfHudMechanicEnabled(VehicleMechanicKeys.SHELL_CALIBRATION):
                return CLIP_RELOADING_TYPES.HIDDEN
            return CLIP_RELOADING_TYPES.SHELL_CALIBRATION_CLIP
        return CLIP_RELOADING_TYPES.CASSETTE_CLIP

    def getBurstSize(self):
        return self.__gunSettings.burst.size

    def getClipCapacity(self):
        return self.__gunSettings.clip.size

    def getClipInterval(self):
        return self.__gunSettings.getClipInterval()

    def getState(self, quantity, quantityInClip):
        pass


class _CassetteSettings(_AmmoSettings):

    def getState(self, quantity, quantityInClip):
        state = super(_CassetteSettings, self).getState(quantity, quantityInClip)
        burstSize = self.getBurstSize()
        if burstSize > 1:
            total = math.ceil(self.getClipCapacity() / float(burstSize))
            current = math.ceil(quantityInClip / float(burstSize))
        else:
            total = self.getClipCapacity()
            current = quantityInClip
        criticalCount = max(0.2 * total, 1) if self.hasAutoShoot else 1
        if current <= criticalCount and total > 2:
            state = 'critical'
        return state


class CrosshairPlugin(IPlugin):
    __slots__ = ('__weakref__',)
    sessionProvider = dependency.descriptor(IBattleSessionProvider)
    settingsCore = dependency.descriptor(ISettingsCore)

    def _isHideAmmo(self):
        return self.sessionProvider.arenaVisitor.gui.isMapsTraining()

    def _playSound2D(self, soundID):
        SoundGroups.g_instance.playSafeSound2D(soundID)


class CrosshairUpdatersPlugin(CrosshairPlugin):
    __slots__ = ('__updatersCollection',)

    def __init__(self, parentObj):
        super(CrosshairUpdatersPlugin, self).__init__(parentObj)
        self.__updatersCollection = ViewUpdatersCollection()

    def start(self):
        super(CrosshairUpdatersPlugin, self).start()
        self.__updatersCollection.initialize(self._getViewUpdaters())

    def stop(self):
        self.__updatersCollection.finalize()
        super(CrosshairUpdatersPlugin, self).stop()

    def fini(self):
        self.__updatersCollection.destroy()
        super(CrosshairUpdatersPlugin, self).fini()

    def _getViewUpdaters(self):
        return []


class CorePlugin(CrosshairPlugin):
    __slots__ = ()

    def start(self):
        ctrl = self.sessionProvider.shared.crosshair
        if ctrl is None:
            raise SoftException('Crosshair controller is not found')
        self.__setup(ctrl)
        ctrl.onCrosshairViewChanged += self.__onCrosshairViewChanged
        ctrl.onCrosshairScaleChanged += self.__onCrosshairScaleChanged
        ctrl.onCrosshairSizeChanged += self.__onCrosshairSizeChanged
        ctrl.onCrosshairPositionChanged += self.__onCrosshairPositionChanged
        ctrl.onCrosshairZoomFactorChanged += self.__onCrosshairZoomFactorChanged
        return

    def stop(self):
        ctrl = self.sessionProvider.shared.crosshair
        if ctrl is not None:
            ctrl.onCrosshairViewChanged -= self.__onCrosshairViewChanged
            ctrl.onCrosshairScaleChanged -= self.__onCrosshairScaleChanged
            ctrl.onCrosshairSizeChanged -= self.__onCrosshairSizeChanged
            ctrl.onCrosshairPositionChanged -= self.__onCrosshairPositionChanged
            ctrl.onCrosshairZoomFactorChanged -= self.__onCrosshairZoomFactorChanged
        return

    def __setup(self, ctrl):
        scale = ctrl.getScaleFactor()
        if scale > 1.0:
            self.__onCrosshairScaleChanged(scale)
        self.__onCrosshairViewChanged(ctrl.getViewID())
        self.__onCrosshairSizeChanged(*ctrl.getSize())
        self.__onCrosshairPositionChanged(*ctrl.getPosition())
        self.__onCrosshairZoomFactorChanged(ctrl.getZoomFactor())

    def __onCrosshairViewChanged(self, viewID):
        self._parentObj.setViewID(viewID)

    def __onCrosshairScaleChanged(self, scale):
        self._parentObj.setScale(scale)

    def __onCrosshairSizeChanged(self, width, height):
        self._parentObj.setSize(width, height)

    def __onCrosshairPositionChanged(self, x, y):
        self._parentObj.setPosition(x, y)

    def __onCrosshairZoomFactorChanged(self, zoomFactor):
        self._parentObj.setZoom(zoomFactor)


class SettingsPlugin(CrosshairPlugin):
    __slots__ = ()

    def start(self):
        self._parentObj.setSettings(_makeSettingsVO(self._getSettings))
        self.settingsCore.onSettingsChanged += self.__onSettingsChanged

    def stop(self):
        self.settingsCore.onSettingsChanged -= self.__onSettingsChanged

    def _getSettings(self, key):
        return self.settingsCore.getSetting(key)

    def __onSettingsChanged(self, diff):
        changed = set(diff.keys()) & _SETTINGS_KEYS.union(_LISTENING_SETTINGS)
        if changed:
            self._parentObj.setSettings(_makeSettingsVO(self._getSettings))


class EventBusPlugin(CrosshairPlugin):
    __slots__ = ('__state',)

    class InvisibleFlags(object):
        EMPTY = 0
        GUI_VISIBILITY = 1
        CROSSHAIR = 2

    def __init__(self, parentObj):
        super(EventBusPlugin, self).__init__(parentObj)
        self.__state = self.InvisibleFlags.EMPTY

    def start(self):
        add = g_eventBus.addListener
        add(GameEvent.GUI_VISIBILITY, self.__handleGUIVisibility, scope=EVENT_BUS_SCOPE.BATTLE)
        add(GameEvent.CROSSHAIR_VISIBILITY, self.__handleCrosshairVisibility, scope=EVENT_BUS_SCOPE.BATTLE)
        add(GameEvent.CROSSHAIR_VIEW, self.__handleCrosshairView, scope=EVENT_BUS_SCOPE.BATTLE)

    def stop(self):
        remove = g_eventBus.removeListener
        remove(GameEvent.GUI_VISIBILITY, self.__handleGUIVisibility, scope=EVENT_BUS_SCOPE.BATTLE)
        remove(GameEvent.CROSSHAIR_VISIBILITY, self.__handleCrosshairVisibility, scope=EVENT_BUS_SCOPE.BATTLE)
        remove(GameEvent.CROSSHAIR_VIEW, self.__handleCrosshairView, scope=EVENT_BUS_SCOPE.BATTLE)

    def __setInvisibleFlag(self, value, flag):
        if value:
            self.__state |= flag
        else:
            self.__state &= ~flag

    def __updateVisibility(self):
        self._parentObj.setVisible(self.__state == self.InvisibleFlags.EMPTY)

    def __handleGUIVisibility(self, event):
        self.__setInvisibleFlag(not event.ctx['visible'], self.InvisibleFlags.GUI_VISIBILITY)
        self.__updateVisibility()

    def __handleCrosshairVisibility(self, _):
        self.__setInvisibleFlag(not self.__state & self.InvisibleFlags.CROSSHAIR, self.InvisibleFlags.CROSSHAIR)
        self.__updateVisibility()

    def __handleCrosshairView(self, event):
        self._parentObj.setViewID(crosshair_proxy.getCrosshairViewIDByCtrlMode(event.ctx['ctrlMode']))


class _PythonTicker(PythonTimer):

    def __init__(self, viewObject):
        super(_PythonTicker, self).__init__(viewObject, 0, 0, 0, 0, interval=0.1)

    def _hideView(self):
        pass

    def _showView(self, isBubble):
        pass

    def startAnimation(self, actualTime, baseTime):
        self._totalTime = baseTime
        if actualTime > 0:
            self._finishTime = BigWorld.serverTime() + actualTime
            self.show()
        else:
            self._stopTick()

    def _setViewSnapshot(self, timeLeft):
        raise NotImplementedError


class _PythonShellInGunTicker(_PythonTicker):

    def _setViewSnapshot(self, timeLeft):
        if self._totalTime > 0:
            progress = self._totalTime - timeLeft
            percent = decimal_round(float(progress) / self._totalTime, 2)
            self._viewObject.as_setAutoloaderReloadasPercentS(percent)

    def _stopTick(self):
        super(_PythonShellInGunTicker, self)._stopTick()
        self._viewObject.as_setAutoloaderReloadasPercentS(1.0)


class _PythonClipLoadingTicker(_PythonTicker):

    def __init__(self, viewObject):
        super(_PythonClipLoadingTicker, self).__init__(viewObject)
        self.__isCritical = False
        self.__showTimer = True
        self.__isTimerRed = False

    def setShowTimer(self, showTimer):
        self.__showTimer = showTimer

    def setCritical(self, isCritical):
        self.__isCritical = isCritical

    def setTimerRed(self, isTimerRed):
        self.__isTimerRed = isTimerRed

    def _setViewSnapshot(self, timeLeft):
        if self._totalTime > 0:
            percent = decimal_round(float(timeLeft) / self._totalTime, 2)
            self._viewObject.as_setAutoloaderPercentS(percent, timeLeft, self.__isCritical, self.__showTimer, self.__isTimerRed)

    def _stopTick(self):
        super(_PythonClipLoadingTicker, self)._stopTick()
        self._viewObject.as_setAutoloaderPercentS(1.0, self._totalTime, self.__isCritical, self.__showTimer, self.__isTimerRed)


class _PythonReloadTicker(_PythonTicker):

    def __init__(self, viewObject):
        super(_PythonReloadTicker, self).__init__(viewObject)
        self.__isShotAvailable = False

    def setShotAvailable(self, isShotAvailable):
        self.__isShotAvailable = isShotAvailable

    def setReloadingBlocked(self, actualTime, baseTime):
        super(_PythonReloadTicker, self)._stopTick()
        if actualTime == -1:
            actualTime = baseTime
        elif actualTime == -2:
            actualTime, baseTime = (0.0, 0.0)
        progressInPercents = self.__getProgressInPercents(actualTime, baseTime)
        self._viewObject.as_setReloadingAsPercentS(actualTime if actualTime > 0 else baseTime, progressInPercents, False, self.__isShotAvailable)

    def _setViewSnapshot(self, timeLeft):
        if self._totalTime > 0:
            progressInPercents = self.__getProgressInPercents(timeLeft, self._totalTime)
            self._viewObject.as_setReloadingAsPercentS(timeLeft, progressInPercents, True, self.__isShotAvailable)

    def _stopTick(self):
        super(_PythonReloadTicker, self)._stopTick()
        self._viewObject.as_setReloadingAsPercentS(self._totalTime, 100.0, False, self.__isShotAvailable)

    @staticmethod
    def __getProgressInPercents(timeLeft, totalTime):
        timeGone = totalTime - timeLeft
        return decimal_round(float(timeGone) / totalTime * 100, 2) if totalTime > 0 else 0.0


class _PythonAutoloaderBoostTicker(_PythonTicker):

    def hideAnimation(self, withAnimation):
        self._viewObject.as_hideBoostS(withAnimation)
        self._timeInterval.stop()

    def _setViewSnapshot(self, timeLeft):
        if self._totalTime > 0:
            timeGone = self._totalTime - timeLeft
            progressInPercents = decimal_round(float(timeGone) / self._totalTime * 100, 2)
            _logger.debug('_PythonAutoloaderBoostTicker::_setViewSnapshot progressInPercents=%s, self._totalTime=%s', progressInPercents, self._totalTime)
            self._viewObject.as_setBoostAsPercentS(progressInPercents, self._totalTime)

    def _stopTick(self):
        super(_PythonAutoloaderBoostTicker, self)._stopTick()
        _logger.debug('_PythonAutoloaderBoostTicker::_stopTick progressInPercents=%s, self._totalTime=%s', 100.0, self._totalTime)
        self._viewObject.as_setBoostAsPercentS(100.0, self._totalTime)


class _ReloadingAnimationsProxy(object):

    def __init__(self, panel):
        super(_ReloadingAnimationsProxy, self).__init__()
        self._panel = panel

    def setShellLoading(self, actualTime, baseTime):
        raise NotImplementedError

    def setClipAutoLoading(self, timeLeft, baseTime, isCritical=False, isTimerOn=False, isRedText=False):
        raise NotImplementedError

    def setReloading(self, state, isShotAvailable):
        raise NotImplementedError

    def showAutoLoadingBoost(self, timeLeft, stateTotalTime):
        raise NotImplementedError

    def hideAutoLoadingBoost(self, showAnimation):
        raise NotImplementedError


class _ASAutoReloadProxy(_ReloadingAnimationsProxy):

    def setShellLoading(self, actualTime, baseTime):
        self._panel.as_setAutoloaderReloadingS(actualTime, baseTime)

    def setClipAutoLoading(self, timeLeft, baseTime, isCritical=False, isTimerOn=False, isRedText=False):
        self._panel.as_autoloaderUpdateS(timeLeft, baseTime, isCritical=isCritical, isTimerOn=isTimerOn, isRedText=isRedText)

    def setReloading(self, state, isShotAvailable):
        self._panel.as_setReloadingS(state.getActualValue(), decimal_round(state.getBaseValue(), 2), state.getTimePassed(), state.isReloading(), isShotAvailable)

    def showAutoLoadingBoost(self, timeLeft, stateTotalTime):
        self._panel.as_showBoostS(timeLeft, stateTotalTime)

    def hideAutoLoadingBoost(self, showAnimation):
        self._panel.as_hideBoostS(showAnimation)


class _PythonAutoReloadProxy(_ReloadingAnimationsProxy):

    def __init__(self, panel):
        super(_PythonAutoReloadProxy, self).__init__(panel)
        self.__shellTicker = _PythonShellInGunTicker(panel)
        self.__clipTicker = _PythonClipLoadingTicker(panel)
        self.__reloadTicker = _PythonReloadTicker(panel)
        self.__boostTicker = _PythonAutoloaderBoostTicker(panel)

    def setShellLoading(self, actualTime, baseTime):
        self.__shellTicker.startAnimation(actualTime, baseTime)

    def setClipAutoLoading(self, timeLeft, baseTime, isCritical=False, isTimerOn=False, isRedText=False):
        self.__clipTicker.setCritical(isCritical)
        self.__clipTicker.setShowTimer(isTimerOn)
        self.__clipTicker.setTimerRed(isRedText)
        self.__clipTicker.startAnimation(timeLeft, baseTime)

    def setReloading(self, state, isShotAvailable):
        self.__reloadTicker.setShotAvailable(isShotAvailable)
        actualTime = state.getActualValue()
        if state.isReloadingBlocked() or actualTime <= 0:
            self.__reloadTicker.setReloadingBlocked(actualTime, state.getBaseValue())
        else:
            self.__reloadTicker.startAnimation(actualTime, state.getBaseValue())

    def showAutoLoadingBoost(self, timeLeft, stateTotalTime):
        self.__boostTicker.startAnimation(timeLeft, stateTotalTime)

    def hideAutoLoadingBoost(self, showAnimation):
        self.__boostTicker.hideAnimation(showAnimation)


class AmmoPlugin(CrosshairPlugin):
    __slots__ = ('__guiSettings', '__burstSize', '__shellsInClip', '__autoReloadCallbackID', '__autoReloadSnapshot', '__scaledInterval', '__reloadAnimator', '__isShowingAutoloadingBoost')

    def __init__(self, parentObj):
        super(AmmoPlugin, self).__init__(parentObj)
        self.__guiSettings = None
        self.__shellsInClip = 0
        self.__autoReloadCallbackID = None
        self.__autoReloadSnapshot = None
        self.__reloadAnimator = None
        self.__isShowingAutoloadingBoost = True
        self.__scaledInterval = None
        return

    def start(self):
        ctrl = self.sessionProvider.shared.ammo
        vehStateCtrl = self.sessionProvider.shared.vehicleState
        if vehStateCtrl is None or ctrl is None:
            raise SoftException('Vehicle state controller or ammo controller is None')
        self.__setup(ctrl, self.sessionProvider.isReplayPlaying)
        ctrl.onGunSettingsSet += self.__onGunSettingsSet
        ctrl.onGunReloadTimeSet += self.__onGunReloadTimeSet
        ctrl.onPredictedGunReloadTimeSet += self.__onPredictedGunReloadTimeSet
        ctrl.onShellsCleared += self.__onGunReloadCleared
        ctrl.onGunAutoReloadTimeSet += self.__onGunAutoReloadTimeSet
        ctrl.onGunAutoReloadBoostUpdated += self.__onGunAutoReloadBoostUpd
        ctrl.onShellsUpdated += self.__onShellsUpdated
        ctrl.onCurrentShellChanged += self.__onCurrentShellChanged
        ctrl.onCurrentShellReset += self.__onCurrentShellReset
        ctrl.onShellChangeTimeUpdated += self.__onShellChangeTimeUpdated
        vehStateCtrl.onVehicleControlling += self.__onVehicleControlling
        g_replayEvents.onPause += self.__onReplayPaused
        return

    def __onVehicleControlling(self, _):
        self.__scaledInterval = None
        return

    def stop(self):
        ctrl = self.sessionProvider.shared.ammo
        vehStateCtrl = self.sessionProvider.shared.vehicleState
        if ctrl is not None:
            ctrl.onShellChangeTimeUpdated -= self.__onShellChangeTimeUpdated
            ctrl.onGunSettingsSet -= self.__onGunSettingsSet
            ctrl.onGunAutoReloadTimeSet -= self.__onGunAutoReloadTimeSet
            ctrl.onGunAutoReloadBoostUpdated -= self.__onGunAutoReloadBoostUpd
            ctrl.onPredictedGunReloadTimeSet -= self.__onPredictedGunReloadTimeSet
            ctrl.onGunReloadTimeSet -= self.__onGunReloadTimeSet
            ctrl.onShellsCleared -= self.__onGunReloadCleared
            ctrl.onShellsUpdated -= self.__onShellsUpdated
            ctrl.onCurrentShellChanged -= self.__onCurrentShellChanged
            ctrl.onCurrentShellReset -= self.__onCurrentShellReset
        g_replayEvents.onPause -= self.__onReplayPaused
        if vehStateCtrl is not None:
            vehStateCtrl.onVehicleControlling -= self.__onVehicleControlling
        return

    def fini(self):
        if self.__autoReloadCallbackID:
            BigWorld.cancelCallback(self.__autoReloadCallbackID)
        super(AmmoPlugin, self).fini()

    def __setup(self, ctrl, isReplayPlaying=False):
        self.__shellsInClip = ctrl.getCurrentShells()[1]
        if isReplayPlaying:
            self.__reloadAnimator = _PythonAutoReloadProxy(self._parentObj)
        else:
            self.__reloadAnimator = _ASAutoReloadProxy(self._parentObj)
        self.__setupGuiSettings(ctrl.getGunSettings())
        quantity, quantityInClip = ctrl.getCurrentShells()
        if (quantity, quantityInClip) != (SHELL_QUANTITY_UNKNOWN,) * 2:
            state = self.__guiSettings.getState(quantity, quantityInClip)
            self._parentObj.as_setAmmoStockS(quantity, quantityInClip, state, False)
        reloadingState = ctrl.getGunReloadingState()
        self.__setReloadingState(reloadingState)
        if self.__guiSettings.hasAutoReload or self.__guiSettings.hasControllableReload:
            autoReloadingState = ctrl.getPartiallyReloadingClipState()
            stationaryState = ctrl.getStationaryReloadState()
            baseValue = autoReloadingState.getBaseValue()
            if quantityInClip == SHELL_QUANTITY_UNKNOWN:
                baseValue = ctrl.getShellChangeTime()
            self.__reloadAnimator.setClipAutoLoading(autoReloadingState.getActualValue(), decimal_round(baseValue, 1), isCritical=self.__isGunAutoReloadTimerCritical(), isTimerOn=self.__isGunAutoReloadTimerOn(stationaryState, autoReloadingState))
            if stationaryState is not None:
                self.parentObj.as_setIsInControllableReloadS(stationaryState != STATIONARY_RELOAD_STATE.IDLE)
                if stationaryState == STATIONARY_RELOAD_STATE.IDLE and ctrl.hasPreselectedShell():
                    predictedState = ctrl.getPredictedState()
                    if predictedState is not None:
                        self.__setReloadingState(predictedState)
        if self._isHideAmmo():
            self._parentObj.as_setNetVisibleS(CROSSHAIR_CONSTANTS.VISIBLE_NET)
        self.__onShellChangeTimeUpdated(*ctrl.updateShellChangeTime())
        return

    def __setReloadingState(self, state):
        self.__reloadAnimator.setReloading(state, isShotAvailable=self.sessionProvider.shared.ammo.isShootPossible())

    def __onGunSettingsSet(self, gunSettings):
        self.__setupGuiSettings(gunSettings)

    def __setupGuiSettings(self, gunSettings):
        guiSettings = _createAmmoSettings(gunSettings)
        self.__guiSettings = guiSettings
        self._parentObj.as_setClipParamsS(guiSettings.getClipCapacity(), guiSettings.getBurstSize(), guiSettings.reloadingType)

    def __onGunReloadCleared(self, state):
        self.__setReloadingState(state)

    def __onGunReloadTimeSet(self, _, state, skipAutoLoader):
        self.__setReloadingState(state)
        if self.__guiSettings.hasAutoReload and not skipAutoLoader:
            self.__notifyAutoLoader(state)

    def __onPredictedGunReloadTimeSet(self, state):
        self.__setReloadingState(state)

    def __notifyAutoLoader(self, state):
        if not state.isReloading() and self.__autoReloadCallbackID is not None:
            BigWorld.cancelCallback(self.__autoReloadCallbackID)
            self.__autoReloadCallbackID = None
        actualTime = state.getActualValue()
        baseTime = state.getBaseValue()
        if self.__shellsInClip <= 0 and state.isReloading():
            timeGone = baseTime - actualTime
            clipInterval = self.__guiSettings.getClipInterval()
            if clipInterval > timeGone:
                actualTime = clipInterval - timeGone
                baseTime = clipInterval
                if self.__autoReloadCallbackID is not None:
                    BigWorld.cancelCallback(self.__autoReloadCallbackID)
                self.__autoReloadCallbackID = BigWorld.callback(actualTime, self.__autoReloadFirstShellCallback)
                self.__scaledInterval = clipInterval
            else:
                self.__reloadAnimator.setClipAutoLoading(actualTime, self.__reCalcFirstShellAutoReload(baseTime), isTimerOn=True, isRedText=True)
                actualTime = baseTime = 0
            self.__autoReloadSnapshot = state
        self.__reloadAnimator.setShellLoading(actualTime, baseTime)
        return

    def __autoReloadFirstShellCallback(self):
        timeLeft = min(self.__autoReloadSnapshot.getTimeLeft(), self.__autoReloadSnapshot.getActualValue())
        self.__reloadAnimator.setClipAutoLoading(timeLeft, self.__autoReloadSnapshot.getActualValue(), isTimerOn=True, isRedText=self.__shellsInClip <= 0)
        self.__autoReloadCallbackID = None
        return

    def __onGunAutoReloadTimeSet(self, timeState, stationaryState, stunned):
        timeLeft = decimal_round(min(timeState.getTimeLeft(), timeState.getActualValue()), 1)
        baseValue = decimal_round(timeState.getBaseValue(), 1)
        if self.__shellsInClip == 0:
            baseValue = self.__reCalcFirstShellAutoReload(baseValue)
        isCritical = stunned or self.__isGunAutoReloadTimerCritical()
        self.__reloadAnimator.setClipAutoLoading(timeLeft, baseValue, isCritical=isCritical, isTimerOn=self.__isGunAutoReloadTimerOn(stationaryState, timeState), isRedText=self.__shellsInClip == 0)
        self.__autoReloadSnapshot = timeState

    def __onGunAutoReloadBoostUpd(self, state, stateDuration, stateTotalTime, extraData):
        _logger.debug('Auto loader boost incoming state=%s, stateDuration=%s, stateTotalTime=%s, extraData=%s', state, stateDuration, stateTotalTime, extraData)
        if state in AutoReloadingBoostStates.NOT_ACTIVE:
            self.__reloadAnimator.hideAutoLoadingBoost(showAnimation=extraData.get('shootHasBeenMade', False))
        else:
            if state == AutoReloadingBoostStates.CHARGED:
                timeLeft = AUTOLOADERBOOSTVIEWSTATES.CHARGED
            elif state == AutoReloadingBoostStates.WAITING_FOR_START:
                timeLeft = AUTOLOADERBOOSTVIEWSTATES.WAITING_TO_START
            else:
                timeLeft = stateDuration
            if self.__isShowingAutoloadingBoost:
                self.__reloadAnimator.showAutoLoadingBoost(timeLeft, stateTotalTime)

    def __onReplayPaused(self, isPaused):
        if isPaused:
            return
        if not BattleReplay.g_replayCtrl.isNormalSpeed and self.__isShowingAutoloadingBoost:
            self.__isShowingAutoloadingBoost = False
            self.__reloadAnimator.showAutoLoadingBoost(AUTOLOADERBOOSTVIEWSTATES.WAITING_TO_START, 0.0)
            self.__reloadAnimator.hideAutoLoadingBoost(showAnimation=False)
        if BattleReplay.g_replayCtrl.isNormalSpeed and not self.__isShowingAutoloadingBoost:
            self.__isShowingAutoloadingBoost = True
            self.__reloadAnimator.hideAutoLoadingBoost(showAnimation=True)
            self.__reloadAnimator.showAutoLoadingBoost(AUTOLOADERBOOSTVIEWSTATES.WAITING_TO_START, 0.0)

    def __isGunAutoReloadTimerOn(self, stationaryState, timeState):
        return self.__guiSettings.hasAutoReload or stationaryState == STATIONARY_RELOAD_STATE.RELOADING and timeState.getActualValue() > 0.0

    def __isGunAutoReloadTimerCritical(self):
        vStateCtrl = self.sessionProvider.shared.vehicleState
        if not vStateCtrl or not self.__guiSettings.hasControllableReload:
            return False
        getStateValue = vStateCtrl.getStateValue
        stun = getStateValue(VEHICLE_VIEW_STATE.STUN)
        if stun and stun.totalTime > 0.0:
            return True
        destroyTimer = getStateValue(VEHICLE_VIEW_STATE.DESTROY_TIMER)
        if destroyTimer and destroyTimer.code == VEHICLE_MISC_STATUS.VEHICLE_IS_OVERTURNED and destroyTimer.totalTime > 0.0:
            return True
        for device, status, _ in getStateValue(VEHICLE_VIEW_STATE.DEVICES) or []:
            if device in {'ammoBay', 'gunner1', 'gunner2'} and status in {'destroyed', 'critical'}:
                return True

        return False

    def __reCalcFirstShellAutoReload(self, baseTime):
        if not self.__scaledInterval:
            return baseTime
        newScaledInterval = self.__scaledInterval * baseTime / self.__autoReloadSnapshot.getBaseValue()
        result = baseTime - newScaledInterval
        self.__scaledInterval = newScaledInterval
        return result

    def __onShellsUpdated(self, _, quantity, quantityInClip, result):
        if not result & SHELL_SET_RESULT.CURRENT:
            return
        self.__shellsInClip = quantityInClip
        state = self.__guiSettings.getState(quantity, quantityInClip)
        self._parentObj.as_setAmmoStockS(quantity, quantityInClip, state, result & SHELL_SET_RESULT.CASSETTE_RELOAD > 0)
        if quantity + quantityInClip == 0:
            self.__reloadAnimator.setClipAutoLoading(0, 0, isRedText=True)

    def __onCurrentShellChanged(self, _):
        ctrl = self.sessionProvider.shared.ammo
        if ctrl is not None:
            quantity, quantityInClip = ctrl.getCurrentShells()
            self.__shellsInClip = quantityInClip
            state = self.__guiSettings.getState(quantity, quantityInClip)
            self._parentObj.as_setAmmoStockS(quantity, quantityInClip, state, False)
            shellChangeTime = ctrl.getShellChangeTime()
            if self.__guiSettings.hasAutoReload and quantityInClip == 0 and shellChangeTime > 0:
                self.__reloadAnimator.setClipAutoLoading(shellChangeTime, shellChangeTime, isCritical=self.__isGunAutoReloadTimerCritical(), isTimerOn=True, isRedText=True)
        return

    def __onCurrentShellReset(self):
        self._parentObj.as_setAmmoStockS(0, 0, 'normal', False)

    def __onShellChangeTimeUpdated(self, isActive, times):
        times = sorted(times)
        left, right = times[0], times[-1]
        intuitionCooldown = ''
        if left > 0.0:
            if left != right and right > 0.0:
                intuitionCooldown = backport.text(R.strings.ingame_gui.intuition.timeRange(), left=backport.getFractionalFormat(left), right=backport.getFractionalFormat(right))
            else:
                intuitionCooldown = backport.getFractionalFormat(left)
        self._parentObj.as_setShellChangeTimeS(isActive, intuitionCooldown)


class VehicleStatePlugin(CrosshairPlugin):
    __slots__ = ('__playerInfo', '__isPlayerVehicle', '__maxHealth', '__healthPercent')

    def __init__(self, parentObj):
        super(VehicleStatePlugin, self).__init__(parentObj)
        self.__playerInfo = None
        self.__isPlayerVehicle = False
        self.__maxHealth = 0
        self.__healthPercent = 0
        return

    def start(self):
        ctrl = self.sessionProvider.shared.vehicleState
        if ctrl is None:
            raise SoftException('Vehicles state controller is not found')
        vehicle = ctrl.getControllingVehicle()
        if vehicle is not None:
            self.__setPlayerInfo(vehicle.id)
            self.__onVehicleControlling(vehicle)
        ctrl.onVehicleStateUpdated += self._onVehicleStateUpdated
        ctrl.onVehicleControlling += self.__onVehicleControlling
        ctrl.onPostMortemSwitched += self.__onPostMortemSwitched
        ctrl = self.sessionProvider.shared.feedback
        if ctrl is None:
            raise SoftException('Feedback adaptor is not found')
        ctrl.onVehicleFeedbackReceived += self.__onVehicleFeedbackReceived
        return

    def stop(self):
        ctrl = self.sessionProvider.shared.vehicleState
        if ctrl is not None:
            ctrl.onVehicleStateUpdated -= self._onVehicleStateUpdated
            ctrl.onVehicleControlling -= self.__onVehicleControlling
            ctrl.onPostMortemSwitched -= self.__onPostMortemSwitched
        ctrl = self.sessionProvider.shared.feedback
        if ctrl is not None:
            ctrl.onVehicleFeedbackReceived -= self.__onVehicleFeedbackReceived
        return

    def _setMaxHealth(self, value):
        self.__maxHealth = value

    def __setHealth(self, health):
        if self.__maxHealth != 0 and self.__maxHealth >= health:
            self.__healthPercent = getHealthPercent(health, self.__maxHealth)

    def __setPlayerInfo(self, vehicleID):
        self.__playerInfo = self.sessionProvider.getCtx().getPlayerFullNameParts(vID=vehicleID, showVehShortName=True)

    def __updateVehicleInfo(self):
        if self._parentObj.getViewID() == CROSSHAIR_VIEW_ID.POSTMORTEM:
            if self.__playerInfo is None:
                raise SoftException('Player info must be defined at first, see vehicle_state_ctrl')
            if self.__isPlayerVehicle:
                self._parentObj.setHasAmmo(hasAmmo=True)
                ctx = {'type': self.__playerInfo.vehicleName}
                template = 'personal'
            else:
                ctx = {'name': self.__playerInfo.playerFullName,
                 'health': self.__healthPercent * 100}
                template = 'other'
            self._parentObj.as_updatePlayerInfoS(makeHtmlString('html_templates:battle/postmortemMessages', template, ctx=ctx))
        else:
            self._parentObj.as_setHealthS(self.__healthPercent)
        return

    def __onVehicleControlling(self, vehicle):
        self.__maxHealth = vehicle.maxHealth
        self.__isPlayerVehicle = vehicle.isPlayerVehicle
        self.__setHealth(vehicle.health)
        self.__updateVehicleInfo()

    def _onVehicleStateUpdated(self, state, value):
        if state == VEHICLE_VIEW_STATE.HEALTH:
            self.__setHealth(value)
            self.__updateVehicleInfo()
        elif state == VEHICLE_VIEW_STATE.PLAYER_INFO:
            self.__setPlayerInfo(value)
        elif state == VEHICLE_VIEW_STATE.SWITCHING:
            self.__maxHealth = 0
            self.__healthPercent = 0
            if value == 0:
                self._parentObj.setHasAmmo(hasAmmo=True)
        elif state == VEHICLE_VIEW_STATE.GUN_RELOAD_BOOST:
            self.__onGunReloadBoost()

    def __onPostMortemSwitched(self, noRespawnPossible, respawnAvailable):
        self.__updateVehicleInfo()

    def __onVehicleFeedbackReceived(self, eventID, _, value):
        if eventID == _FET.VEHICLE_HAS_AMMO and self._parentObj.getViewID() == CROSSHAIR_VIEW_ID.POSTMORTEM:
            self._parentObj.setHasAmmo(value)

    def __onGunReloadBoost(self):
        self._parentObj.as_blinkReloadTimeS(CROSSHAIR_CONSTANTS.CROSSHAIR_BLINK_GREEN_HORIZONTAL)


class _DistancePlugin(CrosshairPlugin):
    __slots__ = ('_interval', '_distance')

    def __init__(self, parentObj):
        super(_DistancePlugin, self).__init__(parentObj)
        self._interval = None
        self._distance = 0
        return

    def start(self):
        self._interval = TimeInterval(_TARGET_UPDATE_INTERVAL, self, '_update')
        ctrl = self.sessionProvider.shared.crosshair
        if ctrl is None:
            raise SoftException('Crosshair controller is not found')
        ctrl.onCrosshairViewChanged += self._onCrosshairViewChanged
        return

    def stop(self):
        if self._interval is not None:
            self._interval.stop()
            self._interval = None
        ctrl = self.sessionProvider.shared.crosshair
        if ctrl is not None:
            ctrl.onCrosshairViewChanged -= self._onCrosshairViewChanged
        return

    def _update(self):
        raise NotImplementedError

    def _onCrosshairViewChanged(self, viewID):
        raise NotImplementedError


class AimDistancePlugin(_DistancePlugin):
    __slots__ = ('__trackID',)

    def __init__(self, parentObj):
        super(AimDistancePlugin, self).__init__(parentObj)
        self.__trackID = 0

    def start(self):
        super(AimDistancePlugin, self).start()
        ctrl = self.sessionProvider.shared.feedback
        if ctrl is None:
            raise SoftException('Feedback adaptor is not found')
        ctrl.onVehicleFeedbackReceived += self.__onVehicleFeedbackReceived
        return

    def stop(self):
        super(AimDistancePlugin, self).stop()
        ctrl = self.sessionProvider.shared.feedback
        if ctrl is not None:
            ctrl.onVehicleFeedbackReceived -= self.__onVehicleFeedbackReceived
        return

    def _update(self):
        viewID = self._parentObj.getViewID()
        if viewID == CROSSHAIR_VIEW_ID.STRATEGIC:
            self._updateGunMarkerDistance()
        elif viewID in (CROSSHAIR_VIEW_ID.ARCADE, CROSSHAIR_VIEW_ID.SNIPER):
            target = BigWorld.entity(self.__trackID)
            if target is not None:
                self._updateTargetDistance(target)
            else:
                self.__stopTrack()
        return

    def _updateGunMarkerDistance(self):
        self._parentObj.setDistance(int(avatar_getter.getDistanceToGunMarker()))

    def __startTrack(self, vehicleID):
        self._interval.stop()
        target = BigWorld.entity(vehicleID)
        if target is None:
            return
        else:
            self.__trackID = vehicleID
            self._updateTargetDistance(target)
            self._interval.start()
            return

    def _updateTargetDistance(self, target):
        self._parentObj.setDistance(int(avatar_getter.getDistanceToTarget(target)))

    def __stopTrack(self, immediate=False):
        self._interval.stop()
        self._parentObj.clearDistance(immediate=immediate)
        self.__trackID = 0

    def _onCrosshairViewChanged(self, viewID):
        if viewID == CROSSHAIR_VIEW_ID.STRATEGIC:
            self._updateGunMarkerDistance()
            if not self._interval.isStarted():
                self._interval.start()
        elif viewID in (CROSSHAIR_VIEW_ID.ARCADE, CROSSHAIR_VIEW_ID.SNIPER) and self.__trackID != 0:
            pass
        else:
            self.__stopTrack(immediate=True)

    def __onVehicleFeedbackReceived(self, eventID, vehicleID, value):
        if eventID != _FET.ENTITY_IN_FOCUS:
            return
        if self._parentObj.getViewID() not in (CROSSHAIR_VIEW_ID.ARCADE, CROSSHAIR_VIEW_ID.SNIPER):
            return
        isInFocus, entityType = value
        if entityType != ENTITY_IN_FOCUS_TYPE.VEHICLE:
            return
        if isInFocus:
            self.__startTrack(vehicleID)
        else:
            self.__stopTrack(immediate=False)


class GunMarkersInvalidatePlugin(CrosshairPlugin):
    __slots__ = ()

    def start(self):
        ctrl = self.sessionProvider.shared.crosshair
        if ctrl is None:
            raise SoftException('Crosshair controller is not found')
        self.__setup(ctrl)
        ctrl.onGunMarkersSetChanged += self.__onGunMarkersSetChanged
        ctrl = self.sessionProvider.shared.vehicleState
        if ctrl is None:
            raise SoftException('Vehicle state controller is not found')
        ctrl.onVehicleControlling += self.__onVehicleControlling
        ctrl = self.sessionProvider.shared.ammo
        if ctrl is not None:
            ctrl.onGunSettingsSet += self.__onGunSettingsSet
        return

    def stop(self):
        ctrl = self.sessionProvider.shared.crosshair
        if ctrl is not None:
            ctrl.onGunMarkersSetChanged -= self.__onGunMarkersSetChanged
        ctrl = self.sessionProvider.shared.vehicleState
        if ctrl is not None:
            ctrl.onVehicleControlling -= self.__onVehicleControlling
        ctrl = self.sessionProvider.shared.ammo
        if ctrl is not None:
            ctrl.onGunSettingsSet -= self.__onGunSettingsSet
        return

    def __getVehicleInfo(self):
        vehicle = BigWorld.player().getVehicleAttached()
        return self.sessionProvider.getArenaDP().getVehicleInfo(vehicle.id if vehicle is not None else None)

    def __setup(self, ctrl):
        markersInfo = ctrl.getGunMarkersSetInfo()
        vehicleInfo = self.__getVehicleInfo()
        self._parentObj.createGunMarkers(markersInfo, vehicleInfo)

    def __onGunMarkersSetChanged(self, markersInfo):
        self._parentObj.invalidateGunMarkers(markersInfo, self.__getVehicleInfo())

    def __onVehicleControlling(self, vehicle):
        repository = self.sessionProvider.shared
        if not repository.vehicleState.isInPostmortem and vehicle.isPlayerVehicle:
            self._parentObj.invalidateGunMarkers(repository.crosshair.getGunMarkersSetInfo(), self.__getVehicleInfo())

    def __onGunSettingsSet(self, _):
        ctrl = self.sessionProvider.shared.crosshair
        if ctrl is not None:
            markersInfo = ctrl.getGunMarkersSetInfo()
            vehicleInfo = self.__getVehicleInfo()
            self._parentObj.invalidateGunMarkers(markersInfo, vehicleInfo)
        return


class ShotResultIndicatorPlugin(CrosshairPlugin):
    __slots__ = ('__isEnabled', '__playerTeam', '__cache', '__colors', '__mapping', '__shotResultResolver', '__piercingMultiplier')

    def __init__(self, parentObj):
        super(ShotResultIndicatorPlugin, self).__init__(parentObj)
        self.__isEnabled = False
        self.__mapping = defaultdict(lambda : False)
        self.__playerTeam = 0
        self.__cache = defaultdict(int)
        self.__colors = None
        self.__shotResultResolver = gun_marker_ctrl.createShotResultResolver()
        self.__piercingMultiplier = 1
        return

    def start(self):
        crosshairCtrl = self.sessionProvider.shared.crosshair
        if crosshairCtrl is None:
            raise SoftException('Crosshair controller is not found')
        crosshairCtrl.onCrosshairViewChanged += self.__onCrosshairViewChanged
        crosshairCtrl.onGunMarkerStateChanged += self.__onGunMarkerStateChanged
        ctrl = self.sessionProvider.shared.feedback
        if ctrl is None:
            raise SoftException('Crosshair controller is not found')
        ctrl.onVehicleFeedbackReceived += self.__onVehicleFeedbackReceived
        g_playerEvents.onTeamChanged += self.__onTeamChanged
        self.__playerTeam = self.sessionProvider.getArenaDP().getNumberOfTeam()
        self.__setColors(self.settingsCore.getSetting(GRAPHICS.COLOR_BLIND))
        self.__setMapping(_SETTINGS_KEYS)
        self.__setEnabled(crosshairCtrl.getViewID())
        self.settingsCore.onSettingsChanged += self.__onSettingsChanged
        return

    def stop(self):
        ctrl = self.sessionProvider.shared.crosshair
        if ctrl is not None:
            ctrl.onCrosshairViewChanged -= self.__onCrosshairViewChanged
            ctrl.onGunMarkerStateChanged -= self.__onGunMarkerStateChanged
        ctrl = self.sessionProvider.shared.feedback
        if ctrl is not None:
            ctrl.onVehicleFeedbackReceived -= self.__onVehicleFeedbackReceived
        g_playerEvents.onTeamChanged -= self.__onTeamChanged
        self.settingsCore.onSettingsChanged -= self.__onSettingsChanged
        self.__colors = None
        return

    def _getSettings(self, key):
        return self.settingsCore.getSetting(key)

    def _getShotResolverResult(self, gunMarker):
        return self.__shotResultResolver.getShotResult(gunMarker, self.__playerTeam, self.__piercingMultiplier)

    def _getShotResult(self, gunMarkerState, supportMarkersInfo):
        return self._getShotResolverResult(gunMarkerState)

    def __setColors(self, isColorBlind):
        if isColorBlind:
            self.__colors = SHOT_RESULT_TO_ALT_COLOR
        else:
            self.__colors = SHOT_RESULT_TO_DEFAULT_COLOR

    def __setEnabled(self, viewID):
        self.__isEnabled = self.__mapping[viewID]
        if self.__isEnabled:
            for markerType, shotResult in viewitems(self.__cache):
                self._parentObj.setGunMarkerColor(markerType, self.__colors[shotResult])

        else:
            self.__cache.clear()

    def __setMapping(self, keys):
        for key in keys:
            settings = self._getSettings(key)
            if 'gunTagType' in settings:
                value = settings['gunTagType'] in _VIEW_CONSTANTS.GUN_TAG_SHOT_RESULT_TYPES
                self.__mapping[_SETTINGS_KEY_TO_VIEW_ID[key]] = value

    def __onGunMarkerStateChanged(self, markerType, gunMarkerState, supportMarkersInfo):
        if not self.__isEnabled:
            return
        shotResult = self._getShotResult(gunMarkerState, supportMarkersInfo)
        if self.__cache[markerType] == shotResult:
            return
        if self._parentObj.setGunMarkerColor(markerType, self.__colors[shotResult]):
            self.__cache[markerType] = shotResult

    def __onCrosshairViewChanged(self, viewID):
        self.__setEnabled(viewID)

    def __onSettingsChanged(self, diff):
        update = False
        if GRAPHICS.COLOR_BLIND in diff:
            self.__setColors(diff[GRAPHICS.COLOR_BLIND])
            update = True
        changed = set(diff.keys()) & _SETTINGS_KEYS
        if changed:
            self.__setMapping(changed)
            update = True
        if update:
            self.__setEnabled(self._parentObj.getViewID())

    def __onTeamChanged(self, teamID):
        self.__playerTeam = teamID

    def __onVehicleFeedbackReceived(self, eventID, _, value):
        if eventID == _FET.VEHICLE_ATTRS_CHANGED:
            self.__piercingMultiplier = value.get('gunPiercing', 1)


class DevShotResultIndicatorPlugin(ShotResultIndicatorPlugin):
    __slots__ = ()

    def _getShotResult(self, gunMarkerState, supportMarkersInfo):
        _ = tuple((self._getShotResolverResult(supportMarkerInfo) for supportMarkerInfo in supportMarkersInfo))
        return super(DevShotResultIndicatorPlugin, self)._getShotResult(gunMarkerState, supportMarkersInfo)


class SiegeModePlugin(CrosshairPlugin):
    __slots__ = ('__siegeState',)

    def __init__(self, parentObj):
        super(SiegeModePlugin, self).__init__(parentObj)
        self.__siegeState = _SIEGE_STATE.DISABLED

    def start(self):
        vStateCtrl = self.sessionProvider.shared.vehicleState
        if vStateCtrl is not None:
            vStateCtrl.onVehicleStateUpdated += self.__onVehicleStateUpdated
            vStateCtrl.onVehicleControlling += self.__onVehicleControlling
            vehicle = vStateCtrl.getControllingVehicle()
            if vehicle is not None:
                self.__onVehicleControlling(vehicle)
        return

    def stop(self):
        vStateCtrl = self.sessionProvider.shared.vehicleState
        if vStateCtrl is not None:
            vStateCtrl.onVehicleStateUpdated -= self.__onVehicleStateUpdated
            vStateCtrl.onVehicleControlling -= self.__onVehicleControlling
        return

    def __hasStaticNetOverride(self, vTypeDescr):
        return vTypeDescr.isWheeledVehicle or vTypeDescr.hasAutoSiegeMode or vTypeDescr.type.isDualgunVehicleType or vTypeDescr.isTwinGunVehicle or hasVehicleDescrMechanic(vTypeDescr, VehicleMechanicKeys.SHELL_PARAMS_SWITCHER)

    def __getStaticNetOverride(self, vTypeDescr):
        return (not vTypeDescr.type.isDualgunVehicleType, NET_TYPE_OVERRIDE.DISABLED)

    def __getSiegeEnabledNetOverride(self, vTypeDescr):
        return NET_TYPE_OVERRIDE.DISABLED if vTypeDescr.hasTurboshaftEngine else NET_TYPE_OVERRIDE.SIEGE_MODE

    def __getNetSeparatorOverride(self, vehicleDescr):
        if hasVehicleDescrMechanic(vehicleDescr, VehicleMechanicKeys.CHARGEABLE_BURST):
            return CROSSHAIR_CONSTANTS.NET_SEPARATOR_TYPE_SHORT
        if hasVehicleDescrMechanic(vehicleDescr, VehicleMechanicKeys.SHELL_CALIBRATION):
            return CROSSHAIR_CONSTANTS.NET_SEPARATOR_TYPE_SHORT
        gun = vehicleDescr.gun
        if 'autoreload' in gun.tags:
            return CROSSHAIR_CONSTANTS.NET_SEPARATOR_TYPE_EMPTY
        return CROSSHAIR_CONSTANTS.NET_SEPARATOR_TYPE_SHORT if 'controllableReload' in gun.tags else CROSSHAIR_CONSTANTS.NET_SEPARATOR_TYPE_DEFAULT

    def __onVehicleControlling(self, vehicle):
        ctrl = self.sessionProvider.shared.vehicleState
        vTypeDescr = vehicle.typeDescriptor
        if ctrl.isInPostmortem:
            if not hasVehicleDescrMechanic(vTypeDescr, VehicleMechanicKeys.PILLBOX_SIEGE_MODE):
                self._parentObj.as_setNetSeparatorVisibleS(True)
                self._parentObj.as_setNetTypeS(NET_TYPE_OVERRIDE.DISABLED)
                setNetSeparatorType = self.__getNetSeparatorOverride(vTypeDescr)
                self._parentObj.as_setNetSeparatorTypeS(setNetSeparatorType)
            return
        else:
            if vTypeDescr.hasSiegeMode and vTypeDescr.hasHydraulicChassis:
                value = ctrl.getStateValue(VEHICLE_VIEW_STATE.SIEGE_MODE)
                if value is not None:
                    self.__onVehicleStateUpdated(VEHICLE_VIEW_STATE.SIEGE_MODE, value)
                else:
                    self.__updateView()
            else:
                self.__siegeState = _SIEGE_STATE.DISABLED
                self.__updateView()
            return

    def __onVehicleStateUpdated(self, stateID, value):
        if stateID == VEHICLE_VIEW_STATE.SIEGE_MODE:
            siegeState, _ = value
            self.__siegeState = siegeState
            self.__updateView()
        elif stateID == VEHICLE_VIEW_STATE.SWITCHING:
            self.__siegeState = _SIEGE_STATE.DISABLED
            self.__updateView()

    def __updateView(self):
        vehicle = self.sessionProvider.shared.vehicleState.getControllingVehicle()
        if vehicle is None:
            return
        else:
            vTypeDescr = vehicle.typeDescriptor
            if hasVehicleDescrMechanic(vTypeDescr, VehicleMechanicKeys.PILLBOX_SIEGE_MODE) or hasVehicleDescrMechanic(vTypeDescr, VehicleMechanicKeys.LOW_CHARGE_SHOT):
                return
            self._parentObj.as_setNetSeparatorTypeS(self.__getNetSeparatorOverride(vTypeDescr))
            if self.__hasStaticNetOverride(vTypeDescr):
                separatorVisibility, netType = self.__getStaticNetOverride(vTypeDescr)
                self._parentObj.as_setNetSeparatorVisibleS(separatorVisibility)
                self._parentObj.as_setNetTypeS(netType)
                return
            self._parentObj.as_setNetSeparatorVisibleS(self.__siegeState == _SIEGE_STATE.DISABLED)
            if self.__siegeState == _SIEGE_STATE.ENABLED:
                self._parentObj.as_setNetTypeS(self.__getSiegeEnabledNetOverride(vTypeDescr))
            elif self.__siegeState == _SIEGE_STATE.DISABLED:
                self._parentObj.as_setNetTypeS(NET_TYPE_OVERRIDE.DISABLED)
            visibleMask = CROSSHAIR_CONSTANTS.VISIBLE_NET if self._isHideAmmo() else CROSSHAIR_CONSTANTS.VISIBLE_ALL
            visibleMask = visibleMask if self.__siegeState not in _SIEGE_STATE.SWITCHING else CROSSHAIR_CONSTANTS.INVISIBLE
            self._parentObj.as_setNetVisibleS(visibleMask)
            return


class ShotDonePlugin(CrosshairUpdatersPlugin, IShootingReactionsView):
    __slots__ = ()

    def _getViewUpdaters(self):
        return [ShootingReactionsUpdater(self)]

    def onDiscreteShotsDone(self, gunInstallationSlot, isCurrentVehicle):
        if not isCurrentVehicle or not gunInstallationSlot.isMainInstallation():
            return
        settings = self.sessionProvider.shared.ammo.getGunSettings()
        if settings.hasAutoReload() or settings.hasExtraShot():
            self._parentObj.as_showShotS()


class SpeedometerWheeledTech(CrosshairPlugin):
    __slots__ = ('__siegeState', '__burnoutLevelMax', '__burnoutWarningOn', '__viewID', '__destroyTimerShown', '__cachedBurnoutLevel')

    def __init__(self, parentObj):
        super(SpeedometerWheeledTech, self).__init__(parentObj)
        self.__siegeState = _SIEGE_STATE.DISABLED
        self.__burnoutLevelMax = 255.0
        self.__burnoutWarningOn = False
        self.__viewID = -1
        self.__destroyTimerShown = False
        self.__cachedBurnoutLevel = None
        return

    def start(self):
        vStateCtrl = self.sessionProvider.shared.vehicleState
        crosshairCtrl = self.sessionProvider.shared.crosshair
        if BattleReplay.g_replayCtrl.isPlaying:
            g_replayEvents.onTimeWarpStart += self.__onReplayTimeWarpStart
        if vStateCtrl is not None:
            vStateCtrl.onVehicleStateUpdated += self.__onVehicleStateUpdated
            vStateCtrl.onVehicleControlling += self.__onVehicleControlling
            crosshairCtrl.onCrosshairViewChanged += self.__onCrosshairViewChanged
            vehicle = vStateCtrl.getControllingVehicle()
            if vehicle is not None and vehicle.hasSpeedometer:
                self.__onVehicleControlling(vehicle)
        specCtrl = self.sessionProvider.shared.spectator
        if specCtrl is not None:
            specCtrl.onSpectatorViewModeChanged += self.__onSpectatorModeChanged
        add = g_eventBus.addListener
        add(GameEvent.DESTROY_TIMERS_PANEL, self.__destroyTimersListener, scope=EVENT_BUS_SCOPE.BATTLE)
        self.settingsCore.onSettingsChanged += self.__onSettingsChanged
        return

    def stop(self):
        vStateCtrl = self.sessionProvider.shared.vehicleState
        crosshairCtrl = self.sessionProvider.shared.crosshair
        if BattleReplay.g_replayCtrl.isPlaying:
            g_replayEvents.onTimeWarpStart -= self.__onReplayTimeWarpStart
        if vStateCtrl is not None:
            vStateCtrl.onVehicleStateUpdated -= self.__onVehicleStateUpdated
            vStateCtrl.onVehicleControlling -= self.__onVehicleControlling
            crosshairCtrl.onCrosshairViewChanged -= self.__onCrosshairViewChanged
        specCtrl = self.sessionProvider.shared.spectator
        if specCtrl is not None:
            specCtrl.onSpectatorViewModeChanged -= self.__onSpectatorModeChanged
        remove = g_eventBus.removeListener
        remove(GameEvent.DESTROY_TIMERS_PANEL, self.__destroyTimersListener, scope=EVENT_BUS_SCOPE.BATTLE)
        self.settingsCore.onSettingsChanged -= self.__onSettingsChanged
        return

    def __onVehicleControlling(self, vehicle):
        vStateCtrl = self.sessionProvider.shared.vehicleState
        vTypeDesc = vehicle.typeDescriptor
        if vTypeDesc.hasSpeedometer and vehicle.isAlive() and (vehicle.isPlayerVehicle or avatar_getter.getIsObserverFPV()):
            if vStateCtrl.isInPostmortem:
                self.__resetSpeedometer()
            self.__updateBurnoutWarning(vStateCtrl)
            self.__updateCurrentBurnoutLevel(vehicle)
            if self.settingsCore.getSetting(GAME.ENABLE_SPEEDOMETER):
                self.__addSpedometer(vehicle)
            self.__updateCurStateSpeedMode(vStateCtrl)
        else:
            self.parentObj.as_removeSpeedometerS()

    def __onVehicleStateUpdated(self, stateID, value):
        if stateID == VEHICLE_VIEW_STATE.SPEED and self.parentObj is not None:
            self.parentObj.as_updateSpeedS(value)
        elif stateID == VEHICLE_VIEW_STATE.DESTROYED and self.parentObj is not None:
            self.parentObj.as_removeSpeedometerS()
        elif stateID == VEHICLE_VIEW_STATE.SIEGE_MODE:
            self.__changeSpeedoType(*value)
        elif stateID == VEHICLE_VIEW_STATE.BURNOUT:
            self.__changeBurnoutLevel(value)
        elif stateID == VEHICLE_VIEW_STATE.REPAIRING:
            self.__stopEngineDamageWarning()
        elif stateID == VEHICLE_VIEW_STATE.BURNOUT_WARNING:
            if value > 0:
                self.__setEngineDamageWarning()
            elif self.__burnoutWarningOn:
                self.__stopEngineDamageWarning()
        elif stateID == VEHICLE_VIEW_STATE.DEVICES and self.parentObj is not None:
            if _DEVICE_ENGINE_NAME in value and _DEVICE_REPAIRED in value:
                self.parentObj.as_stopEngineCrushErrorS()
                self.__stopEngineDamageWarning()
        elif stateID == VEHICLE_VIEW_STATE.BURNOUT_UNAVAILABLE_DUE_TO_BROKEN_ENGINE and self.parentObj is not None:
            if not self.__destroyTimerShown:
                self.parentObj.as_setEngineCrushErrorS(INGAME_GUI.BURNOUT_HINT_ENGINEDAMAGED)
        return

    def __onCrosshairViewChanged(self, viewID):
        vStateCtrl = self.sessionProvider.shared.vehicleState
        vehicle = vStateCtrl.getControllingVehicle()
        if vehicle is None:
            return
        else:
            if vehicle.hasSpeedometer and viewID == CROSSHAIR_VIEW_ID.ARCADE:
                self.__onVehicleControlling(vehicle)
                self.__updateCurStateSpeedMode(vStateCtrl)
            return

    def __resetSpeedometer(self):
        self.parentObj.as_updateSpeedS(0)
        if self.__cachedBurnoutLevel is not None:
            self.parentObj.as_updateBurnoutS(self.__cachedBurnoutLevel)
        if self.__burnoutWarningOn:
            self.parentObj.as_setBurnoutWarningS(INGAME_GUI.BURNOUT_HINT_ENGINEDAMAGEWARNING)
        else:
            self.parentObj.as_stopBurnoutWarningS()
        return

    def __onSpectatorModeChanged(self, mode):
        self.parentObj.as_removeSpeedometerS()

    def __onReplayTimeWarpStart(self):
        self.__resetSpeedometer()

    def __updateCurStateSpeedMode(self, vStateCtrl):
        value = vStateCtrl.getStateValue(VEHICLE_VIEW_STATE.SIEGE_MODE)
        if value is not None:
            self.__onVehicleStateUpdated(VEHICLE_VIEW_STATE.SIEGE_MODE, value)
        else:
            self.__onVehicleStateUpdated(VEHICLE_VIEW_STATE.SIEGE_MODE, (_SIEGE_STATE.DISABLED, None))
        return

    def __updateCurrentBurnoutLevel(self, vehicle):
        self.__cachedBurnoutLevel = vehicle.burnoutLevel

    def __updateBurnoutWarning(self, vStateCtrl):
        value = vStateCtrl.getStateValue(VEHICLE_VIEW_STATE.BURNOUT_WARNING)
        self.__burnoutWarningOn = value

    def __getMaxSpeeds(self, vehicle):
        typeDesc = vehicle.typeDescriptor
        defaultVehicleDescr = typeDesc
        siegeVehicleDescr = None
        siegeMaxSpd = None
        if typeDesc.hasSiegeMode:
            defaultVehicleDescr = typeDesc.defaultVehicleDescr
            siegeVehicleDescr = typeDesc.siegeVehicleDescr
        if siegeVehicleDescr is not None:
            siegeEngineCfg = siegeVehicleDescr.type.xphysics['engines'][typeDesc.engine.name]
            siegeMaxSpd = round_py2_style_int(siegeEngineCfg['smplFwMaxSpeed'])
        defaultVehicleCfg = defaultVehicleDescr.type.xphysics['engines'][typeDesc.engine.name]
        normalMaxSpd = defaultVehicleCfg['smplFwMaxSpeed']
        return (round_py2_style_int(normalMaxSpd), siegeMaxSpd)

    def __addSpedometer(self, vehicle):
        normalMaxSpd, siegeMaxSpd = self.__getMaxSpeeds(vehicle)
        self.parentObj.as_removeSpeedometerS()
        self.parentObj.as_addSpeedometerS(normalMaxSpd, siegeMaxSpd)
        if self.__cachedBurnoutLevel is not None:
            self.parentObj.as_updateBurnoutS(self.__cachedBurnoutLevel)
        if self.__burnoutWarningOn:
            self.parentObj.as_setBurnoutWarningS(INGAME_GUI.BURNOUT_HINT_ENGINEDAMAGEWARNING)
        else:
            self.parentObj.as_stopBurnoutWarningS()
        return

    def __changeSpeedoType(self, siegeState, _):
        if siegeState == _SIEGE_STATE.ENABLED:
            self.parentObj.as_setSpeedModeS(True)
        elif siegeState == _SIEGE_STATE.DISABLED:
            self.parentObj.as_setSpeedModeS(False)
        self.__siegeState = siegeState

    def __changeBurnoutLevel(self, burnoutLevel):
        if burnoutLevel is not None and burnoutLevel <= self.__burnoutLevelMax:
            burnoutLevel = burnoutLevel / self.__burnoutLevelMax
            self.parentObj.as_updateBurnoutS(burnoutLevel)
            self.__cachedBurnoutLevel = burnoutLevel
        return

    def __setEngineDamageWarning(self):
        if not self.__destroyTimerShown:
            self.__burnoutWarningOn = True
            self.parentObj.as_setBurnoutWarningS(INGAME_GUI.BURNOUT_HINT_ENGINEDAMAGEWARNING)

    def __stopEngineDamageWarning(self):
        if self.parentObj is not None:
            self.__burnoutWarningOn = False
            self.parentObj.as_stopBurnoutWarningS()
        return

    def __destroyTimersListener(self, event):
        isShown = event.ctx['shown']
        if isShown is not None:
            self.__destroyTimerShown = isShown
        if not isShown:
            self.__stopEngineDamageWarning()
            self.parentObj.as_stopEngineCrushErrorS()
        return

    def __onSettingsChanged(self, diff):
        if GAME.ENABLE_SPEEDOMETER not in diff:
            return
        else:
            if diff[GAME.ENABLE_SPEEDOMETER]:
                if self.sessionProvider.shared.crosshair.getViewID() != CROSSHAIR_VIEW_ID.SNIPER:
                    vStateCtrl = self.sessionProvider.shared.vehicleState
                    if vStateCtrl is not None:
                        vehicle = vStateCtrl.getControllingVehicle()
                        if vehicle is not None and vehicle.hasSpeedometer:
                            self.__onVehicleControlling(vehicle)
            else:
                self.parentObj.as_removeSpeedometerS()
            return


class DualGunPlugin(CrosshairPlugin):
    __slots__ = ('__isDualGunVehicle',)

    def __init__(self, parentObj):
        super(DualGunPlugin, self).__init__(parentObj)
        self.__isDualGunVehicle = False

    def start(self):
        vStateCtrl = self.sessionProvider.shared.vehicleState
        crosshairCtrl = self.sessionProvider.shared.crosshair
        if vStateCtrl is not None:
            vStateCtrl.onVehicleControlling += self.__onVehicleControlling
            vStateCtrl.onVehicleStateUpdated += self.__onVehicleStateUpdated
            vehicle = vStateCtrl.getControllingVehicle()
            self.__onVehicleControlling(vehicle)
        if crosshairCtrl is not None:
            crosshairCtrl.onCrosshairViewChanged += self.__onCrosshairViewChanged
            crosshairCtrl.onMultiGunCollisionsUpdated += self.__onMultiGunCollisionsUpdated
        return

    def stop(self):
        self.__isDualGunVehicle = False
        vStateCtrl = self.sessionProvider.shared.vehicleState
        crosshairCtrl = self.sessionProvider.shared.crosshair
        if vStateCtrl is not None:
            vStateCtrl.onVehicleControlling -= self.__onVehicleControlling
            vStateCtrl.onVehicleStateUpdated -= self.__onVehicleStateUpdated
        if crosshairCtrl is not None:
            crosshairCtrl.onCrosshairViewChanged -= self.__onCrosshairViewChanged
            crosshairCtrl.onMultiGunCollisionsUpdated -= self.__onMultiGunCollisionsUpdated
        return

    def __getChargeMarkerState(self, viewID, collisions):
        if len(collisions) != 2:
            return DUAL_GUN_MARKER_STATE.DIMMED
        if viewID == CROSSHAIR_VIEW_ID.ARCADE:
            if any(collisions):
                return DUAL_GUN_MARKER_STATE.VISIBLE
            return DUAL_GUN_MARKER_STATE.DIMMED
        if viewID == CROSSHAIR_VIEW_ID.SNIPER:
            hasLeft, hasRight = collisions
            chargeState = DUAL_GUN_MARKER_STATE.DIMMED
            if hasLeft and hasRight:
                chargeState = DUAL_GUN_MARKER_STATE.VISIBLE
            elif hasLeft:
                chargeState = DUAL_GUN_MARKER_STATE.LEFT_PART_ACTIVE
            elif hasRight:
                chargeState = DUAL_GUN_MARKER_STATE.RIGHT_PART_ACTIVE
            return chargeState
        return DUAL_GUN_MARKER_STATE.DIMMED

    def __onVehicleControlling(self, vehicle):
        self.__isDualGunVehicle = vehicle is not None and vehicle.isAlive() and vehicle.typeDescriptor.isDualgunVehicle
        self.__updateDualGunMarkerState()
        return

    def __onVehicleStateUpdated(self, stateID, value):
        if stateID == VEHICLE_VIEW_STATE.SIEGE_MODE:
            self.__updateSiegeState(*value)
        if stateID == VEHICLE_VIEW_STATE.DUAL_GUN_CHARGER:
            self.__updateDualGunChargeState(*value)

    def __onCrosshairViewChanged(self, viewID):
        self.__updateDualGunMarkerState(viewID=viewID)

    def __onMultiGunCollisionsUpdated(self, collisions):
        self.__updateDualGunMarkerState(collisions=collisions)

    def __updateSiegeState(self, siegeState, _):
        if siegeState == _SIEGE_STATE.DISABLED:
            self.parentObj.as_cancelDualGunChargeS()

    def __updateDualGunChargeState(self, state, time):
        pingCompensation = SERVER_TICK_LENGTH * MS_IN_SECOND
        if state == DUALGUN_CHARGER_STATUS.PREPARING:
            baseTime, timeLeft = time
            self.parentObj.as_startDualGunChargingS(timeLeft * MS_IN_SECOND - pingCompensation, baseTime * MS_IN_SECOND)
        elif state in (DUALGUN_CHARGER_STATUS.CANCELED, DUALGUN_CHARGER_STATUS.UNAVAILABLE):
            self.parentObj.as_cancelDualGunChargeS()

    def __updateDualGunMarkerState(self, viewID=None, collisions=None):
        if not self.__isDualGunVehicle:
            return
        else:
            crosshairCtrl = self.sessionProvider.shared.crosshair
            if crosshairCtrl is None and (viewID is None or collisions is None):
                return
            viewID = viewID if viewID is not None else crosshairCtrl.getViewID()
            collisions = collisions if collisions is not None else crosshairCtrl.getMultiGunCollisions()
            self.parentObj.as_updateDualGunMarkerStateS(self.__getChargeMarkerState(viewID, collisions))
            return


class ArtyCameraDistancePlugin(_DistancePlugin):
    __slots__ = ()
    _MIN_VALUE = 0.0
    _MID_VALUE = 0.5
    _MAX_VALUE = 1.0

    def _update(self):
        self.__updateCameraDistance()

    def _onCrosshairViewChanged(self, viewID):
        self._interval.stop()
        if viewID == CROSSHAIR_VIEW_ID.STRATEGIC:
            self.__updateCameraDistance()
            self._interval.start()

    def __updateCameraDistance(self):
        inputHandler = avatar_getter.getInputHandler()
        if inputHandler is None or inputHandler.ctrlModeName not in (CTRL_MODE_NAME.STRATEGIC, CTRL_MODE_NAME.ARTY) or not inputHandler.ctrl.isEnabled:
            return
        else:
            if GUI_SETTINGS.spgAlternativeAimingCameraEnabled and self.settingsCore.getSetting(SPGAim.AUTO_CHANGE_AIM_MODE):
                self.__updateWithAutoChangeMode(inputHandler.ctrl)
            else:
                self.__simpleUpdate(inputHandler.ctrl)
            return

    def __simpleUpdate(self, ctrl):
        value = (1.0 - ctrl.getCamDistRatio()) * (self._MAX_VALUE - self._MIN_VALUE)
        self._parentObj.as_updateScaleWidgetS(value)

    def __updateWithAutoChangeMode(self, curCtrl):
        minV, transition, maxV = curCtrl.getScaleParams()
        camDist = curCtrl.getCamDist()
        if camDist <= transition:
            ratioDist = (camDist - minV) / (transition - minV)
            value = (1.0 - ratioDist) * (self._MID_VALUE - self._MIN_VALUE) + self._MID_VALUE
        else:
            ratioDist = (camDist - transition) / (maxV - transition)
            value = (1.0 - ratioDist) * (self._MAX_VALUE - self._MID_VALUE)
        self._parentObj.as_updateScaleWidgetS(value)


class SPGShotIndicatorState(IntEnum):
    NOT_ACTIVE = 0
    ACTIVE = 1
    EMPTY_SHELL = 2
    ACTIVE_EMPTY_SHELL = 3


SPGShotResultData = namedtuple('ArtyShotResultVO', ['shotIdx',
 'shellTypeName',
 'shotResult',
 'state'])

class SPGShotResultIndicatorPlugin(CrosshairPlugin):
    __slots__ = ('__isEnabled', '__cache', '__currentFlyTimes')

    def __init__(self, parentObj):
        super(SPGShotResultIndicatorPlugin, self).__init__(parentObj)
        self.__isEnabled = False
        self.__cache = {}
        self.__currentFlyTimes = {}

    def start(self):
        crosshairCtrl = self.sessionProvider.shared.crosshair
        if crosshairCtrl is not None:
            crosshairCtrl.onCrosshairViewChanged += self.__onCrosshairViewChanged
            crosshairCtrl.onSPGShotsIndicatorStateChanged += self.__onSPGShotsIndicatorStateChanged
        ammoCtrl = self.sessionProvider.shared.ammo
        if ammoCtrl is not None:
            ammoCtrl.onCurrentShellChanged += self.__onCurrentShellChanged
            ammoCtrl.onShellsUpdated += self.__onShellsUpdated
        self.settingsCore.onSettingsChanged += self.__onSettingsChanged
        self.__setEnabled(self._parentObj.getViewID())
        return

    def stop(self):
        self.__clear()
        self.settingsCore.onSettingsChanged -= self.__onSettingsChanged
        ammoCtrl = self.sessionProvider.shared.ammo
        if ammoCtrl is not None:
            ammoCtrl.onShellsUpdated -= self.__onShellsUpdated
            ammoCtrl.onCurrentShellChanged -= self.__onCurrentShellChanged
        crosshairCtrl = self.sessionProvider.shared.crosshair
        if crosshairCtrl is not None:
            crosshairCtrl.onCrosshairViewChanged -= self.__onCrosshairViewChanged
            crosshairCtrl.onSPGShotsIndicatorStateChanged -= self.__onSPGShotsIndicatorStateChanged
        return

    def __setEnabled(self, viewID):
        self.__isEnabled = viewID in (CROSSHAIR_VIEW_ID.STRATEGIC,) and self.settingsCore.getSetting(SPGAim.SHOTS_RESULT_INDICATOR)
        currentState = self.sessionProvider.shared.crosshair.getSPGShotsIndicatorState()
        ammoCtrl = self.sessionProvider.shared.ammo
        if not self.__isEnabled:
            self.__clear()
        elif currentState or ammoCtrl is not None and ammoCtrl.getAllShellsQuantityLeft() <= 0:
            self.__onSPGShotsIndicatorStateChanged(currentState)
        return

    def __clear(self):
        self.__cache.clear()
        self.__currentFlyTimes.clear()
        self._parentObj.as_setGunMarkersIndicatorsS([])

    def __onCrosshairViewChanged(self, viewID):
        self.__setEnabled(viewID)

    def __getState(self, vehicleDescriptor, shotIdx, shotIntCD, currentShell=None):
        ammoCtrl = self.sessionProvider.shared.ammo
        isEmpty = False
        if ammoCtrl is not None and ammoCtrl.shellInAmmo(shotIntCD):
            quantity, _ = ammoCtrl.getShells(shotIntCD)
            if quantity <= 0:
                isEmpty = True
        else:
            isEmpty = True
        if currentShell is None:
            if shotIdx == vehicleDescriptor.activeGunShotIndex:
                if not isEmpty:
                    return SPGShotIndicatorState.ACTIVE
                return SPGShotIndicatorState.ACTIVE_EMPTY_SHELL
        elif shotIntCD == currentShell:
            if not isEmpty:
                return SPGShotIndicatorState.ACTIVE
            return SPGShotIndicatorState.ACTIVE_EMPTY_SHELL
        return SPGShotIndicatorState.NOT_ACTIVE if not isEmpty else SPGShotIndicatorState.EMPTY_SHELL

    def __onCurrentShellChanged(self, currentIntCD):
        vehicle = self.sessionProvider.shared.vehicleState.getControllingVehicle()
        if self.__isEnabled and vehicle is not None:
            vehicleDescriptor = vehicle.typeDescriptor
            for intCD, data in viewitems(self.__cache):
                state = self.__getState(vehicleDescriptor, data.shotIdx, intCD, currentShell=currentIntCD)
                self.__cache[intCD] = SPGShotResultData(data.shotIdx, data.shellTypeName, data.shotResult, int(state))

            self.__updateUIIndicators()
        return

    def __onShellsUpdated(self, *args, **_):
        intCD = args[0]
        quantity = args[1]
        flyTimeIsActive = None
        if self.__isEnabled and quantity == 0 and intCD in self.__cache:
            if self.__cache[intCD].state == SPGShotIndicatorState.ACTIVE:
                newState = SPGShotIndicatorState.ACTIVE_EMPTY_SHELL
            else:
                newState = SPGShotIndicatorState.EMPTY_SHELL
            flyTimeIsActive = self.__flyTimeIsActive(self.__cache[intCD].shotResult, newState)
            self.__cache[intCD] = SPGShotResultData(self.__cache[intCD].shotIdx, self.__cache[intCD].shellTypeName, self.__cache[intCD].shotResult, int(newState))
            self.__updateUIIndicators()
        if flyTimeIsActive is not None and intCD in self.__currentFlyTimes and self.__currentFlyTimes[intCD][1] != flyTimeIsActive:
            flyTime = self.__currentFlyTimes[intCD][0]
            self.__currentFlyTimes[intCD] = (flyTime, flyTimeIsActive)
            self._parentObj.as_setShotFlyTimesS([{'shellIntCD': intCD,
              'flyTime': flyTime if flyTimeIsActive else -1.0}])
        return

    def __onSPGShotsIndicatorStateChanged(self, shotStates):
        vehicle = self.sessionProvider.shared.vehicleState.getControllingVehicle()
        if self.__isEnabled and vehicle is not None:
            vehicleDescriptor = vehicle.typeDescriptor
            needIndicatorsUpdate = False
            for i, shotDescr in enumerate(vehicleDescriptor.gun.shots):
                intCD = shotDescr.shell.compactDescr
                state = self.__getState(vehicleDescriptor, i, intCD)
                shotState = shotStates.get(i, None)
                shotResult = SPGShotResultEnum.NOT_HIT
                if shotState is not None:
                    shotResult = shotState[0]
                    self.__currentFlyTimes[intCD] = (self.__roundTime(shotState[1]), self.__flyTimeIsActive(shotResult, state))
                currentResult = self.__cache.get(intCD, None)
                shellTypeNameR = R.strings.item_types.shell.kindsAbbreviation.dyn(shotDescr.shell.kind)
                if currentResult is None or self.__cache[intCD].shotResult != shotResult or self.__cache[intCD].state != state:
                    self.__cache[intCD] = SPGShotResultData(i, backport.text(shellTypeNameR()) if shellTypeNameR else '', int(shotResult), int(state))
                    needIndicatorsUpdate = True

            if needIndicatorsUpdate:
                self.__updateUIIndicators()
            self._parentObj.as_setShotFlyTimesS([ {'shellIntCD': k,
             'flyTime': v[0] if v[1] else -1.0} for k, v in viewitems(self.__currentFlyTimes) ])
        return

    def __updateUIIndicators(self):
        ammoCtrl = self.sessionProvider.shared.ammo
        if ammoCtrl is not None:
            indicators = [ {'shellIntCD': intCD,
             'shellTypeName': self.__cache[intCD].shellTypeName,
             'shotResult': self.__cache[intCD].shotResult,
             'state': self.__cache[intCD].state} for intCD in ammoCtrl.getShellsOrderIter() if intCD in self.__cache ]
            self._parentObj.as_setGunMarkersIndicatorsS(indicators)
        return

    def __roundTime(self, flyTime):
        flyTime *= 10
        flyTime = int(flyTime + (0.5 if flyTime > 0 else -0.5))
        return float(flyTime) / 10

    def __onSettingsChanged(self, diff):
        if SPGAim.SHOTS_RESULT_INDICATOR in diff:
            self.__setEnabled(self.parentObj.getViewID())

    def __flyTimeIsActive(self, shotResult, shellState):
        return shotResult == SPGShotResultEnum.HIT and shellState not in (SPGShotIndicatorState.ACTIVE_EMPTY_SHELL, SPGShotIndicatorState.EMPTY_SHELL)


class MutableDamagePlugin(_DistancePlugin):
    __slots__ = ('__targetID', '__shellDescr')

    def __init__(self, parentObj):
        super(MutableDamagePlugin, self).__init__(parentObj)
        self.__targetID = 0
        self.__shellDescr = None
        return

    def start(self):
        super(MutableDamagePlugin, self).start()
        ctrl = self.sessionProvider.shared.feedback
        if ctrl is not None:
            ctrl.onVehicleFeedbackReceived += self.__onVehicleFeedbackReceived
        ammoCtrl = self.sessionProvider.shared.ammo
        if ammoCtrl is not None:
            self.__invalidateCurrentShell()
            ammoCtrl.onCurrentShellChanged += self.__invalidateCurrentShell
            ammoCtrl.onCurrentShellReset += self.__invalidateCurrentShell
        return

    def stop(self):
        super(MutableDamagePlugin, self).stop()
        ctrl = self.sessionProvider.shared.feedback
        if ctrl is not None:
            ctrl.onVehicleFeedbackReceived -= self.__onVehicleFeedbackReceived
        ammoCtrl = self.sessionProvider.shared.ammo
        if ammoCtrl is not None:
            ammoCtrl.onCurrentShellChanged -= self.__invalidateCurrentShell
            ammoCtrl.onCurrentShellReset -= self.__invalidateCurrentShell
        self.__shellDescr = None
        return

    def _update(self):
        target = BigWorld.entity(self.__targetID)
        isEnemy = self.sessionProvider.getCtx().isEnemy(self.__targetID)
        if target and target.isAlive() and isEnemy:
            self.__updateDamage(target)
        else:
            self.__stopTrack()

    def _onCrosshairViewChanged(self, viewID):
        if viewID not in (CROSSHAIR_VIEW_ID.ARCADE, CROSSHAIR_VIEW_ID.SNIPER):
            self.__stopTrack(immediate=True)

    def __startTrack(self, vehicleID, target):
        self._interval.stop()
        self.__targetID = vehicleID
        self._interval.start()
        self.__updateDamage(target)

    def __stopTrack(self, immediate=False):
        self._interval.stop()
        self._parentObj.clearMutableDamage(immediate=immediate)
        self.__targetID = 0

    def __isShotWithMutableDamage(self):
        return self.__shellDescr.isDamageMutable if self.__shellDescr else False

    def __invalidateCurrentShell(self, *_):
        ammoCtrl = self.sessionProvider.shared.ammo
        currentShellCD, gunSettings = ammoCtrl.getCurrentShellCD(), ammoCtrl.getGunSettings()
        self.__shellDescr = gunSettings.getShellDescriptor(currentShellCD) if currentShellCD else None
        if not self.__isShotWithMutableDamage():
            self._parentObj.clearMutableDamage(immediate=True)
        return

    def __updateDamage(self, target):
        if self.__isShotWithMutableDamage():
            dist = int(avatar_getter.getDistanceToTarget(target))
            damage = int(computeDamageAtDist(self.__shellDescr.armorDamage, dist))
            if damage > 0:
                self._parentObj.setMutableDamage(damage)
            else:
                self._parentObj.clearMutableDamage()

    def __onVehicleFeedbackReceived(self, eventID, vehicleID, value):
        if eventID == _FET.ENTITY_IN_FOCUS:
            if self._parentObj.getViewID() not in (CROSSHAIR_VIEW_ID.ARCADE, CROSSHAIR_VIEW_ID.SNIPER):
                return
            isInFocus, entityType = value
            target = BigWorld.entity(vehicleID)
            isEnemy = self.sessionProvider.getCtx().isEnemy(vehicleID)
            if entityType == ENTITY_IN_FOCUS_TYPE.VEHICLE:
                if isInFocus and target and target.isAlive() and isEnemy:
                    self.__startTrack(vehicleID, target)
                else:
                    self.__stopTrack()


class AimDamagePlugin(CrosshairPlugin):
    __slots__ = ('__shellDamage', '__vehicleDamageRate', '__highDamageReference', '__mediumDamageReference', '__hasDamageReferences', '__damageEvents', '__gunInstallations')
    _AGGREGATION_COUNT = 3
    _AGGREGATION_DELTA = _AGGREGATION_COUNT * 0.1
    _HIGH_DAMAGE_RATE = 0.7
    _MEDIUM_DAMAGE_RATE = 0.3
    _DAMAGE_EVENTS = {_FET.VEHICLE_ARMOR_PIERCED,
     _FET.VEHICLE_CRITICAL_HIT,
     _FET.VEHICLE_CRITICAL_HIT_CHASSIS_PIERCED,
     _FET.VEHICLE_CRITICAL_HIT_CHASSIS}

    def __init__(self, parentObj):
        super(AimDamagePlugin, self).__init__(parentObj)
        self.__shellDamage = 0.0
        self.__vehicleDamageRate = 0.0
        self.__highDamageReference = 0.0
        self.__mediumDamageReference = 0.0
        self.__hasDamageReferences = False
        self.__damageEvents = deque()
        self.__gunInstallations = []

    def start(self):
        ammoCtrl = self.sessionProvider.shared.ammo
        if ammoCtrl is not None:
            ammoCtrl.onCurrentShellChanged += self.__invalidateCurrentShell
            ammoCtrl.onCurrentShellReset += self.__invalidateCurrentShell
            self.__invalidateCurrentShell()
        vStateCtrl = self.sessionProvider.shared.vehicleState
        if vStateCtrl is not None:
            vStateCtrl.onVehicleControlling += self.__invalidateCurrentVehicle
            vehicle = vStateCtrl.getControllingVehicle()
            self.__invalidateCurrentVehicle(vehicle)
        feedbackCtrl = self.sessionProvider.shared.feedback
        if feedbackCtrl is not None:
            feedbackCtrl.onVehicleFeedbackReceived += self.__onVehicleFeedbackReceived
        return

    def stop(self):
        self.__damageEvents.clear()
        self.__gunInstallations = []
        feedbackCtrl = self.sessionProvider.shared.feedback
        if feedbackCtrl is not None:
            feedbackCtrl.onVehicleFeedbackReceived -= self.__onVehicleFeedbackReceived
        vStateCtrl = self.sessionProvider.shared.vehicleState
        if vStateCtrl is not None:
            vStateCtrl.onVehicleControlling -= self.__invalidateCurrentVehicle
        ammoCtrl = self.sessionProvider.shared.ammo
        if ammoCtrl is not None:
            ammoCtrl.onCurrentShellChanged -= self.__invalidateCurrentShell
            ammoCtrl.onCurrentShellReset -= self.__invalidateCurrentShell
        return

    def _invalidateAimDamage(self, gunInstallationIndex, damage):
        self.__collectDamageEvent(gunInstallationIndex, damage)
        if damage > 0 and not BattleReplay.g_replayCtrl.isTimeWarpInProgress:
            self.__invalidateAimDamage()

    def __onVehicleFeedbackReceived(self, eventID, _, value):
        if eventID in self._DAMAGE_EVENTS:
            self._invalidateAimDamage(*value)

    def __collectDamageEvent(self, index, damage):
        if index < len(self.__gunInstallations) and self.__gunInstallations[index].isMainInstallation():
            self.__damageEvents.appendleft((BigWorld.time(), damage))

    def __invalidateAimDamage(self):
        aggregationTime = BigWorld.time() - self._AGGREGATION_DELTA
        self.__damageEvents = tuple(takewhile(lambda event: event[0] > aggregationTime, self.__damageEvents))
        self.__damageEvents = deque(self.__damageEvents[:self._AGGREGATION_COUNT])
        self.__updateAimDamageStage(sum((event[1] for event in self.__damageEvents)))

    def __invalidateCurrentShell(self, *_):
        ammoCtrl = self.sessionProvider.shared.ammo
        currentShellCD, gunSettings = ammoCtrl.getCurrentShellCD(), ammoCtrl.getGunSettings()
        self.__shellDamage = gunSettings.getShellDescriptor(currentShellCD).armorDamage[0] if currentShellCD else 0.0
        self.__invalidateDamageReferences()

    def __invalidateCurrentVehicle(self, vehicle):
        self.__vehicleDamageRate = 0.0
        if vehicle is not None and vehicle.typeDescriptor.isAutoShootGunVehicle:
            self.__vehicleDamageRate = self._AGGREGATION_DELTA / vehicle.typeDescriptor.gun.clip[1]
            self.__gunInstallations = vehicle.typeDescriptor.gunInstallations
        self.__invalidateDamageReferences()
        return

    def __invalidateDamageReferences(self):
        potentialDamageReference = self.__shellDamage * self.__vehicleDamageRate
        self.__highDamageReference = potentialDamageReference * self._HIGH_DAMAGE_RATE
        self.__mediumDamageReference = potentialDamageReference * self._MEDIUM_DAMAGE_RATE
        self.__hasDamageReferences = potentialDamageReference > 0
        self.__damageEvents.clear()

    def __updateAimDamageStage(self, damage):
        if not damage or not self.__hasDamageReferences:
            return
        if damage > self.__highDamageReference:
            stage = _VIEW_CONSTANTS.AIM_DAMAGE_STAGE_2
        elif damage > self.__mediumDamageReference:
            stage = _VIEW_CONSTANTS.AIM_DAMAGE_STAGE_1
        else:
            stage = _VIEW_CONSTANTS.AIM_DAMAGE_STAGE_0
        self.parentObj.as_setAimDamageStageS(stage)


class CameraTransitionPlugin(CrosshairPlugin):
    __slots__ = ()
    _TRANSITION_SOUNDS = {CTRL_MODE_NAME.DUAL_GUN: DualGunSoundEvents.DAULGUN_RELOAD_SNIPER_SWITCH,
     CTRL_MODE_NAME.TWIN_GUN: DualGunSoundEvents.DAULGUN_RELOAD_SNIPER_SWITCH}

    def start(self):
        add = g_eventBus.addListener
        add(GameEvent.SNIPER_CAMERA_TRANSITION, self.__onSniperCameraTransition, scope=EVENT_BUS_SCOPE.BATTLE)

    def stop(self):
        remove = g_eventBus.removeListener
        remove(GameEvent.SNIPER_CAMERA_TRANSITION, self.__onSniperCameraTransition, scope=EVENT_BUS_SCOPE.BATTLE)

    def __onSniperCameraTransition(self, event):
        transitionSide, transitionTime = event.ctx.get('transitionSide'), event.ctx.get('transitionTime')
        self.parentObj.as_runCameraTransitionFxS(transitionSide, transitionTime * MS_IN_SECOND)
        self._playSound2D(self._TRANSITION_SOUNDS.get(event.ctx.get('ctrlModeName')))


class VehicleMechanicCrosshairPlugin(CrosshairUpdatersPlugin, ContainersListener):

    def stop(self):
        self._clearParentState()
        super(VehicleMechanicCrosshairPlugin, self).stop()

    def _clearParentState(self):
        pass


class DualAccuracyGunPlugin(VehicleMechanicCrosshairPlugin, IDualAccuracyView):

    def setDualAccuracyState(self, isActive):
        self.parentObj.as_setSecondaryGunMarkerActiveS(not isActive)
        self.parentObj.as_setDispersionCircleThicknessS(not isActive)

    def _clearParentState(self):
        self.parentObj.as_setDispersionCircleThicknessS(False)
        self.parentObj.as_setSecondaryGunMarkerActiveS(False)

    def _getViewUpdaters(self):
        return [DualAccuracyUpdater(self)]


class TwinGunPlugin(VehicleMechanicCrosshairPlugin, ITwinGunView):
    _UNDEFINED_TARGET_ID = -1

    def __init__(self, parentObj):
        super(TwinGunPlugin, self).__init__(parentObj)
        self.__targetID = self._UNDEFINED_TARGET_ID

    def setDoubleBarrelMode(self, isActive):
        self.__updateTwinGunMarkerState()
        self.parentObj.as_setTwinGunMarkerActiveS(isActive)

    def start(self):
        self.__targetID = avatar_getter.getTargetID(self._UNDEFINED_TARGET_ID)
        feedbackCtrl = self.sessionProvider.shared.feedback
        if feedbackCtrl is not None:
            feedbackCtrl.onVehicleFeedbackReceived += self.__onVehicleFeedbackReceived
        crosshairCtrl = self.sessionProvider.shared.crosshair
        if crosshairCtrl is not None:
            crosshairCtrl.onMultiGunCollisionsUpdated += self.__onMultiGunCollisionsUpdated
        super(TwinGunPlugin, self).start()
        return

    def stop(self):
        self.__targetID = self._UNDEFINED_TARGET_ID
        feedbackCtrl = self.sessionProvider.shared.feedback
        if feedbackCtrl is not None:
            feedbackCtrl.onVehicleFeedbackReceived -= self.__onVehicleFeedbackReceived
        crosshairCtrl = self.sessionProvider.shared.crosshair
        if crosshairCtrl is not None:
            crosshairCtrl.onMultiGunCollisionsUpdated -= self.__onMultiGunCollisionsUpdated
        super(TwinGunPlugin, self).stop()
        return

    def _clearParentState(self):
        self.parentObj.as_setTwinGunMarkerStateS(DUAL_GUN_MARKER_STATE.VISIBLE)
        self.parentObj.as_setTwinGunMarkerActiveS(False)

    def _getViewUpdaters(self):
        return [TwinGunUpdater(self)]

    def __isAliveEnemyInFocus(self):
        targetEntity = BigWorld.entity(self.__targetID) if self.__targetID != self._UNDEFINED_TARGET_ID else None
        return targetEntity is not None and targetEntity.isAlive() and not targetEntity.isPlayerTeam

    def __getTwinGunMarkerState(self, collisions):
        if len(collisions) != 2 or not self.__isAliveEnemyInFocus():
            return DUAL_GUN_MARKER_STATE.VISIBLE
        hasLeft, hasRight = collisions
        if hasLeft and hasRight:
            markerState = DUAL_GUN_MARKER_STATE.VISIBLE
        elif hasLeft:
            markerState = DUAL_GUN_MARKER_STATE.LEFT_PART_ACTIVE
        elif hasRight:
            markerState = DUAL_GUN_MARKER_STATE.RIGHT_PART_ACTIVE
        else:
            markerState = DUAL_GUN_MARKER_STATE.DIMMED
        return markerState

    def __onMultiGunCollisionsUpdated(self, collisions):
        self.__updateTwinGunMarkerState(collisions=collisions)

    def __onVehicleFeedbackReceived(self, eventID, entityID, value):
        if eventID == _FET.ENTITY_IN_FOCUS:
            self.__targetID = entityID if value.isInFocus else self._UNDEFINED_TARGET_ID
            self.__updateTwinGunMarkerState()

    def __updateTwinGunMarkerState(self, collisions=None):
        crosshairCtrl = self.sessionProvider.shared.crosshair
        if crosshairCtrl is None and collisions is None:
            return
        else:
            collisions = collisions if collisions is not None else crosshairCtrl.getMultiGunCollisions()
            self.parentObj.as_setTwinGunMarkerStateS(self.__getTwinGunMarkerState(collisions))
            return


class BattleFuryPlugin(VehicleMechanicCrosshairPlugin, IMechanicStatesListenerLogic):

    def __init__(self, parentObj):
        super(BattleFuryPlugin, self).__init__(parentObj)
        self.__isActive = False
        self.__level = 0

    @eventHandler
    def onStatePrepared(self, state):
        self.parentObj.as_setReloadBoostBorderS(True, self.__isActive)
        self.__update(state)

    @eventHandler
    def onStateObservation(self, state):
        self.__update(state)

    @eventHandler
    def onStateTick(self, state):
        self.__update(state)

    def _clearParentState(self):
        self.parentObj.as_setReloadBoostBorderS(False, False)
        self.parentObj.as_setReloadBoostS(False)

    def _getViewUpdaters(self):
        return [VehicleMechanicStatesUpdater(VehicleMechanicKeys.BATTLE_FURY, self)]

    def __update(self, state):
        if state.level != self.__level:
            self.__level = state.level
            isActive = self.__level > 0
            if self.__isActive:
                self.parentObj.as_setReloadBoostBorderBlinkS()
            if self.__isActive != isActive:
                self.__isActive = isActive
                self.parentObj.as_setReloadBoostBorderS(True, isActive)
                self.parentObj.as_setReloadBoostS(isActive)


class StanceDancePlugin(VehicleMechanicCrosshairPlugin, IMechanicStatesListenerLogic):

    def __init__(self, parentObj):
        super(StanceDancePlugin, self).__init__(parentObj)
        self.__isBoosted = False

    @eventHandler
    def onStatePrepared(self, state):
        self.__update(state)

    @eventHandler
    def onStateObservation(self, state):
        self.__update(state)

    @eventHandler
    def onStateTick(self, state):
        self.__update(state)

    def _clearParentState(self):
        self.parentObj.as_setReloadBoostS(False)

    def _getViewUpdaters(self):
        return [VehicleMechanicStatesUpdater(VehicleMechanicKeys.STANCE_DANCE, self)]

    def __update(self, state):
        if self.__isBoosted != state.isActiveFightState:
            self.__isBoosted = state.isActiveFightState
            self.parentObj.as_setReloadBoostS(self.__isBoosted)


class AccuracyStacksPlugin(VehicleMechanicCrosshairPlugin, IMechanicStatesListenerLogic):

    def __init__(self, parentObj):
        super(AccuracyStacksPlugin, self).__init__(parentObj)
        self.__level = 0

    @eventHandler
    def onStatePrepared(self, state):
        self.__update(state)

    @eventHandler
    def onStateTransition(self, prevState, newState):
        self.__update(newState)

    def _clearParentState(self):
        self.parentObj.as_setAccuracyStacksProgressS(0)

    def _getViewUpdaters(self):
        return [VehicleMechanicStatesUpdater(VehicleMechanicKeys.ACCURACY_STACKS, self)]

    def __update(self, state):
        if state.level != self.__level:
            self.__level = state.level
            self.parentObj.as_setAccuracyStacksProgressS(self.__level)


class OverheatStacksPlugin(VehicleMechanicCrosshairPlugin, IMechanicPassengerView):

    def setVisibleForPassenger(self, visibleForPassenger):
        self.parentObj.as_setAlternateZoomPositionS(visibleForPassenger)

    def _clearParentState(self):
        self.parentObj.as_setAlternateZoomPositionS(False)

    def _getViewUpdaters(self):
        return [VehicleMechanicPassengerUpdater(VehicleMechanicKeys.OVERHEAT_STACKS, self)]


class ChargePlugin(VehicleMechanicCrosshairPlugin, IMechanicStatesListenerLogic):

    def __init__(self, parentObj):
        super(ChargePlugin, self).__init__(parentObj)
        self.__progress = 0
        self.__level = 0
        self.__isCharging = False
        self.__isShootBlock = False

    @eventHandler
    def onStatePrepared(self, state):
        self.__update(state)

    @eventHandler
    def onStateTransition(self, prevState, newState):
        self.__update(newState)

    @eventHandler
    def onStateTick(self, state):
        self.__update(state)

    def _clearParentState(self):
        self.parentObj.as_setChargeGunActiveS(False)
        self.parentObj.as_setChargeGunStateS(0, 0, False)

    def _getViewUpdaters(self):
        return [VehicleMechanicStatesUpdater(VehicleMechanicKeys.CHARGE_SHOT, self)]

    def __update(self, state):
        if self.__isCharging != state.hasCharging:
            self.__isCharging = state.hasCharging
            self.parentObj.as_setChargeGunActiveS(self.__isCharging)
        if self.__isShootBlock != state.hasShotBlock or self.__progress != state.progress(state.timeLeft()) or self.__level != state.level:
            self.__progress = state.progress(state.timeLeft())
            self.__level = state.level
            self.__isShootBlock = state.hasShotBlock
            self.parentObj.as_setChargeGunStateS(self.__progress, self.__level, self.__isShootBlock)


class ReticlePillboxPlugin(VehicleMechanicCrosshairPlugin, IMechanicPassengerView, IMechanicStatesListenerLogic):

    def __init__(self, parentObj):
        super(ReticlePillboxPlugin, self).__init__(parentObj)
        self.__isVisibleForPassenger = False
        self.__state = _SIEGE_STATE.DISABLED

    def setVisibleForPassenger(self, visibleForPassenger):
        self.__isVisibleForPassenger = visibleForPassenger
        self.__updateView()

    @eventHandler
    def onStatePrepared(self, state):
        self.__invalidateState(state)

    @eventHandler
    def onStateTransition(self, _, newState):
        self.__invalidateState(newState)

    def _getViewUpdaters(self):
        return [VehicleMechanicPassengerUpdater(VehicleMechanicKeys.PILLBOX_SIEGE_MODE, self), VehicleMechanicStatesUpdater(VehicleMechanicKeys.PILLBOX_SIEGE_MODE, self)]

    def __invalidateState(self, status):
        self.__state = status.state
        self.__updateView()

    def __updateView(self):
        self._parentObj.as_setNetTypeS(self.__getPillboxSiegeNetType())
        self._parentObj.as_setNetVisibleS(self.__getNetVisibleMask())
        self._parentObj.as_setNetSeparatorVisibleS(self.__state == _SIEGE_STATE.DISABLED)

    def __getPillboxSiegeNetType(self):
        if not self.__isVisibleForPassenger:
            return NET_TYPE_OVERRIDE.DISABLED
        return NET_TYPE_OVERRIDE.PILLBOX_MODE if self.__state in (_SIEGE_STATE.ENABLED, _SIEGE_STATE.PILLBOX_ENABLED) else NET_TYPE_OVERRIDE.DISABLED

    def __getNetVisibleMask(self):
        return CROSSHAIR_CONSTANTS.VISIBLE_NET if self._isHideAmmo() else CROSSHAIR_CONSTANTS.VISIBLE_ALL


class ChargeableBurstPlugin(VehicleMechanicCrosshairPlugin, IMechanicStatesListenerLogic):

    def __init__(self, parentObj):
        super(ChargeableBurstPlugin, self).__init__(parentObj)
        self.__isBurstMode = False
        self.__charges = 0

    def start(self):
        super(ChargeableBurstPlugin, self).start()
        ammoCtrl = self.sessionProvider.shared.ammo
        if ammoCtrl is not None:
            ammoCtrl.onShellsUpdated += self.__onShellsUpdated
            ammoCtrl.onCurrentShellChanged += self.__onCurrentShellChanged
            ammoCtrl.onCurrentShellReset += self.__onCurrentShellReset
        return

    def stop(self):
        ammoCtrl = self.sessionProvider.shared.ammo
        if ammoCtrl is not None:
            ammoCtrl.onShellsUpdated -= self.__onShellsUpdated
            ammoCtrl.onCurrentShellChanged -= self.__onCurrentShellChanged
            ammoCtrl.onCurrentShellReset -= self.__onCurrentShellReset
        super(ChargeableBurstPlugin, self).stop()
        return

    @eventHandler
    def onStatePrepared(self, state):
        self.__invalidateState(state)

    @eventHandler
    def onStateObservation(self, state):
        if state.charges > self.__charges:
            self.parentObj.as_showPenetrationFxS()
        self.__charges = state.charges

    @eventHandler
    def onStateTransition(self, prevState, newState):
        self.__invalidateState(newState)

    def _clearParentState(self):
        self.parentObj.as_setChargeableBurstModeS(False)

    def _getViewUpdaters(self):
        return [VehicleMechanicStatesUpdater(VehicleMechanicKeys.CHARGEABLE_BURST, self)]

    def __onShellsUpdated(self, intCD, quantity, quantityInClip, result):
        self.__invalidateChargeableBurstMode()

    def __onCurrentShellChanged(self, intCD):
        self.__invalidateChargeableBurstMode()

    def __onCurrentShellReset(self):
        self.__invalidateChargeableBurstMode()

    def __invalidateState(self, state):
        self.__charges = state.charges
        self.__isBurstMode = state.isBurstActive
        self.__invalidateChargeableBurstMode()

    def __invalidateChargeableBurstMode(self):
        quantity, _ = self.sessionProvider.shared.ammo.getCurrentShells()
        self.parentObj.as_setChargeableBurstModeS(self.__isBurstMode and quantity)


class StationaryReloadingPlugin(VehicleMechanicCrosshairPlugin, IMechanicStatesListenerLogic):

    @eventHandler
    def onStateObservation(self, state):
        self.__update(state)

    def _clearParentState(self):
        self.parentObj.as_setIsInControllableReloadS(False)

    def _getViewUpdaters(self):
        return [VehicleMechanicStatesUpdater(VehicleMechanicKeys.STATIONARY_RELOAD, self)]

    def __update(self, state):
        self.parentObj.as_setIsInControllableReloadS(state.state != STATIONARY_RELOAD_STATE.IDLE)


class TemperatureHeatingZonesPlugin(VehicleMechanicCrosshairPlugin, IMechanicStatesListenerLogic):

    @eventHandler
    def onStatePrepared(self, state):
        self.__invalidateState(state)

    @eventHandler
    def onStateTransition(self, _, newState):
        self.__invalidateState(newState)

    def _clearParentState(self):
        self.parentObj.as_setDispersionCircleThicknessS(isBold=False)

    def _getViewUpdaters(self):
        return [VehicleMechanicStatesUpdater(VehicleMechanicKeys.HEATING_ZONES_GUN, self)]

    def __invalidateState(self, state):
        self.parentObj.as_setDispersionCircleThicknessS(isBold=state.isComfortZone)


class LowChargeShotPlugin(VehicleMechanicCrosshairPlugin, IMechanicStatesListenerLogic):

    @eventHandler
    def onStatePrepared(self, state):
        self.__invalidateState(state)
        self.parentObj.as_setReloadingCounterShownS(False)

    @eventHandler
    def onStateObservation(self, state):
        self.__invalidateState(state)

    @eventHandler
    def onStateTick(self, state):
        if BattleReplay.g_replayCtrl.isPlaying:
            self.parentObj.as_setLowChargeTimeLeftS(state.calculateTimeLeft(), state.reloadingState, True)

    def _getViewUpdaters(self):
        return [VehicleMechanicStatesUpdater(VehicleMechanicKeys.LOW_CHARGE_SHOT, self)]

    def _clearParentState(self):
        self.parentObj.as_setReloadingCounterShownS(True)

    def __invalidateState(self, state):
        self.parentObj.as_setLowChargeInitialTimeS(state.baseTime, state.lowChargeTime, state.almostFinishedTime, state.reloadTimeCoefficient)
        if not BattleReplay.g_replayCtrl.isPlaying:
            if state.reloadingState in (LowChargeShotReloadingState.EMPTY, LowChargeShotReloadingState.FULL_CHARGE):
                timeLeft = state.timeLeft
            else:
                timeLeft = state.calculateTimeLeft()
            self.parentObj.as_setLowChargeTimeLeftS(timeLeft, state.reloadingState, False)


class PropellantGunPlugin(VehicleMechanicCrosshairPlugin, IMechanicPassengerView, IMechanicStatesListenerLogic):

    def __init__(self, parentObj):
        super(PropellantGunPlugin, self).__init__(parentObj)
        self.__isVisibleForPassenger = False
        self.__isUsableShell = False
        self.__shellDamage = 0.0

    def setVisibleForPassenger(self, visibleForPassenger):
        self.__isVisibleForPassenger = visibleForPassenger
        self.__updateView()

    @eventHandler
    def onStatePrepared(self, state):
        self.__invalidateState(state)

    @eventHandler
    def onStateObservation(self, state):
        self.__invalidateState(state)

    def onCurrentShellDamageChanged(self, newDamage):
        self.__shellDamage = newDamage
        self.__updateView()

    def _clearParentState(self):
        self.parentObj.as_setAlternateZoomPositionS(False)

    def _getViewUpdaters(self):
        return [VehicleMechanicPassengerUpdater(VehicleMechanicKeys.PROPELLANT_GUN, self), VehicleMechanicStatesUpdater(VehicleMechanicKeys.PROPELLANT_GUN, self), CurrentShellDamageUpdater(self)]

    def __invalidateState(self, state):
        self.__isUsableShell = state.isUsableShell
        self.__updateView()

    def __updateView(self):
        self.parentObj.as_setAlternateZoomPositionS(self.__isVisibleForPassenger and self.__isUsableShell and self.__shellDamage > 0)


class AuxiliaryRocketLauncherPlugin(VehicleMechanicCrosshairPlugin, IMechanicStatesListenerLogic):

    def __init__(self, parentObj):
        super(AuxiliaryRocketLauncherPlugin, self).__init__(parentObj)
        self.__isInAimingMode = False

    @eventHandler
    def onStatePrepared(self, state):
        self.__updateAimingMode(state.isInAimingMode, True)

    @eventHandler
    def onStateTransition(self, _, newState):
        self.__updateAimingMode(newState.isInAimingMode)

    def _getViewUpdaters(self):
        return [VehicleMechanicStatesUpdater(VehicleMechanicKeys.AUXILIARY_ROCKET_LAUNCHER, self)]

    def _clearParentState(self):
        self.__updateAimingMode(False)

    def __updateAimingMode(self, isInAimingMode, force=False):
        if self.__isInAimingMode == isInAimingMode and not force:
            return
        self.__isInAimingMode = isInAimingMode
        netType = NET_TYPE_OVERRIDE.AUXILIARY_ROCKET_LAUNCHER if isInAimingMode else NET_TYPE_OVERRIDE.DISABLED
        self.parentObj.as_setAuxiliaryRocketLauncherActiveS(isInAimingMode)
        self.parentObj.as_setNetTypeS(netType)
        self.parentObj.as_setReloadingCounterShownS(not isInAimingMode)


class ShellCalibrationPlugin(VehicleMechanicCrosshairPlugin, IMechanicStatesListenerLogic):

    @eventHandler
    def onStatePrepared(self, state):
        self.__invalidateState(state)

    @eventHandler
    def onStateTransition(self, prevState, newState):
        self.__invalidateState(newState)

    def _clearParentState(self):
        self.parentObj.as_setShellCalibrationStateS(0)

    def _getViewUpdaters(self):
        return [VehicleMechanicStatesUpdater(VehicleMechanicKeys.SHELL_CALIBRATION, self)]

    def __invalidateState(self, state):
        self.parentObj.as_setShellCalibrationStateS(state.status)


class AutoreloaderSurgePlugin(VehicleMechanicCrosshairPlugin, IMechanicStatesListenerLogic):

    def __init__(self, parentObj):
        super(AutoreloaderSurgePlugin, self).__init__(parentObj)
        self.__isActive = False

    @eventHandler
    def onStatePrepared(self, state):
        self.__update(state)

    @eventHandler
    def onStateObservation(self, state):
        self.__update(state)

    @eventHandler
    def onStateTick(self, state):
        self.__update(state)

    def _clearParentState(self):
        self.__isActive = False
        self.parentObj.as_setAutoreloaderSurgeStateS(False)

    def _getViewUpdaters(self):
        return [VehicleMechanicStatesUpdater(VehicleMechanicKeys.AUTORELOADER_SURGE, self)]

    def __update(self, state):
        isActive = state.state == AUTORELOADER_SURGE_STATE.IN_USE
        if self.__isActive != isActive:
            self.__isActive = isActive
            self.parentObj.as_setAutoreloaderSurgeStateS(isActive)


class VehicleMechanicsPlugin(PluginsCollection, IVehicleTrackedMechanicsView):
    _VEHICLE_MECHANIC_PLUGINS_MAP = {VehicleMechanicKeys.ACCURACY_STACKS: AccuracyStacksPlugin,
     VehicleMechanicKeys.AUTORELOADER_SURGE: AutoreloaderSurgePlugin,
     VehicleMechanicKeys.AUXILIARY_ROCKET_LAUNCHER: AuxiliaryRocketLauncherPlugin,
     VehicleMechanicKeys.BATTLE_FURY: BattleFuryPlugin,
     VehicleMechanicKeys.CHARGE_SHOT: ChargePlugin,
     VehicleMechanicKeys.CHARGEABLE_BURST: ChargeableBurstPlugin,
     VehicleMechanicKeys.DUAL_ACCURACY: DualAccuracyGunPlugin,
     VehicleMechanicKeys.HEATING_ZONES_GUN: TemperatureHeatingZonesPlugin,
     VehicleMechanicKeys.LOW_CHARGE_SHOT: LowChargeShotPlugin,
     VehicleMechanicKeys.OVERHEAT_STACKS: OverheatStacksPlugin,
     VehicleMechanicKeys.PILLBOX_SIEGE_MODE: ReticlePillboxPlugin,
     VehicleMechanicKeys.PROPELLANT_GUN: PropellantGunPlugin,
     VehicleMechanicKeys.SHELL_CALIBRATION: ShellCalibrationPlugin,
     VehicleMechanicKeys.STANCE_DANCE: StanceDancePlugin,
     VehicleMechanicKeys.STATIONARY_RELOAD: StationaryReloadingPlugin,
     VehicleMechanicKeys.TWIN_GUN: TwinGunPlugin}
    __sessionProvider = dependency.descriptor(IBattleSessionProvider)

    def __init__(self, parentObj):
        super(VehicleMechanicsPlugin, self).__init__(parentObj)
        self.__updatersCollection = ViewUpdatersCollection()
        self.__trackedMechanics = set()

    def start(self):
        super(VehicleMechanicsPlugin, self).start()
        self.__updatersCollection.initialize([VehicleTrackedMechanicsUpdater(self)])

    def stop(self):
        self.__updatersCollection.finalize()
        self.__removeTrackedMechanics(self.__trackedMechanics)
        self.__trackedMechanics.clear()
        super(VehicleMechanicsPlugin, self).stop()

    def fini(self):
        self.__updatersCollection.destroy()
        super(VehicleMechanicsPlugin, self).fini()

    def _isPluginEnabled(self, mechanic):
        return not self.__sessionProvider.arenaVisitor.extra.isGfHudMechanicEnabled(mechanic)

    @eventHandler
    def onTrackedMechanicsUpdate(self, mechanics):
        newMechanics = set(mechanics)
        self.__removeTrackedMechanics(self.__trackedMechanics - newMechanics)
        self.__addTrackedMechanics(newMechanics - self.__trackedMechanics)
        self.__trackedMechanics = newMechanics

    def __addTrackedMechanics(self, mechanics):
        plugins = {mechanic.uniqueName:self._VEHICLE_MECHANIC_PLUGINS_MAP[mechanic] for mechanic in mechanics if mechanic in self._VEHICLE_MECHANIC_PLUGINS_MAP and self._isPluginEnabled(mechanic)}
        if plugins:
            self.addPlugins(plugins, autoStart=True)

    def __removeTrackedMechanics(self, mechanics):
        self.removePlugins(*[ mechanic.uniqueName for mechanic in mechanics ])
