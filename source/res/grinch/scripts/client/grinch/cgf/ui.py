# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/ui.py
from __future__ import absolute_import
import logging
import weakref
import BigWorld
import CGF
import Math
import math_utils
from cgf_script.registration import ComponentProperty, registerComponent
from constants import IS_CLIENT, NULL_ENTITY_ID
from grinch.cgf.utils import getVehicleFromGO
from grinch_common.cgf.presents import HomebaseComponent
from grinch_common.grinch_constants import GrinchOwnershipState
from helpers import dependency
if IS_CLIENT:
    from gui.shared import g_eventBus, EVENT_BUS_SCOPE, EventPriority
    from skeletons.gui.battle_session import IBattleSessionProvider
    from gui.Scaleform.daapi.view.battle.shared.component_marker.markers import AreaMarker
    from gui.Scaleform.daapi.view.battle.shared.component_marker.markers_components import ComponentBitMask, MinimapMarkerComponent
    from grinch.gui.shared.events import TurretDeployEvent, RageAbilityEvent, AbilityEvent, HomebaseMarkerEvent, CapturablePointEvent
    from GrinchCapturablePointComponent import GrinchCapturablePointComponent
else:
    g_eventBus = None
    EVENT_BUS_SCOPE = None
    EventPriority = None

    class AreaMarker(object):
        pass


    class MinimapMarkerComponent(object):
        pass


    class IBattleSessionProvider(object):
        pass


    class TurretDeployEvent(object):
        pass


    class RageAbilityEvent(object):
        pass


    class AbilityEvent(object):
        pass


    class HomebaseMarkerEvent(object):
        pass


    class GrinchCapturablePointComponent(object):
        pass


_logger = logging.getLogger(__name__)
_BASE_TURRET_VEHICLE_NAME = 'germany:G00_Pillbox_grinch_big_bot'

def getHomebaseMarkerTransform(team):
    spaceID = BigWorld.player().spaceID
    query = CGF.query(spaceID, CGF.GameObject, HomebaseComponent)
    for homebaseGO, homebaseComp in query:
        if team == homebaseComp.team:
            for markerComp in CGF.findInHierarchyWithComponent(homebaseGO, GrinchHomebaseMarker):
                go = markerComp.object
                tranformComponent = go.findRead(CGF.TransformComponent)
                if tranformComponent:
                    return tranformComponent.worldTransform

    return Math.Matrix()


class StaticMinimapMarkerComponent(MinimapMarkerComponent):

    def _setupMarker(self, gui, **kwargs):
        config = self._config
        gui.invoke(self._componentID, 'as_setIcon', config['icon'])


class DynamicMinimapMarkerComponent(MinimapMarkerComponent):

    def _setupMarker(self, gui, **kwargs):
        config = self._config
        gui.invoke(self._componentID, 'as_setIcon', config['icon'])


class StaticAreaMarker(AreaMarker):
    COMPONENT_CLASS = {2: StaticMinimapMarkerComponent}


class DynamicAreaMarker(AreaMarker):
    COMPONENT_CLASS = {2: DynamicMinimapMarkerComponent}


@registerComponent
class GrinchHomebaseMarker(object):
    category = 'Grinch'
    editorTitle = 'Grinch Homebase Marker'
    domain = CGF.Domain.Client


@registerComponent
class GrinchDeployMarker(object):
    category = 'Grinch'
    editorTitle = 'GrinchDeployMarker'
    domain = CGF.Domain.Client
    source = ComponentProperty(type=CGF.PropertyType.String, value='', editorName='source')

    def __init__(self):
        super(GrinchDeployMarker, self).__init__()
        self.vehicleID = NULL_ENTITY_ID
        self.sourceComponent = None
        return


class _GrinchMarkerBase(object):

    def __init__(self):
        super(_GrinchMarkerBase, self).__init__()
        self.vehicleID = NULL_ENTITY_ID


@registerComponent
class GrinchDartStunMarker(_GrinchMarkerBase):
    category = 'Grinch'
    editorTitle = 'GrinchDartStunMarker'
    domain = CGF.Domain.Client


@registerComponent
class GrinchSonarMarker(_GrinchMarkerBase):
    category = 'Grinch'
    editorTitle = 'GrinchSonarMarker'
    domain = CGF.Domain.Client


