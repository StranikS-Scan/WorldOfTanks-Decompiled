# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/reward/ho_pet_reward.py
from __future__ import absolute_import
import BigWorld
import Windowing
from frameworks.wulf import ViewSettings, WindowLayer, Array, WindowFlags
from frameworks.wulf.view.array import fillStringsArray
from gui.impl.gen import R
from gui.impl.lobby.pet_system.states import PetStorageState
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundsManager
from gui.impl.pub import ViewImpl
from gui.impl.pub.lobby_window import LobbyNotificationWindow
from gui.pet_system.pet_item_helper import PetItem, PromoPetItem
from helpers import dependency
from holiday_ops.gui.ho_constants import EnvironmentState
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.reward.ho_pet_reward_view_model import HoPetRewardViewModel
from holiday_ops.gui.impl.lobby.reward.reward_video_handler import PetRewardVideoStartStopHandler
from holiday_ops.skeletons.game_control import IHolidayOpsController
from pet_system_common import pet_constants
from skeletons.connection_mgr import IConnectionManager
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.pet_system import IPetSystemController

class HOPetRewardView(ViewImpl):
    __lobbyContext = dependency.descriptor(ILobbyContext)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __petController = dependency.descriptor(IPetSystemController)
    __connectionMgr = dependency.descriptor(IConnectionManager)

    def __init__(self, *args):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.pet_reward_view())
        settings.model = HoPetRewardViewModel()
        settings.args = args
        super(HOPetRewardView, self).__init__(settings)
        self.__petID = None
        self.__isWorldDrawDisabled = False
        self._videoStartStopHandler = PetRewardVideoStartStopHandler()
        return

    def _initialize(self, *args):
        super(HOPetRewardView, self)._initialize(*args)
        if BigWorld.worldDrawEnabled():
            self.__isWorldDrawDisabled = True
            BigWorld.worldDrawEnabled(False)
        HolidayOpsSoundsManager.setOverlayState(True)
        Windowing.addWindowAccessibilitynHandler(self._onWindowAccessibilityChanged)
        with self.viewModel.transaction() as model:
            model.setIsViewAccessible(Windowing.isWindowAccessible())

    def _finalize(self):
        HolidayOpsSoundsManager.setOverlayState(False)
        Windowing.removeWindowAccessibilityHandler(self._onWindowAccessibilityChanged)
        self._videoStartStopHandler.onVideoDone()
        self._videoStartStopHandler = None
        if self.__isWorldDrawDisabled and self.__connectionMgr.isConnected():
            BigWorld.worldDrawEnabled(True)
        super(HOPetRewardView, self)._finalize()
        return

    @property
    def viewModel(self):
        return super(HOPetRewardView, self).getViewModel()

    def _onLoading(self, petID):
        self.__petID = petID
        super(HOPetRewardView, self)._onLoading()
        self.update(self.__petID)

    def _getEvents(self):
        events = super(HOPetRewardView, self)._getEvents()
        return events + ((self.viewModel.onGoToPetDen, self.__onGoToPetDen),
         (self.viewModel.onVideoStarted, self._onVideoStarted),
         (self.viewModel.onVideoStopped, self._onVideoStopped),
         (self.__hoController.onStateChanged, self.__onEventStateChanged),
         (self.__lobbyContext.getServerSettings().onServerSettingsChange, self.__onServerSettingsChanged))

    def update(self, petID):
        bonusesStrList = PromoPetItem.getPetBenefits(petID)
        bonuses = Array()
        fillStringsArray(bonusesStrList, bonuses)
        environmentState = self.__hoController.getEnvironmentState()
        with self.viewModel.transaction() as model:
            model.setPetNameID(PetItem.getDefaultNameId(petID))
            model.setBreedName(PetItem.getPetBreed(petID))
            model.setPromotionBonuses(bonuses)
            model.setIsDayHangar(environmentState == EnvironmentState.DAY)
            model.setIsPetDenAvailable(self.__petController.isEnabled)

    def updatePetDenAvailability(self):
        with self.viewModel.transaction() as model:
            model.setIsPetDenAvailable(self.__petController.isEnabled)

    def __onGoToPetDen(self):
        PetStorageState.goTo(ctx={'petID': self.__petID})
        self.destroyWindow()

    def _onVideoStarted(self):
        environmentState = self.__hoController.getEnvironmentState()
        self._videoStartStopHandler.onVideoStart(environmentState == EnvironmentState.DAY)

    def _onVideoStopped(self):
        self._videoStartStopHandler.onVideoDone()

    def _onWindowAccessibilityChanged(self, isWindowAccessible):
        self._videoStartStopHandler.setIsNeedPause(not isWindowAccessible)
        self.viewModel.setIsViewAccessible(isWindowAccessible)

    def __onEventStateChanged(self):
        if not self.__hoController.isEnabled():
            self.destroyWindow()

    def __onServerSettingsChanged(self, diff):
        if pet_constants.PETS_SYSTEM_CONFIG in diff:
            if self.__petController.isEnabled:
                self.updatePetDenAvailability()
            else:
                self.destroyWindow()


class HOPetRewardWindow(LobbyNotificationWindow):

    def __init__(self, petID):
        super(HOPetRewardWindow, self).__init__(wndFlags=WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN, content=HOPetRewardView(petID), layer=WindowLayer.OVERLAY)
        self.__args = (petID,)

    def isParamsEqual(self, *args):
        return self.__args == args
