# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/user_missions/presenters/hangar_banner_presenter.py
from __future__ import absolute_import
from gui.impl.lobby.user_missions.hangar_widget.event_banners.event_banners_container import EventBannersContainer
from gui.impl.lobby.user_missions.hangar_widget.plugins import IUserMissionPlugin
from gui.impl.lobby.user_missions.hangar_widget.services import IEventsService
from gui.impl.pub.view_component import ViewComponent
from gui.impl.gen import R
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.user_missions.ho_hangar_banner_model import HoHangarBannerModel
from holiday_ops.gui.impl.lobby.states import GladeFirState
from holiday_ops.gui.impl.lobby.user_missions.presenters.holiday_banner import HolidayEventBanner
from holiday_ops.helpers.ho_level_helper import HolidayOpsAtmospherePresenter
from holiday_ops.helpers.holiday_ops_helper import IS_ROMAN_NUMBERS_ALLOWED

class HangarBannerPresenter(ViewComponent[HoHangarBannerModel], IUserMissionPlugin):
    _PLUGIN_DESTROY_DELAY = 10
    __eventService = dependency.descriptor(IEventsService)

    def __init__(self):
        super(HangarBannerPresenter, self).__init__(model=HoHangarBannerModel)

    @property
    def viewModel(self):
        return self.getViewModel()

    @classmethod
    def startListening(cls):
        HolidayEventBanner.onVisibilityChanged += cls._onUpdate

    @classmethod
    def stopListening(cls):
        HolidayEventBanner.onVisibilityChanged -= cls._onUpdate

    @classmethod
    def getPathToResource(cls):
        return HoHangarBannerModel.PATH

    @classmethod
    def getDependencies(cls):
        return []

    @classmethod
    def getViewAlias(cls):
        return R.aliases.holiday_ops.user_missions.HangarBanner()

    @classmethod
    def isPluginEnabled(cls):
        return EventBannersContainer().getEventBanner(HolidayEventBanner.NAME).isVisible

    def _onLoading(self, *args, **kwargs):
        super(HangarBannerPresenter, self)._onLoading(*args, **kwargs)
        HolidayEventBanner.onUpdateFinished += self._onBannerUpdated
        with self.viewModel.transaction() as tx:
            tx.setName(HolidayEventBanner.NAME)
            tx.setIsRomanNumbersAllowed(IS_ROMAN_NUMBERS_ALLOWED)
            self._onBannerUpdated()

    def _finalize(self):
        super(HangarBannerPresenter, self)._finalize()
        HolidayEventBanner.onUpdateFinished -= self._onBannerUpdated

    def _onBannerUpdated(self):
        with self.viewModel.transaction() as tx:
            level = HolidayOpsAtmospherePresenter.getLevel()
            currentPoints, maxPoints = HolidayOpsAtmospherePresenter.getLevelProgress()
            tx.setLevel(level)
            tx.setCurrentPoints(currentPoints)
            tx.setMaxPoints(maxPoints)
            tx.setPosition(self._getBannerPosition())
            banner = EventBannersContainer().getEventBanner(HolidayEventBanner.NAME)
            banner.fillModel(tx)

    def _getBannerPosition(self):
        for index, entry in enumerate(self.__eventService.getEntries()):
            if entry.id == HolidayEventBanner.NAME:
                return index

    def _getEvents(self):
        return ((self.viewModel.onClick, self._onClick),)

    def _onClick(self):
        GladeFirState.goTo(instantly=False)