@registerComponent
class GrinchRageUndeadMarker(object):
    category = 'Grinch'
    editorTitle = 'Grinch Rage Undead Marker'
    domain = CGF.Domain.Client

    def __init__(self):
        super(GrinchRageUndeadMarker, self).__init__()
        self.vehicleID = NULL_ENTITY_ID


@registerComponent
class GrinchMinimapMarker(object):
    category = 'Grinch'
    editorTitle = 'Grinch Minimap Marker'
    domain = CGF.Domain.Client
    symbol = ComponentProperty(type=CGF.PropertyType.String, value='', editorName='Symbol')
    container = ComponentProperty(type=CGF.PropertyType.String, value='', editorName='Container')
    onlyTranslation = ComponentProperty(type=CGF.PropertyType.Bool, value=False, editorName='Only Translation')
    offset = ComponentProperty(type=CGF.PropertyType.Vector3, value=Math.Vector3(0, 0, 0), editorName='offset')
    areaRadius = ComponentProperty(type=CGF.PropertyType.Float, value=0.0, editorName='areaRadius')
    disappearanceRadius = ComponentProperty(type=CGF.PropertyType.Float, value=1.0, editorName='Disappearance Radius')
    reverseDisappearing = ComponentProperty(type=CGF.PropertyType.Bool, value=False, editorName='Reverse disappearing')
    type = ComponentProperty(type=CGF.PropertyType.String, value='static', editorName='MarkerType')

    def __init__(self):
        super(GrinchMinimapMarker, self).__init__()
        self.marker = None
        self.markerID = None
        return


@registerComponent
class GrinchCapturableMinimapMarker(GrinchMinimapMarker):
    editorTitle = 'Grinch Capturable Minimap Marker'

    def __init__(self):
        super(GrinchCapturableMinimapMarker, self).__init__()
        self.baseName = ''

    def onUpdated(self, event):
        if event.capturablePointName != self.baseName:
            return
        if event.captureState == GrinchOwnershipState.NEUTRAL.value:
            return
        newSymbol = 'team_{}_{}_base'.format(event.ownersTeam, event.capturablePointName)
        markerComp = self.marker.getComponentByType(ComponentBitMask.MINIMAP_MARKER)[0]
        markerComp._config['icon'] = newSymbol
        gui = markerComp._gui()
        if gui:
            markerComp._setupMarker(gui)


class GrinchHudHomebaseMarkerSystem(CGF.System):
    HomebaseMarkerActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactHas(GrinchHomebaseMarker), CGF.Ro(CGF.TransformComponent))
    HomebaseAccess = CGF.AccessReaction(CGF.Ro(HomebaseComponent))
    Reactions = CGF.Reactions(HomebaseMarkerActivated, HomebaseAccess)

    def update(self):
        for go, transform in self.reaction(self.HomebaseMarkerActivated):
            self.__onAddedHomebaseMarker(go, transform)

    def __onAddedHomebaseMarker(self, go, transform):
        hierarchy = self.hierarchy
        if not hierarchy:
            return
        homebaseGO = hierarchy.getTopMostParent(go)
        homebase = self.reaction(self.HomebaseAccess).find(homebaseGO)
        if not homebase:
            return
        g_eventBus.handleEvent(HomebaseMarkerEvent(HomebaseMarkerEvent.HOMEBASE_MARKER_UPDATE, team=homebase.team, matrix=transform.worldTransform), scope=EVENT_BUS_SCOPE.BATTLE)


class GrinchHudCapturablePointSystem(CGF.System):
    CapturablePointActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactHas(GrinchCapturablePointComponent), CGF.Ro(CGF.TransformComponent))
    Reactions = CGF.Reactions(CapturablePointActivated)

    def update(self):
        for _, __ in self.reaction(self.CapturablePointActivated):
            g_eventBus.handleEvent(CapturablePointEvent(CapturablePointEvent.INIT_CAPTURABLE_POINT), EVENT_BUS_SCOPE.BATTLE)


