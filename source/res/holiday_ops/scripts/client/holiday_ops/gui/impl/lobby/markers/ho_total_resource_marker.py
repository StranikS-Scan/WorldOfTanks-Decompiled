# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/markers/ho_total_resource_marker.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from helpers import dependency, time_utils
from holiday_ops.gui.ho_constants import RESOURCES_ORDER, HOObjects
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.markers.ho_total_resource_marker_model import HoTotalResourceMarkerModel, MarkerType
from holiday_ops.gui.impl.lobby.markers.ho_hangar_marker_view import HOHangarMarkerView
from holiday_ops.helpers.ho_resource_collecting_helper import getAvgResourcesByCollecting, isCollectingAvailable, getCollectingCooldownTime
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from holiday_ops.helpers.navigation import HolidayOpsNavigation
from holiday_ops.skeletons.game_control import IFriendServiceController, IHolidayOpsController
from skeletons.gui.shared import IItemsCache

class HOTotalResourceMarkerView(HOHangarMarkerView):
    __friendService = dependency.descriptor(IFriendServiceController)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops_marker.ho_total_resource_marker())
        settings.model = HoTotalResourceMarkerModel()
        settings.args = args
        settings.kwargs = kwargs
        super(HOTotalResourceMarkerView, self).__init__(settings)

    @property
    def viewModel(self):
        return super(HOTotalResourceMarkerView, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        super(HOTotalResourceMarkerView, self)._onLoading(*args, **kwargs)
        self.__updateMarker()

    def _getEvents(self):
        events = super(HOTotalResourceMarkerView, self)._getEvents()
        return events + ((self._objectObserver.onObjectStateChanged, self.__onObjectStateChanged),
         (self.__hoController.resourceCollecting.onSwitchCollectingState, self.__onSwitchCollectingState),
         (self.__friendService.onSwitchFriendCollectingState, self.__onSwitchCollectingState),
         (self.__friendService.onFriendHangarEnter, self.__onFriendHangar),
         (self.__friendService.onFriendHangarExit, self.__onFriendHangar),
         (self.__friendService.onBestFriendsUpdated, self.__onFriendHangar),
         (self.__itemsCache.onSyncCompleted, self.__onSyncCompleted))

    def __onObjectStateChanged(self, _):
        self.__updateMarker()

    def __updateMarker(self):
        with self.viewModel.transaction() as model:
            model.setAmount(getAvgResourcesByCollecting() * len(RESOURCES_ORDER))
            model.setMarkerType(MarkerType.FRIEND if self.__friendService.isInFriendHangar else MarkerType.DEFAULT)
            model.setIsDisabled(not isCollectingAvailable())

    def _canShowMarkers(self):
        cooldownTime = getCollectingCooldownTime()
        eventEndTimeTill = getHOGeneralConfig().getEventEndTime() - time_utils.getServerUTCTime()
        isInFriendHangar = self.__friendService.isInFriendHangar
        isBestFriend = self.__friendService.friendHangarSpaId in self.__friendService.bestFriendList
        friendCooldown = self.__friendService.getFriendCollectingCooldownTime()
        return super(HOTotalResourceMarkerView, self)._canShowMarkers() and (isBestFriend and friendCooldown < eventEndTimeTill if isInFriendHangar else cooldownTime < eventEndTimeTill)

    def _setMarkerVisible(self, isVisible):
        with self.viewModel.transaction() as model:
            model.setIsVisible(isVisible and HolidayOpsNavigation.getCurrentObject() != HOObjects.RESOURCES)

    def __onSwitchCollectingState(self, _):
        self.__updateMarker()

    def __onFriendHangar(self, *_):
        self.__updateMarker()

    def __onSyncCompleted(self, *_):
        self.__updateMarker()
