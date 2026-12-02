# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client_common/ClientArena.py
from __future__ import absolute_import, division
import logging
import zlib
import weakref
from collections import namedtuple, defaultdict
from future.moves import pickle
from future.utils import viewitems, viewvalues
from typing import Dict
import ArenaType
import BigWorld
import Event
import Math
import arena_component_system.client_arena_component_assembler as assembler
from arena_bonus_type_caps import ARENA_BONUS_TYPE_CAPS as BONUS_CAPS
from battle_modifiers_common import BattleModifiers, EXT_DATA_MODIFIERS_KEY
from constants import ARENA_PERIOD, ARENA_UPDATE, ATTACK_REASON
from helpers.bots import preprocessBotName
from items import vehicles
from PlayerEvents import g_playerEvents
from post_progression_common import EXT_DATA_PROGRESSION_KEY, EXT_DATA_SLOT_KEY
from visual_script.misc import ASPECT
from visual_script.multi_plan_provider import makeMultiPlanProvider, CallableProviderType
from arena_vscript_config import config as arenaVScriptsConfig
from wg_async import wg_async, wg_await, AsyncEvent, AsyncScope, BrokenPromiseError
_logger = logging.getLogger(__name__)
TeamBaseProvider = namedtuple('TeamBaseProvider', ('points', 'invadersCnt', 'capturingStopped'))

class _ArenaVehiclesAwaiter(AsyncEvent):

    def __init__(self, scope, arena, vehIDs):
        state = not vehIDs or all((v in arena.vehicles for v in vehIDs))
        super(_ArenaVehiclesAwaiter, self).__init__(state, scope)
        self._ids = set(vehIDs)
        self._arenaRef = weakref.ref(arena)
        if not state:
            arena.onNewVehicleListReceived += self._onNewVehicleListReceived
            arena.onVehicleAdded += self._onVehicleAdded

    def destroy(self):
        super(_ArenaVehiclesAwaiter, self).destroy()
        self._unsubscribe()

    def set(self):
        super(_ArenaVehiclesAwaiter, self).set()
        self._unsubscribe()

    def _unsubscribe(self):
        arena = self._arenaRef()
        if arena:
            arena.onNewVehicleListReceived -= self._onNewVehicleListReceived
            arena.onVehicleAdded -= self._onVehicleAdded

    def _onNewVehicleListReceived(self):
        if self.is_set():
            return
        arena = self._arenaRef()
        if arena:
            for vID in arena.vehicles:
                self._onVehicleAdded(vID)
                if self.is_set():
                    return

    def _onVehicleAdded(self, vehID):
        if self.is_set():
            return
        self._ids.discard(vehID)
        if not self._ids:
            self.set()


