# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/gui/Scaleform/daapi/view/battle/minimap.py
from __future__ import absolute_import
import logging
import typing
from constants import VEHICLE_CLASS
from future.utils import viewitems
from grinch.cgf.presents import getScoreComponent
from grinch.gui.grinch_gui_constants import BIG_PRESENT_CARRIER_ENTRY
from grinch.gui.Scaleform.daapi.view.battle.grinch_hud import isMastersSlave
from grinch_common.grinch_constants import PLAYER_TEAMS
from grinch_common.shared_helpers import splitVehiclePresentPoints
from gui.Scaleform.daapi.view.battle.classic.minimap import ClassicMinimapComponent
from gui.Scaleform.daapi.view.battle.shared.minimap.entries import VehicleEntry
from gui.Scaleform.daapi.view.battle.shared.minimap.plugins import ArenaVehiclesPlugin
from gui.battle_control import matrix_factory
from gui.battle_control.battle_constants import PLAYER_GUI_PROPS, VEHICLE_LOCATION
if typing.TYPE_CHECKING:
    from typing import Dict, Iterable, List, Optional
    import Math
    from enumerations import AttributeEnumItem
    from GrinchScoreComponent import GrinchScoreComponent
    from gui.battle_control.arena_info.arena_vos import VehicleArenaInfoVO
    from gui.battle_control.arena_visitor import IClientArenaVisitor
    from gui.Scaleform.daapi.view.meta.MinimapMeta import MinimapMeta
_logger = logging.getLogger(__name__)
_PLATOON_LABEL_PREFIX = 'grinch_platoon_'
_PLATOON_TEAMS = (1, 2, 3)
_PLATOON_CLASS_TAGS = (VEHICLE_CLASS.LIGHT_TANK,
 VEHICLE_CLASS.MEDIUM_TANK,
 VEHICLE_CLASS.HEAVY_TANK,
 VEHICLE_CLASS.SPG)

def isTurret(vInfo):
    return vInfo.player.isBot and vInfo.team in PLAYER_TEAMS


class GrinchVehicleEntry(VehicleEntry):
    __slots__ = ('_isTurret',)

    def __init__(self, entryID, active, matrix=None, location=VEHICLE_LOCATION.UNDEFINED):
        super(GrinchVehicleEntry, self).__init__(entryID, active, matrix=matrix, location=location)
        self._isTurret = False

    def setTurret(self, value):
        self._isTurret = value

    def getSpottedAnimation(self, pool):
        return '' if self._isTurret else super(GrinchVehicleEntry, self).getSpottedAnimation(pool)


class GrinchMinimapComponent(ClassicMinimapComponent):

    def _setupPlugins(self, arenaVisitor):
        setup = super(GrinchMinimapComponent, self)._setupPlugins(arenaVisitor)
        setup['vehicles'] = GrinchArenaVehiclesPlugin
        return setup


