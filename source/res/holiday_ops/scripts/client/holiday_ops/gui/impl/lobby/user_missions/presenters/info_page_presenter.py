# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/user_missions/presenters/info_page_presenter.py
from __future__ import absolute_import
from frameworks.wulf import ViewModel
from gui.impl.pub.view_component import ViewComponent
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import PluginPath
from holiday_ops.skeletons.game_control import IHolidayOpsController
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.server_events import IEventsCache

class InfoPagePresenter(ViewComponent[ViewModel]):
    __eventsCache = dependency.descriptor(IEventsCache)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __lobbyContext = dependency.descriptor(ILobbyContext)

    def __init__(self):
        self.__hasNYResourcesReward = False
        super(InfoPagePresenter, self).__init__(model=ViewModel)

    def _onLoading(self, *args, **kwargs):
        super(InfoPagePresenter, self)._onLoading(*args, **kwargs)
        self.__update()

    def _getEvents(self):
        return ((self.__hoController.onStateChanged, self.__update),)

    def __update(self):
        parentView = self.getParentView()
        if parentView and self.__hoController.isEnabled():
            parentView.viewModel.setStandardBlockPlugin(PluginPath.INFOPAGE.value)