class ClientArena(object):
    __onUpdate = {ARENA_UPDATE.SETTINGS: '_ClientArena__onArenaSettingsUpdate',
     ARENA_UPDATE.PERIOD: '_ClientArena__onPeriodInfoUpdate',
     ARENA_UPDATE.BASE_POINTS: '_ClientArena__onBasePointsUpdate',
     ARENA_UPDATE.BASE_CAPTURED: '_ClientArena__onBaseCaptured',
     ARENA_UPDATE.COMBAT_EQUIPMENT_USED: '_ClientArena__onCombatEquipmentUsed',
     ARENA_UPDATE.FLAG_TEAMS: '_ClientArena__onFlagTeamsReceived',
     ARENA_UPDATE.FLAG_STATE_CHANGED: '_ClientArena__onFlagStateChanged',
     ARENA_UPDATE.INTERACTIVE_STATS: '_ClientArena__onInteractiveStats',
     ARENA_UPDATE.RESOURCE_POINT_STATE_CHANGED: '_ClientArena__onResourcePointStateChanged',
     ARENA_UPDATE.OWN_VEHICLE_INSIDE_RP: '_ClientArena__onOwnVehicleInsideRP',
     ARENA_UPDATE.OWN_VEHICLE_LOCKED_FOR_RP: '_ClientArena__onOwnVehicleLockedForRP',
     ARENA_UPDATE.VIEW_POINTS: '_ClientArena__onViewPoints',
     ARENA_UPDATE.RADAR_INFO_RECEIVED: '_ClientArena__onRadarInfoReceived'}
    DEFAULT_ARENA_WORLD_ID = -1
    VEHICLES_AWAIT_TIMEOUT = 5.0
    NONE_POSITION = (-32768, -32768)

    def __init__(self, arenaUniqueID, arenaTypeID, arenaBonusType, arenaGuiType, arenaExtraData, spaceID, avatar):
        self.__vehicles = {}
        self.__positions = {}
        self.__statistics = {}
        self.__teamBasesData = defaultdict(dict)
        self.__periodInfo = (ARENA_PERIOD.WAITING,
         0,
         0,
         None)
        self.__viewPoints = []
        self.__isFogOfWarEnabled = False
        self.__hasFogOfWarHiddenVehicles = False
        self.__arenaInfo = None
        self.__arenaObserverInfo = None
        self.__teamInfo = None
        self.__settings = {}
        self.__eventManager = Event.EventManager()
        em = self.__eventManager
        self.onArenaSettingsReceived = Event.SafeEvent(em)
        self.onNewVehicleListReceived = Event.SafeEvent(em)
        self.onVehicleAdded = Event.SafeEvent(em)
        self.onVehicleUpdated = Event.SafeEvent(em)
        self.onPositionsUpdated = Event.SafeEvent(em)
        self.onPeriodChange = Event.SafeEvent(em)
        self.onNewStatisticsReceived = Event.SafeEvent(em)
        self.onVehicleStatisticsUpdate = Event.SafeEvent(em)
        self.onVehicleKilled = Event.SafeEvent(em)
        self.onVehicleHealthChanged = Event.SafeEvent(em)
        self.onVehicleShot = Event.SafeEvent(em)
        self.onVehicleHit = Event.SafeEvent(em)
        self.onVehicleRecovered = Event.SafeEvent(em)
        self.onAvatarReady = Event.SafeEvent(em)
        self.onTeamBasePointsUpdate = Event.SafeEvent(em)
        self.onTeamBasePointsUpdateAlt = Event.SafeEvent(em)
        self.onTeamBaseCaptured = Event.SafeEvent(em)
        self.onTeamKiller = Event.SafeEvent(em)
        self.onCombatEquipmentUsed = Event.SafeEvent(em)
        self.onInteractiveStats = Event.SafeEvent(em)
        self.onGameModeSpecificStats = Event.SafeEvent(em)
        self.onViewPoints = Event.SafeEvent(em)
        self.onFogOfWarEnabled = Event.SafeEvent(em)
        self.onFogOfWarHiddenVehiclesSet = Event.SafeEvent(em)
        self.onTeamHealthPercentUpdate = Event.SafeEvent(em)
        self.onChatCommandTargetUpdate = Event.SafeEvent(em)
        self.onChatCommandTriggered = Event.SafeEvent(em)
        self.onUpdatePriorityChatCommand = Event.SafeEvent(em)
        self.onRadarInfoReceived = Event.SafeEvent(em)
        self.onTeamInfoRegistered = Event.SafeEvent(em)
        self.onTeamInfoUnregistered = Event.SafeEvent(em)
        self.onDynamicComponentCreatedOnVehicle = Event.Event(em)
        self.onDynamicComponentDestroyedOnVehicle = Event.Event(em)
        self.arenaUniqueID = arenaUniqueID
        self._vsePlans = makeMultiPlanProvider(ASPECT.CLIENT, CallableProviderType.ARENA, arenaBonusType)
        self.arenaType = ArenaType.g_cache.get(arenaTypeID, None)
        self.bonusType = arenaBonusType
        self.guiType = arenaGuiType
        self.extraData = arenaExtraData or {}
        self.battleModifiers = BattleModifiers(self.extraData.get('battleModifiersDescr', ()))
        self.bonusCapsOverrides = self.extraData.get('bonusCapsOverrides')
        self.__arenaBBCollider = None
        self.__spaceBBCollider = None
        self.componentSystem = assembler.createComponentSystem(self, self.bonusType, self.arenaType)
        self._awaitVehiclesScope = AsyncScope()
        self.__avatar = avatar
        return

    settings = property(lambda self: self.__settings)
    vehicles = property(lambda self: self.__vehicles)
    positions = property(lambda self: self.__positions)
    statistics = property(lambda self: self.__statistics)
    period = property(lambda self: self.__periodInfo[0])
    periodEndTime = property(lambda self: self.__periodInfo[1])
    periodLength = property(lambda self: self.__periodInfo[2])
    periodAdditionalInfo = property(lambda self: self.__periodInfo[3])
    viewPoints = property(lambda self: self.__viewPoints)
    isFogOfWarEnabled = property(lambda self: self.__isFogOfWarEnabled)
    hasFogOfWarHiddenVehicles = property(lambda self: self.__hasFogOfWarHiddenVehicles)
    hasObservers = property(lambda self: any(('observer' in v['vehicleType'].type.tags for v in viewvalues(self.__vehicles) if v['vehicleType'] is not None)) or self.hasBonusCap(BONUS_CAPS.SERVER_REPLAY))
    teamBasesData = property(lambda self: self.__teamBasesData)
    arenaInfo = property(lambda self: self.__arenaInfo)
    arenaObserverInfo = property(lambda self: self.__arenaObserverInfo)
    teamInfo = property(lambda self: self.__teamInfo)

    def destroy(self):
        self.__eventManager.clear()
        self.battleModifiers = None
        self.bonusCapsOverrides = None
        assembler.destroyComponentSystem(self.componentSystem)
        self._vsePlans.destroy()
        self._vsePlans = None
        self._awaitVehiclesScope.destroy()
        self._awaitVehiclesScope = None
        return

    def update(self, updateType, argStr):
        delegateName = self.__onUpdate.get(updateType, None)
        if delegateName is not None:
            getattr(self, delegateName)(argStr)
        self.componentSystem.update(updateType, argStr)
        return

    def updateTeamHealthPercent(self, percents):
        self.onTeamHealthPercentUpdate(percents)

    def collideWithArenaBB(self, start, end):
        return None if self.__arenaBBCollider is None and not self.__setupBBColliders() else self.__arenaBBCollider.collide(start, end)

    def getArenaBB(self):
        return (None, None) if self.__arenaBBCollider is None and not self.__setupBBColliders() else (self.__arenaBBCollider.getMinBounds(), self.__arenaBBCollider.getMaxBounds())

    def getClosestPointOnArenaBB(self, point):
        return None if self.__arenaBBCollider is None and not self.__setupBBColliders() else self.__arenaBBCollider.getClosestPointOnBB(point)

    def collideWithSpaceBB(self, start, end):
        return (None, None) if self.__spaceBBCollider is None and not self.__setupBBColliders() else self.__spaceBBCollider.collide(start, end)

    def getSpaceBB(self):
        return (None, None) if self.__spaceBBCollider is None and not self.__setupBBColliders() else (self.__spaceBBCollider.getMinBounds(), self.__spaceBBCollider.getMaxBounds())

    def isPointInsideArenaBB(self, point):
        return None if self.__arenaBBCollider is None and not self.__setupBBColliders() else self.__arenaBBCollider.isPointInsideBB(point)

    def registerArenaInfo(self, arenaInfo):
        self.__arenaInfo = arenaInfo

    def unregisterArenaInfo(self, arenaInfo):
        self.__arenaInfo = None
        return

    def registerArenaObserverInfo(self, arenaObserverInfo):
        self.__arenaObserverInfo = arenaObserverInfo

    def unregisterArenaObserverInfo(self, arenaObserverInfo):
        self.__arenaObserverInfo = None
        return

    def registerTeamInfo(self, teamInfo):
        if self.__teamInfo is not None:
            self.onTeamInfoUnregistered(self.__teamInfo)
        self.__teamInfo = teamInfo
        self.onTeamInfoRegistered(teamInfo)
        return

    def unregisterTeamInfo(self, teamInfo):
        if self.__teamInfo is not teamInfo:
            return
        else:
            self.__teamInfo = None
            self.onTeamInfoUnregistered(teamInfo)
            return

    def hasBonusCap(self, bonusCap):
        return BONUS_CAPS.checkAny(self.bonusType, bonusCap, specificOverrides=self.bonusCapsOverrides)

    @property
    def isAvatarReady(self):
        return self.__avatar.userSeesWorld()

    def __setupBBColliders(self):
        if BigWorld.wg_getSpaceBounds().length == 0.0:
            return False
        arenaBB = self.arenaType.boundingBox
        spaceBB = self.arenaType.spaceBoundingBox
        self.__arenaBBCollider = _BBCollider(arenaBB, (-500.0, 500.0))
        self.__spaceBBCollider = _BBCollider(spaceBB, (-500.0, 500.0))
        return True

    def __onArenaSettingsUpdate(self, argStr):
        arenaSettings = pickle.loads(argStr)
        _logger.debug('__onArenaSettingsUpdate %s', arenaSettings)
        self.__settings = arenaSettings
        self.onArenaSettingsReceived()

    def __onPeriodInfoUpdate(self, argStr):
        self.__periodInfo = pickle.loads(zlib.decompress(argStr))
        self.onPeriodChange(*self.__periodInfo)
        g_playerEvents.onArenaPeriodChange(*self.__periodInfo)

    def __onViewPoints(self, argStr):
        self.__viewPoints = pickle.loads(zlib.decompress(argStr))
        _logger.debug('__onViewPoints %s', self.__viewPoints)
        self.onViewPoints(self.__viewPoints)

    def __onRadarInfoReceived(self, argStr):
        status = pickle.loads(argStr)
        self.onRadarInfoReceived(status)

    def __getArenaPlans(self):
        arenaPlans = list(self.arenaType.visualScript[ASPECT.CLIENT])
        arenaPlans.extend(self.battleModifiers.getVsePlansByAspect(ASPECT.CLIENT))
        vscriptsConfig = arenaVScriptsConfig.getInstance()
        if vscriptsConfig:
            arenaPlans.extend(vscriptsConfig.getPlansForLoader(ASPECT.CLIENT, self.bonusType, self.arenaType.gameplayName))
        return arenaPlans

    def startVsePlans(self):
        if self.arenaType is not None and self._vsePlans is not None:
            self._vsePlans.load(self.__getArenaPlans())
            self._vsePlans.start()
        return

    def __onBasePointsUpdate(self, argStr):
        team, baseID, points, timeLeft, invadersCnt, capturingStopped = pickle.loads(argStr)
        self.onTeamBasePointsUpdate(team, baseID, points, timeLeft, invadersCnt, capturingStopped)
        teamBases = self.__teamBasesData[team]
        lastData = teamBases.get(baseID, TeamBaseProvider(0, 0, False))
        teamBases[baseID] = currData = TeamBaseProvider(points, invadersCnt, capturingStopped)
        self.onTeamBasePointsUpdateAlt(team, baseID, lastData, currData)

    def __onBaseCaptured(self, argStr):
        team, baseID = pickle.loads(argStr)
        self.onTeamBaseCaptured(team, baseID)

    def __onCombatEquipmentUsed(self, argStr):
        shooterID, equipmentID = pickle.loads(argStr)
        self.onCombatEquipmentUsed(shooterID, equipmentID)

    def __onFlagTeamsReceived(self, argStr):
        pass

    def __onFlagStateChanged(self, argStr):
        pass

    def __onResourcePointStateChanged(self, argStr):
        pass

    def __onOwnVehicleInsideRP(self, argStr):
        pass

    def __onOwnVehicleLockedForRP(self, argStr):
        pass

    def __onInteractiveStats(self, argStr):
        stats = pickle.loads(zlib.decompress(argStr))
        _logger.debug('__onInteractiveStats %s', stats)
        self.onInteractiveStats(stats)

    def runVsePlan(self, planName, params, key='', context=None):
        if self._vsePlans is not None:
            self._vsePlans.startPlan(planName, params, key, context)
        return

    def stopVsePlan(self, planName, key=''):
        if self._vsePlans is not None:
            self._vsePlans.stopPlan(planName, key)
        return

    def getVseContextInstance(self, contextName):
        pass

    def __preprocessVehicleInfo(self, vehID, info):
        if 'avatarSessionID' in info and not info['avatarSessionID']:
            info['name'] = preprocessBotName(info['name'], self.bonusType)
        if 'compDescr' in info:
            info['vehicleType'] = self.getVehicleType(self.__vehicles.get(vehID, info), info.pop('compDescr'))
        if 'personalMissionIDs' in info:
            info['personalMissionIDs'] = list(info['personalMissionIDs'])
        if 'vehPostProgression' in info:
            info['vehPostProgression'] = list(info['vehPostProgression'])
        if 'deathInfo' in info:
            info['deathInfo'] = dict(info['deathInfo']) if info['deathInfo'] is not None else None
        if 'name' in info:
            info['name'] = info['name'] if info['name'] is not None else ''
        if 'fakeName' in info:
            info['fakeName'] = info['fakeName'] if info['fakeName'] is not None else ''
        if 'position' in info:
            info['position'] = info['position']
        return info

    def getVehicleType(self, vehInfo, compDescr):
        extVehicleTypeData = {EXT_DATA_PROGRESSION_KEY: vehInfo['vehPostProgression'],
         EXT_DATA_SLOT_KEY: vehInfo['customRoleSlotTypeId'],
         EXT_DATA_MODIFIERS_KEY: self.battleModifiers}
        return None if not compDescr else vehicles.VehicleDescr(compactDescr=compDescr, extData=extVehicleTypeData)

    def updateVehicleInfo(self, vehID, vehInfo):
        newVehInfo = self.__preprocessVehicleInfo(vehID, vehInfo)
        sharedKeys = set(vehInfo.keys()) & set(self.__vehicles[vehID])
        self.__vehicles[vehID].update({key:newVehInfo[key] for key in sharedKeys})

    def updateVehiclesList(self, vehInfoList):
        self.vehicles.clear()
        for vehInfo in vehInfoList:
            self.addVehInfo(vehInfo, False)

        _logger.info('updateVehiclesList %s', [ vInfo['vehicleID'] for vInfo in vehInfoList ])
        self.onNewStatisticsReceived()
        self.onNewVehicleListReceived()

    def addVehInfo(self, vehInfo, notify=True):
        vehInfo = dict(vehInfo)
        vehID = vehInfo.pop('vehicleID')
        self.__vehicles[vehID] = self.__preprocessVehicleInfo(vehID, vehInfo)
        self.__statistics[vehID] = {'frags': vehInfo['frags'],
         'tkills': vehInfo['tkills']}
        if notify:
            _logger.info('addVehInfo %s', vehID)
            self.onVehicleAdded(vehID)
        self.onVehicleStatisticsUpdate(vehID)

    def updateVehiclesFrags(self, vehicleID, fragsCount):
        if vehicleID not in self.__statistics:
            return
        self.__statistics[vehicleID] = {'frags': fragsCount}
        self.onVehicleStatisticsUpdate(vehicleID)

    def updateVehiclesTkills(self, vehicleID, tkillsCount):
        if vehicleID not in self.__statistics:
            return
        self.__statistics[vehicleID] = {'tkills': tkillsCount}
        self.onVehicleStatisticsUpdate(vehicleID)

    def updateFogOfWar(self, fogOfWar):
        self.__isFogOfWarEnabled = bool(fogOfWar & 1)
        self.onFogOfWarEnabled(self.__isFogOfWarEnabled)
        self.__hasFogOfWarHiddenVehicles = bool(fogOfWar & 2)
        self.onFogOfWarHiddenVehiclesSet(self.__hasFogOfWarHiddenVehicles)

    def invalidateVehiclesPosition(self):
        for vehID, vehInfo in viewitems(self.__vehicles):
            self.__setVehiclePosition(vehID, vehInfo['position'])

        self.onPositionsUpdated()

    def updateVehiclesPosition(self, vehID, position):
        if not self.isAvatarReady:
            return
        self.__setVehiclePosition(vehID, position)
        self.onPositionsUpdated()

    def __setVehiclePosition(self, vehID, position):
        if position != self.NONE_POSITION:
            self.__positions[vehID] = (position[0], 0, position[1])
        else:
            self.__positions.pop(vehID, None)
        return

    def updateVehicleIsAlive(self, vehID, compDescr, isPlayerVehicle):
        vehInfo = self.__vehicles[vehID]
        if vehInfo['isAlive']:
            self.onVehicleUpdated(vehID)
            return
        if compDescr and 'observer' in vehicles.VehicleDescr(compactDescr=compDescr).type.tags:
            return
        deathInfo = vehInfo['deathInfo']
        reasonID = deathInfo['reasonID']
        self.onVehicleKilled(deathInfo['victimID'], deathInfo['killerID'], deathInfo['equipmentID'], reasonID, deathInfo['numVehiclesAffected'])
        if reasonID == ATTACK_REASON.getIndex(ATTACK_REASON.RECOVERY) and not isPlayerVehicle:
            self.onVehicleRecovered(vehID)

    def updateVehicleIsTeamKiller(self, vehID):
        vehInfo = self.__vehicles[vehID]
        self.onTeamKiller(vehID, vehInfo['isTeamKiller'])

    def updateVehicleIsAvatarReady(self, vehID):
        self.onAvatarReady(vehID)

    @wg_async
    def updateGameModeSpecificStats(self, isStatic, stats):
        yield self.awaitVehiclesAdded(stats.keys())
        self.onGameModeSpecificStats(isStatic, stats)

    @wg_async
    def awaitVehiclesAdded(self, vehIDs, timeout=None):
        try:
            yield wg_await(_ArenaVehiclesAwaiter(self._awaitVehiclesScope, self, vehIDs).wait(), timeout or self.VEHICLES_AWAIT_TIMEOUT)
        except BrokenPromiseError:
            pass


