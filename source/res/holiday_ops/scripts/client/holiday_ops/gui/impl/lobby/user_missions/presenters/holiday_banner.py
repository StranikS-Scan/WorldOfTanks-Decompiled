# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/user_missions/presenters/holiday_banner.py
from __future__ import absolute_import
from typing import TYPE_CHECKING
from account_helpers.AccountSettings import AccountSettings, HolidayOps
from Event import Event
from gui.impl.gen.view_models.views.lobby.user_missions.constants.event_banner_state import EventBannerState
from gui.impl.lobby.user_missions.hangar_widget.event_banners.custom_event_banner import CustomEventBanner
from gui.impl.lobby.user_missions.hangar_widget.event_banners.event_banners_container import EventBannersContainer
from gui.impl.lobby.user_missions.hangar_widget.services import IEventsService
from helpers import dependency, time_utils
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.user_missions.ho_hangar_banner_model import HoHangarBannerModel
from holiday_ops.gui.impl.lobby.tooltips.ho_entry_point_banner_tooltip import HOEntryPointBannerTooltip
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig, setHolidayOpsSetting
from holiday_ops.skeletons.game_control import IHolidayOpsController
if TYPE_CHECKING:
    from gui.impl.gen.view_models.views.lobby.user_missions.widget.event_banner_model import EventBannerModel

class HolidayEventBanner(CustomEventBanner):
    NAME = 'HolidayEntryPoint'
    onVisibilityChanged = Event()
    onUpdateFinished = Event()
    __eventsService = dependency.descriptor(IEventsService)
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self):
        super(HolidayEventBanner, self).__init__()
        self._state = ''
        self._eventStartTime = 0
        self._timerValue = 0
        self._playAppearAnim = False

    @classmethod
    def getPluginPath(cls):
        return HoHangarBannerModel.PATH

    @property
    def playAppearAnim(self):
        return self._playAppearAnim

    @classmethod
    def isEntryPointAvailable(cls):
        return cls.__hoController.isEnabled()

    def startPersistentListening(self):
        self.__hoController.onStateChanged += self.__onUpdate
        self.__hoController.onStateInitialized += self.__onUpdate

    def stopPersistentListening(self):
        self.__hoController.onStateChanged -= self.__onUpdate
        self.__hoController.onStateInitialized -= self.__onUpdate
        self.onVisibilityChanged.clear()
        self.onUpdateFinished.clear()

    def prepare(self):
        cfg = getHOGeneralConfig()
        self._eventStartTime = cfg.getEventStartTime()
        eventEndTime = cfg.getEventEndTime()
        now = time_utils.getServerUTCTime()
        hos = AccountSettings.getSettings(HolidayOps.SETTINGS)
        savedAppearTime = hos.get(HolidayOps.HO_BANNER_FIRST_APPEARANCE_TIMESTAMP)
        savedVisitedTime = hos.get(HolidayOps.HO_SOMETHING_VISITED_TIMESTAMP)
        if savedVisitedTime < self._eventStartTime:
            self._state = EventBannerState.INTRO
        else:
            self._state = EventBannerState.IN_PROGRESS
        self._playAppearAnim = savedAppearTime < self._eventStartTime
        self._timerValue = eventEndTime - int(now)
        self.onUpdateFinished()

    def fillModel(self, model):
        super(HolidayEventBanner, self).fillModel(model)
        model.setBannerState(self._state)
        model.setBorderColor('#66D9FF')
        model.setTimerValue(self._timerValue)

    def createToolTipContent(self, event):
        return HOEntryPointBannerTooltip()

    def onAppearAnimationPlayed(self):
        setHolidayOpsSetting(HolidayOps.HO_BANNER_FIRST_APPEARANCE_TIMESTAMP, self._eventStartTime)

    def onAppear(self):
        if self._isVisible:
            return
        super(HolidayEventBanner, self).onAppear()
        self.__hoController.onServerSettingsChanged += self.__onServerSettingsChanged
        self.onVisibilityChanged()

    def onDisappear(self):
        if not self._isVisible:
            return
        super(HolidayEventBanner, self).onDisappear()
        self.__hoController.onServerSettingsChanged -= self.__onServerSettingsChanged
        self.onVisibilityChanged()

    def __onUpdate(self):
        if self._isVisible != self.isEntryPointAvailable():
            self.__eventsService.updateEntries()

    def __onServerSettingsChanged(self):
        if self.isEntryPointAvailable():
            EventBannersContainer().onBannerUpdate(self)
