# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/info_page/ho_info_view.py
from __future__ import absolute_import
from constants import CURRENT_REALM
from frameworks.wulf import ViewSettings, WindowFlags, WindowLayer
from gui.impl.gen.resources import R
from gui.impl.pub import ViewImpl
from gui.impl.pub.lobby_window import LobbyWindow
from gui.shared.event_dispatcher import showLootBoxBuyWindow
from gui.shared.gui_items.loot_box import NewYearLootBoxes
from helpers import dependency, getLanguageCode
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.ho_info_view_model import HoInfoViewModel
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundsManager
from holiday_ops.gui.impl.lobby.ho_views_helpers import showInfoVideo
from holiday_ops.gui.shared.event_dispatcher import showAboutEvent
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from holiday_ops.skeletons.game_control import IHolidayOpsController

class HOInfoView(ViewImpl):
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.info_view())
        settings.model = HoInfoViewModel()
        settings.args = args
        settings.kwargs = kwargs
        super(HOInfoView, self).__init__(settings)

    @property
    def viewModel(self):
        return self.getViewModel()

    def _onLoading(self):
        super(HOInfoView, self)._onLoading()
        HolidayOpsSoundsManager.setOverlayState(True)
        generalConfig = getHOGeneralConfig()
        with self.viewModel.transaction() as model:
            model.setEventStartDate(generalConfig.getEventStartTime())
            model.setEventEndDate(generalConfig.getEventEndTime())
            model.region.setRealm(CURRENT_REALM)
            model.region.setLanguage(getLanguageCode())

    def _finalize(self):
        HolidayOpsSoundsManager.setOverlayState(False)
        super(HOInfoView, self)._finalize()

    def _getEvents(self):
        events = super(HOInfoView, self)._getEvents()
        return events + ((self.viewModel.videoCover.onClick, self.__onPlayVideo),
         (self.viewModel.onShowAboutEvent, self.__onShowAboutEvent),
         (self.viewModel.onShowRewardKitBuyWindow, self.__onShowRewardKitBuyWindow),
         (self.__hoController.onStateChanged, self.__onEventStateChanged))

    @staticmethod
    def __onShowAboutEvent():
        showAboutEvent()

    @staticmethod
    def __onPlayVideo():
        showInfoVideo()

    @staticmethod
    def __onShowRewardKitBuyWindow():
        showLootBoxBuyWindow(NewYearLootBoxes.PREMIUM)

    def __onEventStateChanged(self):
        if not self.__hoController.isEnabled():
            self.destroyWindow()


class HOInfoViewWindow(LobbyWindow):

    def __init__(self, *args, **kwargs):
        super(HOInfoViewWindow, self).__init__(wndFlags=WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN, content=HOInfoView(*args, **kwargs), layer=WindowLayer.WINDOW)
