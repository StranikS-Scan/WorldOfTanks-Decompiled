# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/utils.py
from __future__ import absolute_import
import zlib
import BigWorld
import CGF
from EntitySync import EntityGOSync
from cgf_script.registration import bonusCapsPredicate
from constants import IS_CLIENT
from grinch_common.grinch_constants import ARENA_BONUS_TYPE_CAPS
from helpers import dependency

def _grinchPredicate(spaceID):
    return bonusCapsPredicate(ARENA_BONUS_TYPE_CAPS.GRINCH, spaceID)


def getCmpByTypeInTopMostParent(spaceID, gameObject, clazz):
    hierarchy = CGF.findHierarchySingleton(spaceID)
    rootGameObject = hierarchy.getTopMostParent(gameObject)
    return rootGameObject.findRead(clazz)


def getVehicleFromGO(spaceID, gameObject):
    goSyncComponent = getCmpByTypeInTopMostParent(spaceID, gameObject, EntityGOSync)
    return goSyncComponent.entity if goSyncComponent else None


def makeComponentOnParamsPredicate(bonusCap, disabledPerformanceGroup):

    def predicate(spaceID):
        from Avatar import PlayerAvatar
        from ClientArena import ClientArena
        from grinch.skeletons.performance_analyzer import IPerformanceAnalyzer
        if not IS_CLIENT and not hasattr(BigWorld, 'player'):
            return False
        performanceAnalyzer = dependency.instance(IPerformanceAnalyzer)
        if performanceAnalyzer.getPerformanceGroup() in disabledPerformanceGroup:
            return False
        player = BigWorld.player()
        return player.hasBonusCap(bonusCap) if spaceID != ClientArena.DEFAULT_ARENA_WORLD_ID and isinstance(player, PlayerAvatar) else False

    return predicate


def getDerivedUUID(baseUUID, name):
    salt = zlib.crc32(name) & 4294967295L
    return CGF.UUID(baseUUID.higher, baseUUID.lower ^ (salt | salt << 32))
