# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/user_missions/presenters/intro_presenter.py
from __future__ import absolute_import
from frameworks.wulf import ViewModel
from helpers import dependency
from account_helpers.AccountSettings import HolidayOps
from gui.impl.pub.view_component import ViewComponent
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops.helpers.holiday_ops_helper import getHolidayOpsSetting, setHolidayOpsSetting
from holiday_ops.gui.shared.event_dispatcher import showHOResourcesIntro
from skeletons.gui.game_control import IWinbackController

class IntroPresenter(ViewComponent[ViewModel]):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __winbackController = dependency.descriptor(IWinbackController)

    def __init__(self):
        super(IntroPresenter, self).__init__(model=ViewModel)

    def _onLoading(self, *args, **kwargs):
        super(IntroPresenter, self)._onLoading(*args, **kwargs)
        self.__update()

    def _getEvents(self):
        return ((self.__hoController.onStateChanged, self.__update),)

    def __update(self):
        if self.__hoController.isEnabled() and not getHolidayOpsSetting(HolidayOps.HO_DAILY_QUESTS_VISITED) and not self.__winbackController.isProgressionAvailable():
            showHOResourcesIntro()
            setHolidayOpsSetting(HolidayOps.HO_DAILY_QUESTS_VISITED, True)
