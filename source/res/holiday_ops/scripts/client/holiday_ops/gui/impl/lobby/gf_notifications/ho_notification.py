# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/ho_notification.py
from __future__ import absolute_import
from CurrentVehicle import g_currentPreviewVehicle
from constants import DEFAULT_HANGAR_SCENE
from gui.impl.lobby.gf_notifications.notification_base import NotificationBase
from gui.prb_control.entities.base.listener import IPrbListener
from gui.prb_control.settings import FUNCTIONAL_FLAG
from helpers import dependency
from holiday_ops.gui.impl.lobby.gf_notifications.notifications_utils import createNavigationAction, createStylePreviewAction
from holiday_ops.skeletons.game_control import IHolidayOpsController, IFriendServiceController, IGFNotificationsController
from skeletons.gui.game_control import IHangarSpaceSwitchController

def _isRandomPrbActive(prbEntity):
    return False if prbEntity is None else bool(prbEntity.getModeFlags() & FUNCTIONAL_FLAG.RANDOM)


class HONotification(NotificationBase, IPrbListener):
    _hoController = dependency.descriptor(IHolidayOpsController)
    __hangarSwitchController = dependency.descriptor(IHangarSpaceSwitchController)
    _gfNotificationController = dependency.descriptor(IGFNotificationsController)
    __friendController = dependency.descriptor(IFriendServiceController)

    @property
    def currentHangarAcceptable(self):
        return self.__hangarSwitchController.currentSceneName == DEFAULT_HANGAR_SCENE and _isRandomPrbActive(self.prbEntity)

    def _onLoading(self, *args, **kwargs):
        super(HONotification, self)._onLoading(*args, **kwargs)
        self._gfNotificationController.onBattleQueueStateUpdated += self._update

    def _finalize(self):
        self._gfNotificationController.onBattleQueueStateUpdated -= self._update
        super(HONotification, self)._finalize()

    def _update(self):
        pass

    def _navigateToNy(self, objectName, executeBeforeSwitch=None):
        if self._canNavigate():
            action = createNavigationAction(objectName, executeBeforeSwitch=executeBeforeSwitch)
            if self.currentHangarAcceptable:
                action()
            else:
                self._gfNotificationController.selectRandomBattle(action)

    def _canShowStyle(self):
        return not g_currentPreviewVehicle.isPresent()

    def _showStylePreview(self, style):
        if self._canNavigate():
            action = createStylePreviewAction(style)
            if self.currentHangarAcceptable:
                if self.__friendController.isInFriendHangar:
                    self.__friendController.leaveFriendHangar()
                action()
            else:
                self._gfNotificationController.selectRandomBattle(action)
