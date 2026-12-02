# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/surprise_gift_view/surprise_gift_view.py
from __future__ import absolute_import
import typing
import BigWorld
from CurrentVehicle import g_currentVehicle
from debug_utils import LOG_DEBUG
from frameworks.wulf import ViewSettings, WindowLayer, WindowFlags
from gui.impl.gen.resources import R
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundsManager, HolidayOpsSoundEvents
from gui.impl.pub import ViewImpl
from gui.impl.pub.lobby_window import LobbyWindow
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.surprise_gift_view_model import SurpriseGiftViewModel
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from holiday_ops.skeletons.game_control import IHolidayOpsController
from shared_utils import first
from skeletons.gui.server_events import IEventsCache
from skeletons.gui.shared import IItemsCache
from vehicle_systems.stricted_loading import makeCallbackWeak
if typing.TYPE_CHECKING:
    from gui.server_events.event_items import Quest

class SurpriseGiftView(ViewImpl):
    __slots__ = ('__surpriseToken',)
    __eventsCache = dependency.descriptor(IEventsCache)
    __itemsCache = dependency.descriptor(IItemsCache)
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.surprise_gift_view())
        settings.model = SurpriseGiftViewModel()
        settings.args = args
        settings.kwargs = kwargs
        self.__surpriseToken = getHOGeneralConfig().getSurpriseToken()
        super(SurpriseGiftView, self).__init__(settings)

    @property
    def viewModel(self):
        return super(SurpriseGiftView, self).getViewModel()

    def _getEvents(self):
        events = super(SurpriseGiftView, self)._getEvents()
        return events + ((self.viewModel.onGoToHangar, self.__closeWindow), (self.__hoController.onStateChanged, self.__onEventStateChanged))

    def _onLoading(self, *args, **kwargs):
        self._update()
        HolidayOpsSoundsManager.setOverlayState(True)
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.CELEBRITY_SCREEN_REWARD)
        super(SurpriseGiftView, self)._onLoading(*args, **kwargs)

    def _finalize(self):
        self.__surpriseToken = None
        HolidayOpsSoundsManager.setOverlayState(False)
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.CELEBRITY_SCREEN_REWARD_EXIT)
        super(SurpriseGiftView, self)._finalize()
        return

    def _update(self):
        tokenQuest = self.__getSurpriseTokenQuest()
        if tokenQuest is None:
            LOG_DEBUG('TokenQuest is not exists', self.__surpriseToken)
            self.destroyWindow()
        else:
            vehicleCD = self.__getVehicleCD(self.__getSurpriseTokenQuest())
            with self.viewModel.transaction() as model:
                model.setDescription(tokenQuest.getDescription())
                model.setVehicleName(self.__getVehicleName(vehicleCD))
        return

    def __isSurpriseQuest(self, quest):
        questId = quest if isinstance(quest, str) else quest.getID()
        return questId.startswith(self.__surpriseToken)

    def __getSurpriseTokenQuest(self):
        quests = self.__eventsCache.getAllQuests(self.__isSurpriseQuest)
        return quests.get(self.__surpriseToken)

    def __closeWindow(self):
        vehicleCD = self.__getVehicleCD(self.__getSurpriseTokenQuest())
        if vehicleCD is not None:
            BigWorld.callback(1.0, makeCallbackWeak(g_currentVehicle.selectVehicleByCD, vehicleCD=vehicleCD))
        self.destroyWindow()
        return

    @staticmethod
    def __getVehicleCD(tokenQuestRewards):
        vehicleCD = None
        vehicleData = tokenQuestRewards.getBonuses('vehicles', [])
        if vehicleData:
            vehicleCD = first(first(vehicleData).getValue())
        return vehicleCD

    def __getVehicleName(self, vehicleCD):
        return self.__itemsCache.items.getItemByCD(vehicleCD).userName

    def __onEventStateChanged(self):
        if not self.__hoController.isEnabled():
            self.destroyWindow()


class SurpriseGiftWindow(LobbyWindow):

    def __init__(self):
        super(SurpriseGiftWindow, self).__init__(wndFlags=WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN, content=SurpriseGiftView(), layer=WindowLayer.OVERLAY)
