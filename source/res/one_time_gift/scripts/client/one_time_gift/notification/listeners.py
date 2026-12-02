# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: one_time_gift/scripts/client/one_time_gift/notification/listeners.py
from __future__ import absolute_import
import uuid
from gui.impl.lobby.gf_notifications.cache import getCache
from gui.shared.notifications import NotificationPriorityLevel
from helpers import dependency, time_utils
from notification.listeners import BaseReminderListener
from notification.settings import NOTIFICATION_TYPE, NotificationData
from skeletons.gui.shared import IItemsCache
from one_time_gift.gui.impl.lobby import OTG_REWARD_AVAILABLE_NOTIFICATION
from one_time_gift.gui.shared.lock_overlays import areNotificationsLockedByOTG
from one_time_gift.notification.decorators import RewardAvailableDecorator
from one_time_gift.skeletons.gui.game_control import IOneTimeGiftController
from one_time_gift_common.one_time_gift_constants import SENIORITY_AWARDS_RECEIVED_TOKEN

class RewardAvailableListener(BaseReminderListener):
    __itemsCache = dependency.descriptor(IItemsCache)
    __oneTimeGiftController = dependency.descriptor(IOneTimeGiftController)
    __ENTITY_ID = 0

    def __init__(self):
        super(RewardAvailableListener, self).__init__(NOTIFICATION_TYPE.OTG_REWARD_AVAILABLE, self.__ENTITY_ID)
        self.__gfDataID = None
        return

    def start(self, model):
        result = super(RewardAvailableListener, self).start(model)
        if result:
            self.__oneTimeGiftController.onSettingsChanged += self.__tryNotify
            self.__oneTimeGiftController.onRewardNotificationUpdate += self.__tryNotify
            self.__oneTimeGiftController.onPlayerOTGStatusChanged += self.__tryNotify
            self.__oneTimeGiftController.onBattleResultsCountIncrease += self.__tryNotify
            self.__tryNotify()
        return result

    def stop(self):
        self.__oneTimeGiftController.onSettingsChanged -= self.__tryNotify
        self.__oneTimeGiftController.onRewardNotificationUpdate -= self.__tryNotify
        self.__oneTimeGiftController.onPlayerOTGStatusChanged -= self.__tryNotify
        self.__oneTimeGiftController.onBattleResultsCountIncrease -= self.__tryNotify
        self.__gfDataID = None
        super(RewardAvailableListener, self).stop()
        return

    def _createNotificationData(self, priority=NotificationPriorityLevel.LOW, **ctx):
        if self.__gfDataID is None:
            self.__gfDataID = str(uuid.uuid4())
            getCache().setPayload(self.__gfDataID, {})
        return NotificationData(self._getNotificationId(), {'gfDataID': self.__gfDataID}, priority, None)

    def _createDecorator(self, data):
        priority = data.priorityLevel
        onlyNCList = priority == NotificationPriorityLevel.LOW
        return RewardAvailableDecorator(data.entityID, data.savedData, self._model(), OTG_REWARD_AVAILABLE_NOTIFICATION, priority, onlyNCList)

    def __tryNotify(self, *_, **__):
        if not (self.__oneTimeGiftController.isEntryPointEnabled and self.__isSeniorityAwardsStageCompleted()):
            self._removeNotification()
        elif self.__isPopUpNotification():
            self.__notifyAsPopup()
        elif not self.__hasNotification():
            self._notify(priority=NotificationPriorityLevel.LOW)

    def __isSeniorityAwardsStageCompleted(self):
        return self.__itemsCache.items.tokens.isTokenAvailable(SENIORITY_AWARDS_RECEIVED_TOKEN)

    def __isPopUpNotification(self):
        if areNotificationsLockedByOTG():
            return False
        if self.__oneTimeGiftController.isBattlesReminderPending:
            self.__oneTimeGiftController.isBattlesReminderPending = False
            return True
        if self.__isLoginPopup():
            self.__oneTimeGiftController.isLoginPopupHandled = True
            return True
        return False

    def __isLoginPopup(self):
        if self.__isLoginPopupBlocked():
            return False
        else:
            model = self._model()
            return model is not None and model.getFirstEntry() and not self.__oneTimeGiftController.isLoginPopupHandled

    def __isLoginPopupBlocked(self):
        hoStartTime = self.__oneTimeGiftController.getHoStartTime()
        notificationTriggerStart = self.__oneTimeGiftController.getNotificationTriggerStart()
        if not hoStartTime or not notificationTriggerStart:
            return False
        return hoStartTime <= time_utils.getServerUTCTime() < notificationTriggerStart

    def __notifyAsPopup(self):
        self._removeNotification()
        self._notify(priority=NotificationPriorityLevel.MEDIUM)

    def __hasNotification(self):
        model = self._model()
        return model is not None and model.hasNotification(self._getNotificationType(), self._getNotificationId())
