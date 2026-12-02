# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/markers/marker_view.py
from __future__ import absolute_import
from advent_calendar.gui.impl.lobby.feature.markers.marker_view import MarkerView as BaseMarkerView
from advent_calendar_ho.gui.impl.lobby.feature.helpers import isHolidayOpsActive
from helpers import dependency
from holiday_ops.gui.impl.lobby.markers.ho_hangar_marker_view import HangarMarkerStatesObserver as HOHangarMarkerStatesObserver
from holiday_ops.skeletons.game_control import IFriendServiceController

class MarkerView(BaseMarkerView):
    __friendService = dependency.descriptor(IFriendServiceController)

    def _createStatesObserver(self):
        return HOHangarMarkerStatesObserver()

    def _getEvents(self):
        return super(MarkerView, self)._getEvents() + ((self.__friendService.onFriendHangarEnter, self._updateMarker), (self.__friendService.onFriendHangarExit, self._updateMarker))

    def _isVisible(self, doorsToOpenAmount):
        return not self.__friendService.isInFriendHangar and super(MarkerView, self)._isVisible(doorsToOpenAmount)

    def _isAnimationEnabled(self):
        return super(MarkerView, self)._isAnimationEnabled() and not isHolidayOpsActive()
