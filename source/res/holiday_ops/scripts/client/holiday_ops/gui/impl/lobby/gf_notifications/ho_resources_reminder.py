# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/ho_resources_reminder.py
from __future__ import absolute_import
from past.builtins import unicode
from adisp import adisp_process, adisp_async
from frameworks.wulf.gui_constants import ViewStatus
from gui.shared import g_eventBus, events as events_constants
from helpers import dependency
from holiday_ops.gui.ho_constants import HOObjects, HOWidgetTopMenu
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_resources_reminder_model import HoResourcesReminderModel, reminderType
from holiday_ops.gui.impl.lobby.gf_notifications.ho_notification import HONotification
from holiday_ops.gui.impl.lobby.gf_notifications.notifications_utils import isAcceptableState
from holiday_ops.gui.impl.lobby.states import FriendsState
from holiday_ops.helpers.navigation import HolidayOpsNavigation
from holiday_ops.skeletons.game_control import IFriendServiceController
reminderReverseMapper = {reminderType.PERSONAL.value: reminderType.PERSONAL,
 reminderType.FRIENDS.value: reminderType.FRIENDS,
 reminderType.FINDFRIENDS.value: reminderType.FINDFRIENDS}

class HOResourcesReminder(HONotification):
    __friendsService = dependency.descriptor(IFriendServiceController)

    def __init__(self, resId, *args, **kwargs):
        model = HoResourcesReminderModel()
        super(HOResourcesReminder, self).__init__(resId, model, *args, **kwargs)
        self.__data = self._getPayload()
        self.__viewType = self.__data['viewType']

    @property
    def viewModel(self):
        return super(HOResourcesReminder, self).getViewModel()

    def _getEvents(self):
        events = super(HOResourcesReminder, self)._getEvents()
        return events + ((self.viewModel.onClick, self.__onClick),)

    def _canNavigate(self):
        viewType = reminderReverseMapper[self.__viewType]
        return super(HOResourcesReminder, self)._canNavigate() and self.__friendsService.isServiceEnabled and self._hoController.isEnabled() if viewType in (reminderType.FRIENDS, reminderType.FINDFRIENDS) else super(HOResourcesReminder, self)._canNavigate() and self._hoController.isEnabled()

    def _update(self):
        with self.viewModel.transaction() as model:
            viewType = reminderReverseMapper[self.__viewType]
            isValid = True
            if viewType == reminderType.PERSONAL:
                model.setIsExtra(self.__data['isExtra'])
            elif viewType == reminderType.FRIENDS:
                model.setFriendName(unicode(self.__data['friendName']))
                isValid = self.__data['friendID'] in self.__friendsService.bestFriendList
            model.setViewType(viewType)
            model.setIsPopUp(self._isPopUp)
            model.setResourcesCount(self.__data['resourceCount'])
            model.setIsButtonDisabled(not self._canNavigate() or not isValid or not isAcceptableState(self.prbEntity))

    def _navigateToNy(self, objectName, executeBeforeSwitch=None):
        if self.__friendsService.isInFriendHangar:
            self.__friendsService.leaveFriendHangar()
        super(HOResourcesReminder, self)._navigateToNy(objectName, executeBeforeSwitch)

    @adisp_process
    def __onClick(self):
        self.viewModel.setIsButtonDisabled(True)
        menuName = HolidayOpsNavigation.getCurrentMenuName()
        viewObj = HolidayOpsNavigation.getCurrentObject()
        if self._canNavigate():
            if self.viewModel.getViewType() == reminderType.FINDFRIENDS:
                if menuName != HOWidgetTopMenu.FRIENDS:
                    FriendsState.goTo(instantly=False)
            elif self.viewModel.getViewType() == reminderType.PERSONAL:
                if viewObj != HOObjects.RESOURCES or menuName != HOWidgetTopMenu.GLADE:
                    self._navigateToNy(HOObjects.RESOURCES)
            else:
                self.__friendSpaId = self.__data['friendID']
                isSuccess = yield self.__friendsService.updateFriendList()
                if isSuccess and self.__friendSpaId in self.__friendsService.bestFriendList:
                    if not (self.__friendsService.isInFriendHangar and self.__friendsService.friendHangarSpaId == self.__friendSpaId and viewObj == HOObjects.RESOURCES and menuName == HOWidgetTopMenu.FRIEND_GLADE):
                        self._navigateToNy(HOObjects.RESOURCES, executeBeforeSwitch=self.__enterFriendHangar)
                elif self.viewStatus == ViewStatus.LOADED:
                    self.viewModel.setIsButtonDisabled(True)
                    return
            if self.viewStatus == ViewStatus.LOADED:
                self.viewModel.setIsButtonDisabled(False)
        g_eventBus.handleEvent(events_constants.HidePopoverEvent(events_constants.HidePopoverEvent.HIDE_POPOVER))

    @adisp_async
    @adisp_process
    def __enterFriendHangar(self, callback):
        result = yield self.__friendsService.enterFriendHangar(self.__friendSpaId)
        callback(result)
