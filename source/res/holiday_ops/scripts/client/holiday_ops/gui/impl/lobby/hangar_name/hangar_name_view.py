# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/hangar_name/hangar_name_view.py
from __future__ import absolute_import
import random
import BigWorld
import wg_async as future_async
from frameworks.wulf import ViewSettings, WindowFlags, WindowLayer
from gui import SystemMessages
from gui.SystemMessages import SM_TYPE
from gui.impl import backport
from gui.impl.gen import R
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundsManager, HolidayOpsSoundEvents
from gui.impl.pub import ViewImpl
from gui.impl.pub.dialog_window import DialogButtons
from gui.impl.pub.lobby_window import LobbyWindow
from gui.shared.notifications import NotificationPriorityLevel
from gui.shared.utils import decorators
from gui.shared.view_helpers.blur_manager import CachedBlur
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.hangar_name_view_model import HangarNameViewModel, TypeView
from holiday_ops.gui.impl.lobby.dialogs.dialogs import showHangarNameChangeConfirmDialog
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from holiday_ops.processor import SetHangarNameProcessor
from holiday_ops.skeletons.game_control import IHolidayOpsTutorialController, IHolidayOpsController
from holiday_ops_common.configs.general_config import GeneralConfig
from skeletons.gui.game_control import IOverlayController

