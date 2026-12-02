# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/game_control/ho_tutorial_controller.py
from __future__ import absolute_import
import logging
import typing
import BigWorld
import CGF
from account_helpers.settings_core.settings_constants import NewYearStorageKeys
from cgf_components import hangar_camera_manager
from Event import Event, EventManager
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundsManager, HolidayOpsSoundEvents
from gui.shared.lock_overlays import lockNotificationManager
from helpers import dependency
from holiday_ops.gui.ho_constants import HO_TUTORIAL_NOTIFICATION_LOCK_KEY, HOObjects
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.hangar_name_view_model import TypeView
from holiday_ops.gui.shared.event_dispatcher import showHOHangarNameSelectionWindow
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from holiday_ops.helpers.navigation import HolidayOpsNavigation
from holiday_ops.skeletons.game_control import IHolidayOpsTutorialController, IHolidayOpsController
from shared_utils import nextTick
from skeletons.account_helpers.settings_core import ISettingsCore
from skeletons.gui.game_control import IOverlayController
from skeletons.gui.impl import IGuiLoader
from skeletons.gui.shared import IItemsCache
from skeletons.gui.shared.utils import IHangarSpace
from story_mode.skeletons.story_mode_controller import IStoryModeController
if typing.TYPE_CHECKING:
    from typing import Tuple, Callable
_logger = logging.getLogger(__name__)
_INTRO_CAMERA_START = 'Camera_Intro'
_INTRO_CAMERA_END = 'Camera_Intro_End'
_INTRO_CAMERAS = (_INTRO_CAMERA_START, _INTRO_CAMERA_END)

def lockNotifications():
    lockNotificationManager(lock=True, postponeActive=True, source=HO_TUTORIAL_NOTIFICATION_LOCK_KEY)


def unlockNotifications():
    lockNotificationManager(lock=False, releasePostponed=True, source=HO_TUTORIAL_NOTIFICATION_LOCK_KEY)