class GrinchArenaVehiclesPlugin(ArenaVehiclesPlugin):

    def __init__(self, parent, clazz=None):
        super(GrinchArenaVehiclesPlugin, self).__init__(parent, clazz=clazz or GrinchVehicleEntry)
        self.__carriers = set()
        self.__carrierEntries = {}

    def start(self):
        super(GrinchArenaVehiclesPlugin, self).start()
        scoreCmp = getScoreComponent()
        if scoreCmp is None:
            _logger.warning('Score component is not found, big presents of the carriers are not shown on the minimap')
            return
        else:
            scoreCmp.onVehiclePointsUpdated += self.__onVehiclePointsUpdated
            for vInfo in self._arenaDP.getVehiclesInfoIterator():
                vehicleID = vInfo.vehicleID
                self.__setCarrier(vehicleID, self.__isBigPresentCarrier(scoreCmp, vehicleID))

            return

    def stop(self):
        scoreCmp = getScoreComponent()
        if scoreCmp is not None:
            scoreCmp.onVehiclePointsUpdated -= self.__onVehiclePointsUpdated
        for vehicleID in list(self.__carrierEntries):
            self.__delCarrierEntry(vehicleID)

        self.__carriers.clear()
        super(GrinchArenaVehiclesPlugin, self).stop()
        return

    def _setVehicleInfo(self, vehicleID, entry, vInfo, guiProps, isSpotted=False):
        vehicleType = vInfo.vehicleType
        classTag = vehicleType.classTag
        name = vehicleType.shortNameWithPrefix
        team = vInfo.team
        entry.setTurret(isTurret(vInfo))
        isPlatoon = guiProps.name() == PLAYER_GUI_PROPS.squadman.name() or isMastersSlave(vInfo)
        if isPlatoon and team in _PLATOON_TEAMS and classTag in _PLATOON_CLASS_TAGS:
            guiLabel = _PLATOON_LABEL_PREFIX + str(team)
        else:
            guiLabel = 'team_' + str(team)
        if classTag is not None:
            entry.setVehicleInfo(not guiProps.isFriend, guiLabel, classTag, vInfo.isAlive())
        animation = self._ArenaVehiclesPlugin__getSpottedAnimation(entry, isSpotted)
        if animation:
            self._ArenaVehiclesPlugin__playSpottedSound(entry)
        self._invoke(entry.getID(), 'setVehicleInfo', vehicleID, classTag, name, guiLabel, animation)
        self.__updateCarrierEntry(vehicleID)
        return

    def _showVehicle(self, vehicleID, location):
        super(GrinchArenaVehiclesPlugin, self)._showVehicle(vehicleID, location)
        self.__updateCarrierEntry(vehicleID)

    def _setMatrix(self, entryID, matrix):
        super(GrinchArenaVehiclesPlugin, self)._setMatrix(entryID, matrix)
        carrierEntryID = self.__findCarrierEntryID(entryID)
        if carrierEntryID is not None:
            self._setMatrix(carrierEntryID, matrix)
        return

    def _setActive(self, entryID, active):
        super(GrinchArenaVehiclesPlugin, self)._setActive(entryID, active)
        carrierEntryID = self.__findCarrierEntryID(entryID)
        if carrierEntryID is not None:
            self._setActive(carrierEntryID, active)
        return

    def _delEntryEx(self, uniqueID):
        isDeleted = super(GrinchArenaVehiclesPlugin, self)._delEntryEx(uniqueID)
        self.__delCarrierEntry(uniqueID)
        return isDeleted

    def __onVehiclePointsUpdated(self, diff):
        for vehicleID, presents in viewitems(diff):
            _, bigPresents = splitVehiclePresentPoints(presents)
            self.__setCarrier(vehicleID, bigPresents > 0)

    def __isBigPresentCarrier(self, scoreCmp, vehicleID):
        _, bigPresents = scoreCmp.getVehiclePoints(vehicleID)
        return bigPresents > 0

    def __setCarrier(self, vehicleID, isCarrier):
        if isCarrier == (vehicleID in self.__carriers):
            return
        if isCarrier:
            self.__carriers.add(vehicleID)
            self.__updateCarrierEntry(vehicleID)
        else:
            self.__carriers.discard(vehicleID)
            self.__delCarrierEntry(vehicleID)

    def __updateCarrierEntry(self, vehicleID):
        if vehicleID not in self.__carriers:
            return
        elif vehicleID == self._getPlayerVehicleID():
            if self.__carrierEntries.get(vehicleID) is None:
                self.__addCarrierEntry(vehicleID, matrix_factory.makeOwnVehicleMatrix(), True)
            return
        else:
            entry = self._entries.get(vehicleID)
            if entry is None or not entry.isAlive() or entry.getMatrix() is None:
                self.__delCarrierEntry(vehicleID)
                return
            carrierEntryID = self.__carrierEntries.get(vehicleID)
            if carrierEntryID is None:
                self.__addCarrierEntry(vehicleID, entry.getMatrix(), entry.isActive())
                return
            self._setMatrix(carrierEntryID, entry.getMatrix())
            self._setActive(carrierEntryID, entry.isActive())
            return

    def __addCarrierEntry(self, vehicleID, matrix, active):
        entryID = self._addEntry(BIG_PRESENT_CARRIER_ENTRY.SYMBOL, BIG_PRESENT_CARRIER_ENTRY.CONTAINER, matrix=matrix, active=active, transformProps=BIG_PRESENT_CARRIER_ENTRY.TRANSFORM_PROPS)
        if not entryID:
            _logger.warning('Minimap entry of the big present carrier is not created, vehicle %s', vehicleID)
            return
        self.__carrierEntries[vehicleID] = entryID

    def __delCarrierEntry(self, vehicleID):
        entryID = self.__carrierEntries.pop(vehicleID, None)
        if entryID is not None:
            self._delEntry(entryID)
        return

    def __findCarrierEntryID(self, vehicleEntryID):
        playerVehicleID = self._getPlayerVehicleID()
        for vehicleID, carrierEntryID in viewitems(self.__carrierEntries):
            if vehicleID == playerVehicleID:
                continue
            entry = self._entries.get(vehicleID)
            if entry is not None and entry.getID() == vehicleEntryID:
                return carrierEntryID

        return