class HangarNameView(ViewImpl):
    __overlay = dependency.descriptor(IOverlayController)
    __hoTutorial = dependency.descriptor(IHolidayOpsTutorialController)
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, layoutID, typeView, isFlybyCamera):
        settings = ViewSettings(layoutID)
        settings.model = HangarNameViewModel()
        super(HangarNameView, self).__init__(settings)
        self.__typeView = typeView
        self.__isFlybyCamera = isFlybyCamera
        self.__titleId, self.__descriptionId = GeneralConfig.parseHangarNameMask(self.__hoController.getHangarNameMask())
        self.__blur = None
        self.__worldDrawEnabled = BigWorld.worldDrawEnabled()
        if not self.__isFlybyCamera:
            self.__setCameraToOverview()
        return

    @property
    def viewModel(self):
        return super(HangarNameView, self).getViewModel()

    def _finalize(self):
        self.__overlay.setOverlayState(False)
        if self.__blur is not None:
            self.__blur.fini()
            self.__blur = None
        BigWorld.worldDrawEnabled(self.__worldDrawEnabled)
        super(HangarNameView, self)._finalize()
        return

    def _getEvents(self):
        return ((self.viewModel.onChangeAll, self.__onChangeAll),
         (self.viewModel.onChangeTitle, self.__onChangeTitle),
         (self.viewModel.onChangeDescription, self.__onChangeDescription),
         (self.viewModel.onSubmitName, self.__onSubmitName),
         (self.viewModel.onKeepName, self.__onKeepName),
         (self.viewModel.onCloseWelcomeScreen, self.__onCloseWelcomeScreen),
         (self.viewModel.onCloseChangeNameScreen, self.__onCloseChangeNameScreen),
         (self.__hoController.onStateChanged, self.__onEventStateChanged),
         (self.__hoTutorial.onFlybyFinished, self.__onFlybyFinished))

    def _onLoading(self, *args, **kwargs):
        super(HangarNameView, self)._onLoading(*args, **kwargs)
        with self.viewModel.transaction() as tx:
            tx.setTypeView(self.__typeView)
            tx.setIsCameraFlyby(self.__isFlybyCamera)
            tx.hangarName.setTitle(self.__titleId)
            tx.hangarName.setDescription(self.__descriptionId)

    def _onLoaded(self, *args, **kwargs):
        super(HangarNameView, self)._onLoaded(*args, **kwargs)
        if not self.__isFlybyCamera:
            HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.CITY_NAME_SELECTING_ENTER)

    def __onChangeAll(self):
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.CHANGE_CITY_NAME)
        self.__updateTitleId()
        self.__updateDescriptionId()

    def __onChangeTitle(self):
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.CHANGE_CITY_NAME)
        self.__updateTitleId()

    def __onChangeDescription(self):
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.CHANGE_CITY_NAME)
        self.__updateDescriptionId()

    def __updateTitleId(self):
        self.__titleId = random.randint(1, getHOGeneralConfig().getMaxNameTitleID())
        with self.viewModel.transaction() as tx:
            tx.hangarName.setTitle(self.__titleId)
        self.__checkChanges()

    def __updateDescriptionId(self):
        self.__descriptionId = random.randint(1, getHOGeneralConfig().getMaxNameDescriptionID())
        with self.viewModel.transaction() as tx:
            tx.hangarName.setDescription(self.__descriptionId)
        self.__checkChanges()

    def __checkChanges(self):
        nameID, descID = GeneralConfig.parseHangarNameMask(self.__hoController.getHangarNameMask())
        self.viewModel.setHasChanges(self.__titleId != nameID or self.__descriptionId != descID)

    def __onSubmitName(self):
        self.__setName(self.__titleId, self.__descriptionId, self.viewModel.getHasChanges())

    def __onKeepName(self):
        self.__setName(*GeneralConfig.parseHangarNameMask(self.__hoController.getHangarNameMask()))

    @future_async.wg_async
    def __setName(self, nameID, descID, hasChanges=False):
        self.viewModel.setIsHidden(True)
        dialogResult = yield showHangarNameChangeConfirmDialog(parent=self.getParentWindow(), nameID=nameID, descID=descID, hasChanges=hasChanges)
        self.viewModel.setIsHidden(False)
        if dialogResult is not None and dialogResult.result == DialogButtons.SUBMIT:
            self.__applyName(nameID, descID)
            self.__hoTutorial.resetCameraToObject()
            self.destroyWindow()
        return

    @decorators.adisp_process('holidayOps/hangarNameDialog')
    def __applyName(self, nameID, descID):
        result = yield SetHangarNameProcessor(nameID, descID).request()
        if result.success:
            SystemMessages.pushMessage(backport.text(R.strings.holiday_ops.notification.cityNameChanged()), type=SM_TYPE.InformationHeader, priority=NotificationPriorityLevel.MEDIUM, messageData={'header': backport.text(R.strings.holiday_ops.notification.cityNameChanged.header())})
        else:
            SystemMessages.pushMessage(backport.text(R.strings.holiday_ops.notification.cityNameChanged.error()), type=SM_TYPE.ErrorSimple, priority=NotificationPriorityLevel.MEDIUM)

    def __onCloseWelcomeScreen(self):
        self.__hoTutorial.markNameSelected()
        self.destroyWindow()

    def __onCloseChangeNameScreen(self):
        self.__hoTutorial.resetCameraToObject()
        self.destroyWindow()

    def __onEventStateChanged(self):
        if not self.__hoController.isEnabled():
            self.destroyWindow()

    def __onFlybyFinished(self):
        self.viewModel.setIsCameraFlyby(False)
        self.__setCameraToTop()
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.CITY_NAME_SELECTING_ENTER)

    def __setCameraToTop(self):
        self.__setupCameraView(self.__hoTutorial.moveCameraToTop)

    def __setCameraToOverview(self):
        self.__setupCameraView(self.__hoTutorial.moveCameraToOverview)

    def __setupCameraView(self, cameraMoveFunc):
        self.__worldDrawEnabled = BigWorld.worldDrawEnabled()
        BigWorld.worldDrawEnabled(True)
        cameraMoveFunc()
        self.__setBlur()

    def __setBlur(self):
        self.__overlay.setOverlayState(True)
        self.__blur = CachedBlur(enabled=True, ownLayer=WindowLayer.OVERLAY - 1)


class HangarNameViewWindow(LobbyWindow):

    def __init__(self, typeView=TypeView.WELCOME, isFlybyCamera=False):
        super(HangarNameViewWindow, self).__init__(wndFlags=WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN, content=HangarNameView(R.views.holiday_ops.mono.holiday_ops.hangar_name(), typeView, isFlybyCamera), layer=WindowLayer.OVERLAY)
