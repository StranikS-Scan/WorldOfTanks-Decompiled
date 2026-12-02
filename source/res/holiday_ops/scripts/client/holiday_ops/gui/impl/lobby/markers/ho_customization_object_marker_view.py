# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/markers/ho_customization_object_marker_view.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from helpers import dependency
from holiday_ops.gui.ho_constants import HOObjects, SyncDataKeys, MarkerObjects
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.markers.ho_customization_object_marker_model import HoCustomizationObjectMarkerModel, MarkerType
from holiday_ops.gui.impl.lobby.markers.ho_hangar_marker_view import HOHangarMarkerView
from holiday_ops.skeletons.game_control import IHolidayOpsController, IFriendServiceController
from skeletons.account_helpers.settings_core import ISettingsCore

class HOCustomizationObjectMarkerView(HOHangarMarkerView):
    _hoController = dependency.descriptor(IHolidayOpsController)
    _friendService = dependency.descriptor(IFriendServiceController)
    _settingsCore = dependency.descriptor(ISettingsCore)
    _OBJECT_TYPE = None

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops_marker.ho_customization_object_marker())
        settings.model = HoCustomizationObjectMarkerModel()
        settings.args = args
        settings.kwargs = kwargs
        super(HOCustomizationObjectMarkerView, self).__init__(settings)

    @property
    def viewModel(self):
        return self.getViewModel()

    def _getEvents(self):
        events = super(HOCustomizationObjectMarkerView, self)._getEvents()
        return events + ((self._hoController.onDataUpdated, self._onDataUpdated),
         (self._friendService.onFriendHangarEnter, self._updateMarker),
         (self._friendService.onFriendHangarExit, self._updateMarker),
         (self._objectObserver.onObjectStateChanged, self._onObjectUpdate),
         (self.viewModel.onLevelUpdate, self.__onLevelUpdate))

    def _onLoading(self, *args, **kwargs):
        super(HOCustomizationObjectMarkerView, self)._onLoading(*args, **kwargs)
        self._updateMarker()

    def _onObjectUpdate(self, objectName):
        self.viewModel.setIsAbleForUpgrade(objectName == self._OBJECT_TYPE)
        if self.__isMaxLevelState():
            self.viewModel.setIsMaxLevelState(True)
        self.viewModel.setIsCameraOnUnderSpace(objectName == HOObjects.TOWN)

    def __isMaxLevelState(self):
        return self._hoController.customizationObjects.getLevel(self._OBJECT_TYPE) == HoCustomizationObjectMarkerModel.MAX_LEVEL

    def __onLevelUpdate(self):
        self._hoController.setCustomizationObjectLevelUp()

    def _onDataUpdated(self, keys, _):
        checkKeys = {SyncDataKeys.OBJECTS_LEVELS}
        if set(keys) & checkKeys and not self._friendService.isInFriendHangar:
            self._updateMarker()

    def _setMarkerVisible(self, isVisible):
        with self.viewModel.transaction() as model:
            if model.getIsVisible() != isVisible:
                model.setIsVisible(isVisible)
                if isVisible:
                    self._updateMarker()

    def _updateMarker(self, *args, **kwargs):
        with self.viewModel.transaction() as model:
            model.setObjectType(self._OBJECT_TYPE)
            currentLevel = self._hoController.customizationObjects.getLevel(self._OBJECT_TYPE)
            model.setCurrentLevel(currentLevel)
            model.setMarkerType(MarkerType.DEFAULT if not self._friendService.isInFriendHangar else MarkerType.FRIEND)


class HOFirMarkerView(HOCustomizationObjectMarkerView):
    _OBJECT_TYPE = MarkerObjects.FIR


class HOFairMarkerView(HOCustomizationObjectMarkerView):
    _OBJECT_TYPE = MarkerObjects.FAIR


class HOInstallationMarkerView(HOCustomizationObjectMarkerView):
    _OBJECT_TYPE = MarkerObjects.INSTALLATION