class GrinchHudMinimapSystem(CGF.System):
    __guiSessionProvider = dependency.descriptor(IBattleSessionProvider)
    CapturableMarkerRemoved = CGF.RemoveReaction(CGF.ReactRw(GrinchCapturableMinimapMarker))
    MarkerRemoved = CGF.RemoveReaction(CGF.ReactRw(GrinchMinimapMarker))
    CapturableMarkerDeactivated = CGF.DeactivateReaction(CGF.ReactRw(GrinchCapturableMinimapMarker))
    MarkerDeactivated = CGF.DeactivateReaction(CGF.ReactRw(GrinchMinimapMarker))
    CapturableMarkerActivated = CGF.ActivateReaction(CGF.ReactRw(GrinchCapturableMinimapMarker), CGF.ReactRo(GrinchCapturablePointComponent), CGF.Ro(CGF.TransformComponent))
    MarkerActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(GrinchMinimapMarker), CGF.Ro(CGF.TransformComponent))
    Reactions = CGF.Reactions(CapturableMarkerRemoved, MarkerRemoved, CapturableMarkerDeactivated, MarkerDeactivated, CapturableMarkerActivated, MarkerActivated)

    def update(self):
        for marker in self.reaction(self.CapturableMarkerRemoved):
            self.__detachCapturableMarker(marker)

        for marker in self.reaction(self.MarkerRemoved):
            self.removeMinimapMarker(marker)

        for marker in self.reaction(self.CapturableMarkerDeactivated):
            self.__detachCapturableMarker(marker)

        for marker in self.reaction(self.MarkerDeactivated):
            self.removeMinimapMarker(marker)

        for marker, capturablePoint, transform in self.reaction(self.CapturableMarkerActivated):
            g_eventBus.addListener(CapturablePointEvent.CAPTURABLE_POINT_UPDATE, marker.onUpdated, EVENT_BUS_SCOPE.BATTLE, EventPriority.HIGH)
            marker.baseName = capturablePoint.capturablePointName
            self.addMinimapMarker(marker, transform)

        for _, marker, transform in self.reaction(self.MarkerActivated):
            self.addMinimapMarker(marker, transform)

    def __detachCapturableMarker(self, marker):
        g_eventBus.removeListener(CapturablePointEvent.CAPTURABLE_POINT_UPDATE, marker.onUpdated, EVENT_BUS_SCOPE.BATTLE)
        self.removeMinimapMarker(marker)

    def addMinimapMarker(self, marker, transform):
        self.removeMinimapMarker(marker)
        transform = transform.worldTransform
        matrixProduct = math_utils.MatrixProviders.product(transform, math_utils.createTranslationMatrix(marker.offset))
        data = {'visible': True,
         'areaRadius': marker.areaRadius,
         'disappearingRadius': marker.disappearanceRadius,
         'reverseDisappearing': marker.reverseDisappearing,
         ComponentBitMask.MINIMAP_MARKER: [{'symbol': 'DynamicEntry' if marker.type == 'dynamic' else 'StaticEntry',
                                            'icon': marker.symbol,
                                            'container': marker.container,
                                            'onlyTranslation': marker.onlyTranslation}],
         'matrixProduct': matrixProduct,
         'bitMask': ComponentBitMask.MINIMAP_MARKER}
        marker.marker = DynamicAreaMarker(data) if marker.type == 'dynamic' else StaticAreaMarker(data)
        marker.markerID = self.__guiSessionProvider.shared.areaMarker.addMarker(marker.marker)

    def removeMinimapMarker(self, marker):
        if marker.markerID is None:
            return
        else:
            areaMarkerCtrl = self.__guiSessionProvider.shared.areaMarker
            if areaMarkerCtrl:
                areaMarkerCtrl.removeMarker(marker.markerID)
            marker.marker = None
            marker.markerID = None
            return


