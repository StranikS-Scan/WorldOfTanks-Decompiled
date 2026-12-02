# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/utils.py
from __future__ import absolute_import
import logging
from account_helpers.AccountSettings import HolidayOps
from account_helpers import AccountSettings
from gui.impl.lobby.gf_notifications import pushGFNotification
from helpers import time_utils
from holiday_ops.constants import HolidayOpsGFNotificationTemplates
from holiday_ops.helpers.ho_resource_collecting_helper import getHOResourceCollectingConfig
from holiday_ops.helpers.holiday_ops_helper import getHolidayOpsSetting
_logger = logging.getLogger(__name__)

def __coolDowner(withCoolDown, cdName, notifyTimeout):
    if withCoolDown is not None:
        serverUTCTime = time_utils.getServerUTCTime()
        lastNotifyTime = AccountSettings.getSettings(cdName)
        if withCoolDown:
            AccountSettings.setSettings(cdName, serverUTCTime)
        else:
            sinceAllowed = serverUTCTime - (lastNotifyTime + notifyTimeout)
            if sinceAllowed < 0:
                _logger.info('notification still on cd, left: %d', -sinceAllowed)
                return True
            AccountSettings.setSettings(cdName, serverUTCTime)
    return False


def sendHOResourceCollectingAvailableMessage(resourcesCount, isExtra=False, withCoolDown=None):
    if __coolDowner(withCoolDown, getHolidayOpsSetting(HolidayOps.HO_LAST_SEEN_COLLECTING_NOTIFY_TIME), getHOResourceCollectingConfig().getCollectingNotifyTimeout()):
        return
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_RESOURCES_REMINDER, {'resourceCount': resourcesCount,
     'isExtra': isExtra,
     'viewType': 'Personal'})


def sendHOFriendResourceCollectingAvailableMessage(resourcesCount, friendName, friendSpaID, withCoolDown=None):
    if __coolDowner(withCoolDown, getHolidayOpsSetting(HolidayOps.HO_LAST_SEEN_FRIENDS_NOTIFY_TIME), getHOResourceCollectingConfig().getCollectingNotifyTimeout()):
        return
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_RESOURCES_REMINDER, {'resourceCount': resourcesCount,
     'friendName': friendName,
     'friendID': friendSpaID,
     'viewType': 'Friends'})


def sendHONoFriendsAvailableMessage(resourcesCount, withCoolDown=None):
    if __coolDowner(withCoolDown, getHolidayOpsSetting(HolidayOps.HO_LAST_SEEN_NO_FRIENDS_NOTIFY_TIME), getHOResourceCollectingConfig().getNoFriendsNotifyTimeout()):
        return
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_RESOURCES_REMINDER, {'resourceCount': resourcesCount,
     'viewType': 'FindFriends'})
