# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/lobby/user_missions/hangar_widget/event_banners/seniority_awards_event_banner.py
from __future__ import absolute_import
from account_helpers import AccountSettings
from account_helpers.AccountSettings import SeniorityAwards
from gui import SystemMessages
from gui.Scaleform.genConsts.HANGAR_ALIASES import HANGAR_ALIASES
from gui.impl import backport
from gui.impl.gen import R
from gui.impl.gen.view_models.views.lobby.user_missions.constants.event_banner_state import EventBannerState
from gui.impl.lobby.user_missions.hangar_widget.event_banners.event_banners_container import EventBannersContainer
from gui.impl.lobby.user_missions.hangar_widget.event_banners.standard_event_banner import StandardEventBanner
from gui.impl.lobby.user_missions.hangar_widget.services import IEventsService
from gui.impl.lobby.user_missions.tooltips.seniority_awards_banner_tooltip import SeniorityAwardsBannerTooltip
from gui.shared.event_dispatcher import showSeniorityAwards
from gui.shared.notifications import NotificationPriorityLevel
from helpers import dependency
from skeletons.gui.game_control import ISeniorityAwardsController
_INTRO_BORDER_COLOR = '#D47962'
_ACTIVE_STATES = (EventBannerState.INTRO, EventBannerState.IN_PROGRESS)

def showEntryPointUnavailableError():
    SystemMessages.pushMessage(text=backport.text(R.strings.system_messages.seniority_awards.entry_point_unavailable()), type=SystemMessages.SM_TYPE.ErrorSimple, priority=NotificationPriorityLevel.MEDIUM)


class SeniorityAwardsEventBanner(StandardEventBanner):
    NAME = HANGAR_ALIASES.SENIORITY_AWARDS_EVENT_BANNER
    _eventsService = dependency.descriptor(IEventsService)
    _seniorityCtrl = dependency.descriptor(ISeniorityAwardsController)

    def __init__(self):
        super(SeniorityAwardsEventBanner, self).__init__()
        self._state = ''
        self._playAppearAnim = False

    @classmethod
    def isBannerAvailable(cls):
        return cls._seniorityCtrl.isEntryPointEnabled

    @property
    def bannerState(self):
        return self._state

    @property
    def borderColor(self):
        return _INTRO_BORDER_COLOR if self._state == EventBannerState.INTRO else ''

    @property
    def introDescription(self):
        return self.inProgressDescription

    @property
    def inProgressDescription(self):
        description = R.strings.hangar_event_banners.event.SeniorityAwardsEventBanner
        return backport.text(description.rewards.description()) if self._hasRewardsToClaim() else backport.text(description.coins.description())

    @property
    def title(self):
        return backport.text(R.strings.hangar_event_banners.event.SeniorityAwardsEventBanner.title())

    @property
    def playAppearAnim(self):
        return self._playAppearAnim

    def createToolTipContent(self, event):
        return SeniorityAwardsBannerTooltip()

    def prepare(self):
        self._state = self._getState()
        self._playAppearAnim = False
        if self._state not in _ACTIVE_STATES:
            return
        if not self.__isBannerSettingSet(SeniorityAwards.IS_BANNER_FIRST_APPEARANCE_SEEN):
            self._playAppearAnim = True
            self.__setBannerSetting(SeniorityAwards.IS_BANNER_FIRST_APPEARANCE_SEEN)

    def onClick(self):
        if self._state == EventBannerState.INACTIVE:
            showEntryPointUnavailableError()
            return
        if self._state not in _ACTIVE_STATES:
            return
        if self._state == EventBannerState.INTRO:
            self.__setBannerSetting(SeniorityAwards.FIRST_BANNER_ENTERING_MADE)
        showSeniorityAwards()

    def onAppear(self):
        if self._isVisible:
            return
        super(SeniorityAwardsEventBanner, self).onAppear()
        self._seniorityCtrl.onUpdated += self._onUpdate
        self._seniorityCtrl.onBalanceUpdated += self._onUpdate
        self._seniorityCtrl.onEntryPointUpdated += self._onUpdate
        self._seniorityCtrl.onVehicleSelectionChanged += self._onUpdate

    def onDisappear(self):
        if not self._isVisible:
            return
        super(SeniorityAwardsEventBanner, self).onDisappear()
        self._seniorityCtrl.onUpdated -= self._onUpdate
        self._seniorityCtrl.onBalanceUpdated -= self._onUpdate
        self._seniorityCtrl.onEntryPointUpdated -= self._onUpdate
        self._seniorityCtrl.onVehicleSelectionChanged -= self._onUpdate

    def _onUpdate(self, *_):
        if self.isBannerAvailable():
            EventBannersContainer().onBannerUpdate(self)
        else:
            self._eventsService.updateEntries()

    def _getState(self):
        if not self._seniorityCtrl.isEntryPointActive:
            return EventBannerState.INACTIVE
        return EventBannerState.INTRO if not self.__isBannerSettingSet(SeniorityAwards.FIRST_BANNER_ENTERING_MADE) else EventBannerState.IN_PROGRESS

    def __isBannerSettingSet(self, settingName):
        settings = AccountSettings.getSettings(SeniorityAwards.SETTINGS)
        return self._seniorityCtrl.config.eventPrefix in settings.get(settingName, set())

    def __setBannerSetting(self, settingName):
        settings = AccountSettings.getSettings(SeniorityAwards.SETTINGS)
        settings[settingName].add(self._seniorityCtrl.config.eventPrefix)
        AccountSettings.setSettings(SeniorityAwards.SETTINGS, settings)

    def _hasRewardsToClaim(self):
        return not self._seniorityCtrl.isRewardReceived or self._seniorityCtrl.isVehicleSelectionAvailable