class GrinchHudDeployMarkerSystem(CGF.System):
    DeployMarkerRemoved = CGF.RemoveReaction(CGF.ReactRo(GrinchDeployMarker))
    DeployMarkerActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(GrinchDeployMarker))
    DeployMarkerIterate = CGF.IterateReaction(CGF.Ro(GrinchDeployMarker))
    Reactions = CGF.Reactions(DeployMarkerRemoved, DeployMarkerActivated, DeployMarkerIterate)

    def commonUpdate(self):
        for marker in self.reaction(self.DeployMarkerRemoved):
            if not marker.vehicleID:
                continue
            self.__sendDeployTimeLeft(marker.vehicleID, 0)

        for go, marker in self.reaction(self.DeployMarkerActivated):
            vehicle = getVehicleFromGO(self.spaceID, go)
            if vehicle is None or marker.source not in vehicle.components:
                continue
            if vehicle.typeDescriptor.name == _BASE_TURRET_VEHICLE_NAME:
                continue
            marker.vehicleID = vehicle.id
            marker.sourceComponent = weakref.proxy(vehicle.components.get(marker.source))

        return

    def periodUpdate(self):
        for marker in self.reaction(self.DeployMarkerIterate):
            if not marker.vehicleID:
                continue
            try:
                timeLeft = marker.sourceComponent.endtime - BigWorld.serverTime()
            except ReferenceError:
                _logger.warning('Marker is missing sourceComponent')
                continue

            self.__sendDeployTimeLeft(marker.vehicleID, timeLeft)

    @staticmethod
    def __sendDeployTimeLeft(vehicleID, timeLeft):
        g_eventBus.handleEvent(TurretDeployEvent(TurretDeployEvent.TURRET_DEPLOY_TIME_CHANGED, deployTimeLeft=timeLeft, vehicleID=vehicleID), scope=EVENT_BUS_SCOPE.BATTLE)


class GrinchHudRageUndeadMarkerSystem(CGF.System):
    UndeadMarkerRemoved = CGF.RemoveReaction(CGF.ReactRo(GrinchRageUndeadMarker))
    UndeadMarkerActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(GrinchRageUndeadMarker))
    Reactions = CGF.Reactions(UndeadMarkerRemoved, UndeadMarkerActivated)

    def update(self):
        for undeadMarker in self.reaction(self.UndeadMarkerRemoved):
            g_eventBus.handleEvent(RageAbilityEvent(RageAbilityEvent.VEHICLE_STATUS_CHANGED, vehicleUndeadStatus=False, vehicleID=undeadMarker.vehicleID), scope=EVENT_BUS_SCOPE.BATTLE)

        for go, undeadMarker in self.reaction(self.UndeadMarkerActivated):
            vehicle = getVehicleFromGO(self.spaceID, go)
            if vehicle:
                undeadMarker.vehicleID = vehicle.id
            g_eventBus.handleEvent(RageAbilityEvent(RageAbilityEvent.VEHICLE_STATUS_CHANGED, vehicleUndeadStatus=True, vehicleID=undeadMarker.vehicleID), scope=EVENT_BUS_SCOPE.BATTLE)


class GrinchHudMarkerSystem(CGF.System):
    DartStunMarkerRemoved = CGF.RemoveReaction(CGF.ReactRo(GrinchDartStunMarker))
    DartStunMarkerActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(GrinchDartStunMarker))
    SonarMarkerRemoved = CGF.RemoveReaction(CGF.ReactRo(GrinchSonarMarker))
    SonarMarkerActivated = CGF.ActivateReaction(CGF.GameObject, CGF.ReactRw(GrinchSonarMarker))
    Reactions = CGF.Reactions(DartStunMarkerRemoved, DartStunMarkerActivated, SonarMarkerRemoved, SonarMarkerActivated)

    def update(self):
        for marker in self.reaction(self.DartStunMarkerRemoved):
            self._checkAndHide(marker, AbilityEvent.DART_STUN_MARK)

        for marker in self.reaction(self.SonarMarkerRemoved):
            self._checkAndHide(marker, AbilityEvent.SONAR_MARK)

        for go, marker in self.reaction(self.DartStunMarkerActivated):
            self._checkAndShow(go, marker, AbilityEvent.DART_STUN_MARK)

        for go, marker in self.reaction(self.SonarMarkerActivated):
            self._checkAndShow(go, marker, AbilityEvent.SONAR_MARK)

    def _checkAndShow(self, go, marker, abilityEvtID):
        vehicle = getVehicleFromGO(self.spaceID, go)
        if not vehicle or vehicle.isPlayerVehicle:
            return
        marker.vehicleID = vehicle.id
        g_eventBus.handleEvent(AbilityEvent(abilityEvtID, vehicleID=marker.vehicleID, isOn=True), scope=EVENT_BUS_SCOPE.BATTLE)

    def _checkAndHide(self, marker, abilityEvtID):
        if marker.vehicleID == NULL_ENTITY_ID:
            return
        g_eventBus.handleEvent(AbilityEvent(abilityEvtID, vehicleID=marker.vehicleID, isOn=False), scope=EVENT_BUS_SCOPE.BATTLE)