class HolidayOpsTutorialController(IHolidayOpsTutorialController):
    _hangarSpace = dependency.descriptor(IHangarSpace)
    _overlay = dependency.descriptor(IOverlayController)
    _hoController = dependency.descriptor(IHolidayOpsController)
    _settingsCore = dependency.descriptor(ISettingsCore)
    _itemsCache = dependency.descriptor(IItemsCache)
    _guiLoader = dependency.descriptor(IGuiLoader)
    _storyModeCtrl = dependency.descriptor(IStoryModeController)

    def __init__(self):
        super(HolidayOpsTutorialController, self).__init__()
        self.__wasStarted = False
        self.__inProgress = False
        self.__isStartScheduled = False
        self.__activeCameras = 0
        self.__wasOnlineWhenEventStarted = False
        self.__cameraSwitchNeeded = True
        self.__stateBeforeOverview = None
        self.__em = EventManager()
        self.onIntroEnd = Event(self.__em)
        self.onFlybyFinished = Event(self.__em)
        return

    def moveCameraToTop(self):
        self.__switchByCameraName(_INTRO_CAMERA_END)

    def moveCameraToOverview(self):
        cameraManager = self._cameraManager
        if cameraManager is not None:
            self.__stateBeforeOverview = (cameraManager.getCurrentCameraName(), HolidayOpsNavigation.getCurrentObject())
            HolidayOpsNavigation.setObject(HOObjects.TOWN)
        self.__switchByCameraName(HOObjects.TOWN)
        return

    def __switchByCameraName(self, cameraName):
        if self._cameraManager is None:
            return
        else:
            self._cameraManager.switchByCameraName(cameraName, instantly=True)
            return

    def resetCameraToObject(self):
        cameraName = None
        if self.__stateBeforeOverview is not None:
            cameraName, objectName = self.__stateBeforeOverview
            self.__stateBeforeOverview = None
            HolidayOpsNavigation.setObject(objectName)
        cameraName = cameraName or HolidayOpsNavigation.getCurrentObject()
        if cameraName is not None:
            self._cameraManager.switchByCameraName(cameraName)
        else:
            self._cameraManager.switchToTank()
        unlockNotifications()
        return

    def markNameSelected(self):
        self.__setHangarNameSetToken()
        self._settingsCore.serverSettings.saveInNewYearStorage({NewYearStorageKeys.NY_INTRO_SHOWN: True})
        self.__inProgress = False
        self.onIntroEnd()
        self.onIntroEnd.clear()
        if self.__cameraSwitchNeeded:
            self._cameraManager.switchToTank()
        unlockNotifications()

    def onConnected(self):
        super(HolidayOpsTutorialController, self).onConnected()
        self.__subscribe(self.__getEvents())

    def onDisconnected(self):
        self.__unsubscribe(self.__getEvents())
        if self.__wasStarted:
            unlockNotifications()
            self._overlay.setOverlayState(False)
        self.__inProgress = False
        self.__wasStarted = False
        self.__isStartScheduled = False
        self.__activeCameras = 0
        self.__wasOnlineWhenEventStarted = False
        self.__cameraSwitchNeeded = True
        self.__stateBeforeOverview = None
        self.__em.clear()
        return

    def onAvatarBecomePlayer(self):
        if not self._storyModeCtrl.isOnboarding:
            self.__wasOnlineWhenEventStarted = True

    def inProgress(self):
        return self.__inProgress

    def startIntro(self, cameraSwitchNeeded=True):
        self.__updateState()
        self.__cameraSwitchNeeded = cameraSwitchNeeded

    def canStartTutorial(self):
        if not self._hoController.isEnabled() or self._overlay.isActive:
            return False
        elif not self._hangarSpace.spaceInited:
            return False
        elif not self._isHolidayOpsSpace():
            return False
        elif self._cameraManager is None:
            return False
        else:
            if self._settingsCore.serverSettings.getNewYearStorage().get(NewYearStorageKeys.NY_INTRO_SHOWN, False):
                hangarNameSetToken = getHOGeneralConfig().getHangarNameSetToken()
                if self._itemsCache.items.tokens.isTokenAvailable(hangarNameSetToken):
                    return False
            return True

    @property
    def _cameraManager(self):
        return CGF.getSystem(self._hangarSpace.spaceID, hangar_camera_manager.HangarCameraSystem) if self._hangarSpace.spaceID is not None else None

    def _isHolidayOpsSpace(self):
        return 'newyear' in self._hangarSpace.spacePath

    def __startTutorial(self):
        self.__isStartScheduled = False
        lockNotifications()
        self._overlay.setOverlayState(True)
        self._cameraManager.switchByCameraName(_INTRO_CAMERA_START, instantly=True)
        nextTick(self.__startTutorialIntroFlyby)()

    def __startTutorialIntroFlyby(self):
        self._cameraManager.switchByCameraName(_INTRO_CAMERA_END, instantly=False)
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.TUTORIAL_START)
        self.__subscribe(self.__getCameraEvents())
        self.__wasStarted = True
        self.__inProgress = True
        showHOHangarNameSelectionWindow(TypeView.WELCOME, True)

    def __setHangarNameSetToken(self):
        hangarNameSetToken = getHOGeneralConfig().getHangarNameSetToken()
        if not self._itemsCache.items.tokens.isTokenAvailable(hangarNameSetToken):
            BigWorld.player().requestSingleToken(hangarNameSetToken)

    def __onSpaceCreate(self):
        self.__subscribe(self.__getCameraInitializeEvents())
        for cameraName in _INTRO_CAMERAS:
            if self._cameraManager and self._cameraManager.isCameraAdded(cameraName):
                self.__activeCameras += 1

        if self.__activeCameras == len(_INTRO_CAMERAS) and not self.__wasOnlineWhenEventStarted:
            self.__updateState()

    def __onSpaceDestroy(self, _):
        self.__activeCameras = 0
        self.__unsubscribe(self.__getCameraInitializeEvents())

    def __onNewCameraAdded(self, cameraName):
        if cameraName not in _INTRO_CAMERAS:
            return
        self.__activeCameras += 1
        if self.__activeCameras == len(_INTRO_CAMERAS) and not self.__wasOnlineWhenEventStarted:
            self.__updateState()

    def __updateState(self):
        if self.__isStartScheduled:
            return
        if self.canStartTutorial():
            self.__isStartScheduled = True
            nextTick(self.__startTutorial)()

    def __onCameraSwitched(self, cameraName):
        if not self.__wasStarted or cameraName != _INTRO_CAMERA_END:
            return
        self.__unsubscribe(self.__getCameraEvents())
        self.onFlybyFinished()

    def __onEventStateChanged(self):
        if not self._hoController.isEnabled():
            self.__onInterrupt()
        elif not self.__wasStarted:
            self.__wasOnlineWhenEventStarted = True

    def __onInterrupt(self):
        if self.__wasStarted and self.__inProgress:
            self.__inProgress = False
            if self._cameraManager:
                self._cameraManager.switchToTank()
            self._overlay.setOverlayState(False)
            unlockNotifications()

    @staticmethod
    def __subscribe(handlers):
        for event, handler in handlers:
            event += handler

    @staticmethod
    def __unsubscribe(handlers):
        for event, handler in handlers:
            event -= handler

    def __getCameraEvents(self):
        events = tuple()
        if self._cameraManager:
            events += ((self._cameraManager.onCameraSwitched, self.__onCameraSwitched),)
        return events

    def __getCameraInitializeEvents(self):
        events = tuple()
        if self._cameraManager:
            events += ((self._cameraManager.onNewCameraAdded, self.__onNewCameraAdded),)
        return events

    def __getEvents(self):
        events = tuple()
        if self._hangarSpace:
            events += ((self._hangarSpace.onSpaceCreate, self.__onSpaceCreate),)
            events += ((self._hangarSpace.onSpaceDestroy, self.__onSpaceDestroy),)
        if self._hoController:
            events += ((self._hoController.onStateChanged, self.__onEventStateChanged),)
        return events
