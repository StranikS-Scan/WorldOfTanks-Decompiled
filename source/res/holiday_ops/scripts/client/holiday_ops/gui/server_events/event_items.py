# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/server_events/event_items.py
from __future__ import absolute_import
from gui.server_events.event_items import IQuestBuilder, Quest
from holiday_ops.gui.server_events.event_helpers import isCelebrityQuest

class CelebrityQuest(Quest):
    pass


class CelebrityQuestBuilder(IQuestBuilder):

    @classmethod
    def isSuitableQuest(cls, questType, qID):
        return isCelebrityQuest(qID)

    @classmethod
    def buildQuest(cls, questType, qID, data, progress=None, expiryTime=None):
        return CelebrityQuest(qID, data, progress)
