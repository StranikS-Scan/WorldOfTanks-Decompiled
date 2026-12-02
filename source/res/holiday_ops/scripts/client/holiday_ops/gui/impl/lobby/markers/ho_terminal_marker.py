# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/markers/ho_terminal_marker.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from helpers import dependency
from holiday_ops.gui.ho_constants import MAX_TOKENS_DISPLAYED
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.markers.ho_terminal_marker_model import HoTerminalMarkerModel
from holiday_ops.gui.impl.lobby.markers.ho_hangar_marker_view import HOHangarMarkerView
from holiday_ops.skeletons.game_control import IHolidayOpsController, IFriendServiceController

class HOTerminalMarker(HOHangarMarkerView):
    _hoController = dependency.descriptor(IHolidayOpsController)
    _friendService = dependency.descriptor(IFriendServiceController)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops_marker.ho_terminal_marker())
        settings.model = HoTerminalMarkerModel()
        settings.args = args
        settings.kwargs = kwargs
        super(HOTerminalMarker, self).__init__(settings)

    @property
    def viewModel(self):
        return self.getViewModel()

    def _onLoading(self, *args, **kwargs):
        super(HOTerminalMarker, self)._onLoading(*args, **kwargs)
        self.__onDataUpdated()

    def _getEvents(self):
        events = super(HOTerminalMarker, self)._getEvents()
        return events + ((self._hoController.currencies.onHOCoinsUpdate, self.__onDataUpdated), (self._friendService.onFriendHangarEnter, self._updateMarkerVisibility), (self._friendService.onFriendHangarExit, self._updateMarkerVisibility))

    def _canShowMarkers(self):
        isFriendHangar = self._friendService.isInFriendHangar
        return not isFriendHangar and super(HOTerminalMarker, self)._canShowMarkers()

    def __onDataUpdated(self):
        self._updateMarkerVisibility()

    def _updateMarkerVisibility(self, *args, **kwargs):
        count = self._hoController.currencies.getCoinsCount()
        with self.viewModel.transaction() as model:
            model.setIsVisible(count > 0 and self._canShowMarkers())
            model.setCount(MAX_TOKENS_DISPLAYED if count > MAX_TOKENS_DISPLAYED else count)
