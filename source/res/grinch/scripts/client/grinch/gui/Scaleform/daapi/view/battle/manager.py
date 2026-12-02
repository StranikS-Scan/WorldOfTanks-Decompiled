# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/gui/Scaleform/daapi/view/battle/manager.py
from __future__ import absolute_import
from grinch.cgf.presents import getScoreComponent
from grinch.gui.shared.events import TurretDeployEvent, AbilityEvent, RageAbilityEvent
from grinch.gui.Scaleform.daapi.view.battle.grinch_hud import getMasterVehicleInfo
from grinch_common.shared_helpers import splitVehiclePresentPoints
from gui.Scaleform.daapi.view.battle.shared.markers2d import MarkersManager
from gui.Scaleform.daapi.view.battle.shared.markers2d.settings import CommonMarkerType
from gui.Scaleform.daapi.view.battle.shared.markers2d.vehicle_plugins import RespawnableVehicleMarkerPlugin
from gui.battle_control.battle_constants import PLAYER_GUI_PROPS
from gui.impl import backport
from gui.impl.gen import R
from gui.shared import g_eventBus, EVENT_BUS_SCOPE
VEHICLE_MARKER = 'GrinchVehicleMarkerUI'
_OWNED_BOT_NAME_FORMAT = u'{0} ({1})'

class GrinchMarkersManager(MarkersManager):
    MARKERS_MANAGER_SWF = 'grinch|grinchBattleVehicleMarkersApp.swf'

    def _setupPlugins(self, arenaVisitor):
        setup = super(GrinchMarkersManager, self)._setupPlugins(arenaVisitor)
        setup['vehicles'] = GrinchVehicleMarkerPlugin
        return setup


class GrinchVehicleMarkerPlugin(RespawnableVehicleMarkerPlugin):

    def start(self):
        super(GrinchVehicleMarkerPlugin, self).start()
        scoreCmp = getScoreComponent()
        if scoreCmp:
            scoreCmp.onVehiclePointsUpdated += self._onVehiclePointsUpdated
        g_eventBus.addListener(TurretDeployEvent.TURRET_DEPLOY_TIME_CHANGED, self._onTurretDeployUpdated, EVENT_BUS_SCOPE.BATTLE)
        g_eventBus.addListener(AbilityEvent.SONAR_MARK, self._onCrosshairShow, EVENT_BUS_SCOPE.BATTLE)
        g_eventBus.addListener(AbilityEvent.DART_STUN_MARK, self._onDartStunShow, EVENT_BUS_SCOPE.BATTLE)
        g_eventBus.addListener(RageAbilityEvent.VEHICLE_STATUS_CHANGED, self.__onRageVehicleStatusUpdate, EVENT_BUS_SCOPE.BATTLE)

    def stop(self):
        super(GrinchVehicleMarkerPlugin, self).stop()
        g_eventBus.removeListener(TurretDeployEvent.TURRET_DEPLOY_TIME_CHANGED, self._onTurretDeployUpdated, EVENT_BUS_SCOPE.BATTLE)
        g_eventBus.removeListener(AbilityEvent.SONAR_MARK, self._onCrosshairShow, EVENT_BUS_SCOPE.BATTLE)
        g_eventBus.removeListener(AbilityEvent.DART_STUN_MARK, self._onDartStunShow, EVENT_BUS_SCOPE.BATTLE)
        g_eventBus.removeListener(RageAbilityEvent.VEHICLE_STATUS_CHANGED, self.__onRageVehicleStatusUpdate, EVENT_BUS_SCOPE.BATTLE)
        scoreCmp = getScoreComponent()
        if scoreCmp:
            scoreCmp.onVehiclePointsUpdated -= self._onVehiclePointsUpdated

    def __onRageVehicleStatusUpdate(self, event):
        if event.vehicleID in self._markers:
            markerID = self._markers[event.vehicleID].getMarkerID()
            if event.vehicleUndeadStatus:
                self._invokeMarker(markerID, 'updateRageUndeadHealth', 0)

    def _setVehicleInfo(self, marker, vInfo, guiProps, nameParts):
        markerID = marker.getMarkerID()
        vType = vInfo.vehicleType
        team = vInfo.team
        hunting = False
        guiPropsName = 'team_' + str(team)
        masterVInfo = getMasterVehicleInfo(vInfo)
        isSquadman = guiProps.name() == PLAYER_GUI_PROPS.squadman.name() or masterVInfo is not None
        if not isSquadman:
            squadmanNumber = 0
        elif masterVInfo is not None:
            squadmanNumber = masterVInfo.squadIndex
        else:
            squadmanNumber = vInfo.squadIndex
        if self._isSquadIndicatorEnabled and vInfo.squadIndex:
            squadIndex = vInfo.squadIndex
        else:
            squadIndex = 0
        classTag = vInfo.getDisplayedClassTag()
        vehicleName = vInfo.getDisplayedName(nameParts.vehicleName)
        if masterVInfo is not None:
            ownerName = masterVInfo.player.getPlayerLabel()
            if ownerName:
                ownedBotName = _OWNED_BOT_NAME_FORMAT.format(vehicleName, ownerName)
                nameParts = nameParts._replace(playerFullName=ownedBotName, playerName=ownedBotName)
        self._invokeMarker(markerID, 'setEntityType', guiProps.name())
        self._invokeMarker(markerID, 'setVehicleInfo', classTag, vType.iconPath, vehicleName, self._getVehicleLevel(vInfo), nameParts.playerFullName, nameParts.playerName, nameParts.clanAbbrev, nameParts.regionCode, vType.maxHealth, guiPropsName, hunting, squadIndex, backport.text(R.strings.ingame_gui.stun.seconds()))
        self._invokeMarker(markerID, 'setSquadmanState', isSquadman, squadmanNumber)
        self._invokeMarker(markerID, 'update')
        scoreCmp = getScoreComponent()
        if scoreCmp:
            presentsCount, bigPresentsCount = scoreCmp.getVehiclePoints(vInfo.vehicleID)
        else:
            presentsCount = 0
            bigPresentsCount = 0
        self._invokeMarker(markerID, 'setGiftCount', presentsCount, bigPresentsCount)
        return

    def _onVehiclePointsUpdated(self, vehiclePoints):
        for vehicleID, presents in vehiclePoints.items():
            if vehicleID in self._markers:
                markerID = self._markers[vehicleID].getMarkerID()
                presentsCount, bigPresentsCount = splitVehiclePresentPoints(presents)
                self._invokeMarker(markerID, 'setGiftCount', presentsCount, bigPresentsCount)

    def _onTurretDeployUpdated(self, event):
        if event.vehicleID in self._markers:
            markerID = self._markers[event.vehicleID].getMarkerID()
            self._invokeMarker(markerID, 'showTurretDeploySeconds', event.deployTimeLeft)

    def _onCrosshairShow(self, event):
        self.__showMark(event, 'showCrosshairMark')

    def _onDartStunShow(self, event):
        self.__showMark(event, 'showDartStunnedMark')

    def __showMark(self, event, methodName):
        if event.vehicleID in self._markers:
            markerID = self._markers[event.vehicleID].getMarkerID()
            self._invokeMarker(markerID, methodName, event.isOn)

    def _getMarker2dType(self):
        return CommonMarkerType.VEHICLE

    def _getMarkerSymbol(self, _):
        return VEHICLE_MARKER
