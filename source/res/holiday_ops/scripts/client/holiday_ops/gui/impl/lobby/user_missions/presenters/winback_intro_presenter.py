# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/user_missions/presenters/winback_intro_presenter.py
from __future__ import absolute_import
from constants import DAILY_QUESTS_CONFIG
from frameworks.wulf import ViewModel
from gui.impl.pub.view_component import ViewComponent
from gui.server_events.events_helpers import dailyQuestsSortFunc
from helpers import dependency
from holiday_ops.constants import HO_RANDOM_RESOURCE
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import PluginPath
from holiday_ops.skeletons.game_control import IHolidayOpsController
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.server_events import IEventsCache

class WinbackIntroPresenter(ViewComponent[ViewModel]):
    __eventsCache = dependency.descriptor(IEventsCache)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __lobbyContext = dependency.descriptor(ILobbyContext)

    def __init__(self):
        self.__hasNYResourcesReward = False
        super(WinbackIntroPresenter, self).__init__(model=ViewModel)

    def _onLoading(self, *args, **kwargs):
        super(WinbackIntroPresenter, self)._onLoading(*args, **kwargs)
        self.__onDailyQuestsChanged()
        self.__update()

    def _getEvents(self):
        return ((self.__hoController.onStateChanged, self.__update), (self.__lobbyContext.getServerSettings().onServerSettingsChange, self.__onServerSettingsChanged))

    def __onServerSettingsChanged(self, diff=None):
        diff = diff or {}
        if DAILY_QUESTS_CONFIG in diff:
            self.__onDailyQuestsChanged()

    def __onDailyQuestsChanged(self):
        quests = sorted(self.__eventsCache.getDailyQuests().values(), key=dailyQuestsSortFunc)
        self.__hasNYResourcesReward = any((bonus.getName() == HO_RANDOM_RESOURCE for quest in quests for bonus in quest.getBonuses()))

    def __update(self):
        parentView = self.getParentView()
        if parentView and self.__hoController.isEnabled() and self.__hasNYResourcesReward:
            parentView.viewModel.setBackgroundPlugin(PluginPath.BACKGROUND.value)
            parentView.viewModel.setDailyQuestsPlugin(PluginPath.DAILYQUESTS.value)
