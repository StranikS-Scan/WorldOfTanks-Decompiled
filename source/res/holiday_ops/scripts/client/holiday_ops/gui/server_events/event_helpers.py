# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/server_events/event_helpers.py
from __future__ import absolute_import
from holiday_ops.gui.server_events.events_constants import CELEBRITY_QUESTS_PREFIX

def isCelebrityQuest(eventID):
    return eventID and eventID.startswith(CELEBRITY_QUESTS_PREFIX)
