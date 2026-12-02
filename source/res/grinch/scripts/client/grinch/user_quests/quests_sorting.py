# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/user_quests/quests_sorting.py
from __future__ import absolute_import
from gui.shared.system_factory import registerQuestsGroupSortingFunc
import typing
if typing.TYPE_CHECKING:
    from gui.server_events.event_items import Quest
WINTER_RAID_GROUP_ID = 'winter_raid'

def statusOrderedQuestsSortFunc(q):
    isAvailable, status = q.isAvailable()
    isCompleted = q.isCompleted()
    return (isAvailable and not isCompleted,
     not isCompleted,
     q.getPriority(),
     status == 'requirement',
     bool(status),
     q.getUserName())


def registerGrinchQuestsSorting():
    registerQuestsGroupSortingFunc(WINTER_RAID_GROUP_ID, statusOrderedQuestsSortFunc)
