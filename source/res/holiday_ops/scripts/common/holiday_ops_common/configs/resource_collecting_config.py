# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/configs/resource_collecting_config.py
from __future__ import absolute_import
from future.utils import lmap
from typing import Optional, List, Dict, Union
from holiday_ops_common.settings import ResourceCollectingConsts

class ResourceCollectingConfig(object):

    def __init__(self, config):
        self._config = config

    def getCollectingDescriptors(self):
        return lmap(CollectingDescriptor, self._config.get(ResourceCollectingConsts.COLLECTINGS) or [])

    def getCollectingDescriptorByIndex(self, idx):
        collections = self._config.get(ResourceCollectingConsts.COLLECTINGS)
        return collections and (CollectingDescriptor(collections[idx]) if 0 <= idx < len(collections) else None)

    def getNextCollectingDescriptor(self, activeIndex):
        collections = self._config.get(ResourceCollectingConsts.COLLECTINGS)
        if not collections:
            return None
        else:
            return CollectingDescriptor(collections[0]) if activeIndex is None else CollectingDescriptor(collections[activeIndex + 1 if len(collections) > activeIndex + 1 else 0])

    def getFriendResources(self):
        return self._config.get(ResourceCollectingConsts.FRIEND_RESOURCES, {})

    def getCollectingNotifyTimeout(self):
        return self._config.get(ResourceCollectingConsts.NOTIFY_TIMEOUT, 0)

    def getNoFriendsNotifyTimeout(self):
        return self._config.get(ResourceCollectingConsts.NOTIFY_NO_FRIENDS_TIMEOUT, 0)


class CollectingDescriptor(object):

    def __init__(self, config):
        self._config = config

    def getID(self):
        return self._config.get(ResourceCollectingConsts.COLLECTING_ID)

    @staticmethod
    def getSkippedDaysAmount(lastCollectingDay, currentDay):
        dayDelta = currentDay - lastCollectingDay
        if dayDelta < 0:
            return dayDelta
        return dayDelta - 1 if dayDelta > 0 else 0

    def getResources(self, skippedDays):
        resourcesCollecting = self._config.get(ResourceCollectingConsts.RESOURCES_COLLECTING, [])
        return {} if skippedDays < 0 or not resourcesCollecting else resourcesCollecting[skippedDays if skippedDays < len(resourcesCollecting) else -1]

    def getCollectingCooldown(self):
        return self._config.get(ResourceCollectingConsts.COOLDOWN, None)
