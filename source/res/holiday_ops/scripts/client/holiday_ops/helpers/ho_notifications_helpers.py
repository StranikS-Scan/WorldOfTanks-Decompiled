# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/ho_notifications_helpers.py
from __future__ import absolute_import
import typing
from future.utils import viewvalues, viewitems
from operator import itemgetter
from gui import SystemMessages
from gui.SystemMessages import SM_TYPE
from gui.impl import backport
from gui.impl.gen import R
from gui.shared.gui_items.loot_box import NewYearLootBoxes
from gui.shared.notifications import NotificationPriorityLevel
from gui.shared.utils.requesters import TokensRequester
from gui.shared.utils.scheduled_notifications import Notifiable, PeriodicNotifier
from helpers import dependency
from holiday_ops.constants import HolidayOpsGFNotificationTemplates
from holiday_ops.skeletons.game_control import IHolidayOpsController
from gui.impl.lobby.gf_notifications import pushGFNotification
from holiday_ops_common.ho_constants import HOFriendServiceDataTokens
from shared_utils import findFirst
from skeletons.gui.shared import IItemsCache
from skeletons.gui.system_messages import ISystemMessages
if typing.TYPE_CHECKING:
    from gui.shared.gui_items.loot_box import LootBox
_TIME_DELAY_CONSTANT = 1.0

class LootBoxNotificationHelper(Notifiable):
    __itemsCache = dependency.descriptor(IItemsCache)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __systemMessages = dependency.descriptor(ISystemMessages)

    def __init__(self):
        super(LootBoxNotificationHelper, self).__init__()
        self.__delayedNotifications = {}

    def onLobbyInited(self):
        self.addNotificator(PeriodicNotifier(self.__timeTillNextNotification, self.__notify))
        self.startNotification()

    def prepareNotifications(self, tokens):
        for tokenID, data in viewitems(tokens):
            lootBox = self.__itemsCache.items.tokens.getLootBoxByTokenID(tokenID)
            if lootBox is None or lootBox.getType() != NewYearLootBoxes.PREMIUM:
                continue
            count = self.__delayedNotifications.get(tokenID, 0) + data.get('count', 0)
            self.__delayedNotifications[tokenID] = count

        self.startNotification()
        return

    def onAvatarBecomePlayer(self):
        self.__clear()

    def onDisconnected(self):
        self.__delayedNotifications = {}
        self.__clear()

    def __clear(self):
        self.clearNotification()

    def __timeTillNextNotification(self):
        if not self.__hoController.isEnabled():
            return 0.0
        return _TIME_DELAY_CONSTANT if any((value > 0 for value in viewvalues(self.__delayedNotifications))) else 0.0

    def __notify(self):
        if not self.__hoController.isEnabled():
            return
        tokenID, value = findFirst(lambda data: data[1] > 0, sorted(viewitems(self.__delayedNotifications), key=itemgetter(0)), ('', 0))
        if tokenID and value > 0:
            self.__pushNewLootBoxesNotification(tokenID, value)
            self.__delayedNotifications[tokenID] = max(self.__delayedNotifications[tokenID] - value, 0)

    def __pushNewLootBoxesNotification(self, tokenID, count):
        lootBox = self.__itemsCache.items.tokens.getLootBoxByTokenID(tokenID)
        if lootBox is None:
            return
        else:
            category = lootBox.getCategory()
            pushGFNotification(HolidayOpsGFNotificationTemplates.HO_NEW_REWARD_KIT, {'category': category,
             'count': count})
            return


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def checkAndNotifyAllDecorationReceived(itemsCache=None):
    tokens = itemsCache.items.tokens
    for tokenID in HOFriendServiceDataTokens.ALL_DECORATIONS:
        if tokens.getTokenCount(tokenID) == 0:
            return

    allObjectsCollected = R.strings.system_messages.holidayOps.allObjectsCollected
    SystemMessages.pushMessage(backport.text(allObjectsCollected.body()), type=SM_TYPE.InformationHeader, priority=NotificationPriorityLevel.LOW, messageData={'header': backport.text(allObjectsCollected.header())})
