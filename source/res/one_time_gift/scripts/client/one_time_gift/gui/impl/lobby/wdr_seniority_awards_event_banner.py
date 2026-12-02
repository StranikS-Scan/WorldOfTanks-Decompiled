# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: one_time_gift/scripts/client/one_time_gift/gui/impl/lobby/wdr_seniority_awards_event_banner.py
from __future__ import absolute_import
from gui.Scaleform.genConsts.HANGAR_ALIASES import HANGAR_ALIASES
from gui.impl import backport
from gui.impl.gen import R
from gui.impl.gen.view_models.views.lobby.user_missions.constants.event_banner_state import EventBannerState
from gui.impl.lobby.user_missions.hangar_widget.event_banners.event_banners_container import EventBannersContainer
from gui.impl.lobby.user_missions.hangar_widget.event_banners.seniority_awards_event_banner import SeniorityAwardsEventBanner
from gui.shared.event_dispatcher import showSeniorityAwards
from gui.shared.system_factory import registerSeniorityAwardsBannerClass
from gui.shared.utils.scheduled_notifications import Notifiable, SimpleNotifier
from helpers import dependency, time_utils
from one_time_gift.gui.impl.lobby.tooltips.wdr_seniority_awards_banner_tooltip import WDRSeniorityAwardsBannerTooltip
from one_time_gift.gui.messages import pushOTGNotAvailableErrorNotification
from one_time_gift.skeletons.gui.game_control import IOneTimeGiftController

def registerWDRSeniorityAwardsEventBanner():
    registerSeniorityAwardsBannerClass(WDRSeniorityAwardsEventBanner)


def getWDRSeniorityAwardsEventBanner():
    banner = EventBannersContainer().getEventBanner(HANGAR_ALIASES.SENIORITY_AWARDS_EVENT_BANNER)
    return banner if isinstance(banner, WDRSeniorityAwardsEventBanner) else None


class WDRSeniorityAwardsEventBanner(Notifiable, SeniorityAwardsEventBanner):
    __oneTimeGiftController = dependency.descriptor(IOneTimeGiftController)

    def __init__(self):
        super(WDRSeniorityAwardsEventBanner, self).__init__()
        self.addNotificator(SimpleNotifier(self.__getTimeToUpdate, self._onUpdate))

    @classmethod
    def isBannerAvailable(cls):
        isBaseSeniorityBannerAvailable = super(WDRSeniorityAwardsEventBanner, cls).isBannerAvailable()
        return isBaseSeniorityBannerAvailable or cls.__oneTimeGiftController.isEntryPointEnabled

    @property
    def timerValue(self):
        return 0 if not self.__oneTimeGiftController.canReceiveWDRRewards or self.bannerState == EventBannerState.INACTIVE else max(self.__oneTimeGiftController.getEndTime() - time_utils.getServerUTCTime(), 0)

    @property
    def eventEndDate(self):
        return self.__oneTimeGiftController.getEndTime()

    @property
    def inProgressDescription(self):
        if self.__oneTimeGiftController.canReceiveWDRRewards:
            description = R.strings.hangar_event_banners.event.SeniorityAwardsEventBanner
            return backport.text(description.rewards.description())
        return super(WDRSeniorityAwardsEventBanner, self).inProgressDescription

    def createToolTipContent(self, event):
        return WDRSeniorityAwardsBannerTooltip()

    def onClick(self):
        if self._getState() != EventBannerState.IN_PROGRESS:
            pushOTGNotAvailableErrorNotification()
        else:
            showSeniorityAwards()

    def prepare(self):
        super(WDRSeniorityAwardsEventBanner, self).prepare()
        self.startNotification()

    def onAppear(self):
        if self._isVisible:
            return
        super(WDRSeniorityAwardsEventBanner, self).onAppear()
        self.__oneTimeGiftController.onEntryPointUpdated += self._onUpdate
        self.__oneTimeGiftController.onPlayerOTGStatusChanged += self._onUpdate
        self.__oneTimeGiftController.onSettingsChanged += self._onUpdate

    def onDisappear(self):
        if not self._isVisible:
            return
        self.__oneTimeGiftController.onEntryPointUpdated -= self._onUpdate
        self.__oneTimeGiftController.onPlayerOTGStatusChanged -= self._onUpdate
        self.__oneTimeGiftController.onSettingsChanged -= self._onUpdate
        self.stopNotification()
        super(WDRSeniorityAwardsEventBanner, self).onDisappear()

    def update(self, *_):
        if self.isBannerAvailable() and self._isVisible:
            EventBannersContainer().onBannerUpdate(self)
        else:
            self._eventsService.updateEntries()

    def _onUpdate(self, *_):
        self.update()

    def _getState(self):
        return EventBannerState.INACTIVE if not self.__oneTimeGiftController.isEntryPointActive else EventBannerState.IN_PROGRESS

    def __getTimeToUpdate(self):
        return self.timerValue
