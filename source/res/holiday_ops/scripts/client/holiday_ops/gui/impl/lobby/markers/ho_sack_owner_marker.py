# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/markers/ho_sack_owner_marker.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.markers.ho_sack_owner_marker_model import HoSackOwnerMarkerModel
from holiday_ops.gui.impl.lobby.markers.ho_hangar_marker_view import HOHangarMarkerView
from holiday_ops.helpers.celebrity_quests_helpers import getTotalSacksCount
from holiday_ops.skeletons.game_control import IHolidayOpsController

class HOSackOwnerMarker(HOHangarMarkerView):
    _hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops_marker.ho_sack_owner_marker())
        settings.model = HoSackOwnerMarkerModel()
        settings.args = args
        settings.kwargs = kwargs
        super(HOSackOwnerMarker, self).__init__(settings)

    @property
    def viewModel(self):
        return self.getViewModel()

    def _onLoading(self, *args, **kwargs):
        super(HOSackOwnerMarker, self)._onLoading(*args, **kwargs)
        self.__updateMarker()

    def _getEvents(self):
        events = super(HOSackOwnerMarker, self)._getEvents()
        return events + ((self._hoController.sacksHelper.onUpdated, self.__updateMarker),)

    def _setMarkerVisible(self, isVisible):
        sacksCount = getTotalSacksCount()
        with self.viewModel.transaction() as model:
            model.setIsVisible(isVisible and sacksCount > 0)

    def __updateMarker(self, *args, **kwargs):
        sacksCount = getTotalSacksCount()
        with self.viewModel.transaction() as model:
            model.setSacksCount(sacksCount)