def _convertToList(vec4):
    return ((vec4.x, vec4.y), (vec4.z, vec4.w))


class CollisionResult(object):
    INSIDE = 0
    INTERSECTION = 1
    OUTSIDE = 2


class _BBCollider(object):

    def __init__(self, bb, heightLimits):
        self.__min = Math.Vector3(bb[0][0], heightLimits[0], bb[0][1])
        self.__max = Math.Vector3(bb[1][0], heightLimits[1], bb[1][1])
        self.__center = Math.Vector3((self.__min + self.__max) * 0.5)
        self.__planes = []
        self.__planes.append(Plane(Math.Vector3(0.0, 0.0, 1.0), self.__min.z))
        self.__planes.append(Plane(Math.Vector3(0.0, 0.0, -1.0), -self.__max.z))
        self.__planes.append(Plane(Math.Vector3(1.0, 0.0, 0.0), self.__min.x))
        self.__planes.append(Plane(Math.Vector3(-1.0, 0.0, 0.0), -self.__max.x))
        self.__planes.append(Plane(Math.Vector3(0.0, 1.0, 0.0), self.__min.y))
        self.__planes.append(Plane(Math.Vector3(0.0, -1.0, 0.0), -self.__max.y))

    def getMinBounds(self):
        return Math.Vector3(self.__min)

    def getMaxBounds(self):
        return Math.Vector3(self.__max)

    def isPointInsideBB(self, point3D):
        return self.__min.x <= point3D[0] <= self.__max.x and self.__min.y <= point3D[1] <= self.__max.y and self.__min.z <= point3D[2] <= self.__max.z

    def getClosestPointOnBB(self, point):
        return self._findClosestPointInside(point) if self.isPointInsideBB(point) else self._findClosestPointOutside(point)

    def _findClosestPointInside(self, point):
        nearestX = self.__min.x if point.x < self.__center.x else self.__max.x
        nearestY = self.__min.y if point.y < self.__center.y else self.__max.y
        nearestZ = self.__min.z if point.z < self.__center.z else self.__max.z
        offsetX = abs(nearestX - point.x)
        offsetY = abs(nearestY - point.y)
        offsetZ = abs(nearestZ - point.z)
        if offsetX <= offsetY and offsetX <= offsetZ:
            return Math.Vector3(nearestX, point.y, point.z)
        return Math.Vector3(point.x, nearestY, point.z) if offsetY <= offsetX and offsetY <= offsetZ else Math.Vector3(point.x, point.y, nearestZ)

    def _findClosestPointOutside(self, point):
        return Math.Vector3(self.__max.x if point.x > self.__max.x else (self.__min.x if point.x < self.__min.x else point.x), self.__max.y if point.y > self.__max.y else (self.__min.y if point.y < self.__min.y else point.y), self.__max.z if point.z > self.__max.z else (self.__min.z if point.z < self.__min.z else point.z))

    def collide(self, start, end):
        startIsInside = self.isPointInsideBB(start)
        endIsInside = self.isPointInsideBB(end)
        if startIsInside == endIsInside:
            return (CollisionResult.INSIDE if startIsInside else CollisionResult.OUTSIDE, None)
        else:
            finalPoint = None
            dist = 0
            for plane in self.__planes:
                intersecPoint = plane.intersectSegment(start, end)
                if intersecPoint:
                    tmpDist = (intersecPoint - start).length
                    if tmpDist < dist or dist == 0:
                        dist = tmpDist
                        finalPoint = intersecPoint

            return (CollisionResult.INTERSECTION, finalPoint)


class Plane(object):

    def __init__(self, n, d):
        self.n = n
        self.d = d

    def intersectSegment(self, a, b):
        ab = b - a
        normalDotDir = self.n.dot(ab)
        if normalDotDir == 0:
            return None
        else:
            t = (self.d - self.n.dot(a)) / normalDotDir
            return a + ab.scale(t) if 0.0 <= t <= 1.0 else None

    def testPoint(self, point):
        return self.n.dot(point) - self.d >= 0.0
