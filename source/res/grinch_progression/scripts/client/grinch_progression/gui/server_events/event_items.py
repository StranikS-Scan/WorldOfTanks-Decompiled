# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/gui/server_events/event_items.py
from __future__ import absolute_import
import typing
from constants import EVENT_TYPE
from gui.server_events.conditions import Token
from gui.server_events.event_items import IQuestBuilder, Quest
from gui.server_events.formatters import TokenComplex
from gui.server_events.parsers import AccountRequirements
from grinch_progression.gui.utils import GRINCH_TOKEN_STYLE_BY_ID, GRINCH_PROGRESSION_QUEST_PREFIX
if typing.TYPE_CHECKING:
    from typing import Dict, Optional, Tuple
    from gui.server_events.conditions import _ConditionsGroup

class GrinchToken(Token):

    def __init__(self, path, data):
        super(GrinchToken, self).__init__(path, data)
        styleID = GRINCH_TOKEN_STYLE_BY_ID.get(self._id)
        if styleID is not None:
            self._complex = TokenComplex(True, styleID, self._id)
        return


class GrinchAccountRequirements(AccountRequirements):

    def _handleCondition(self, name, data, uniqueName, group):
        return GrinchToken(uniqueName, data) if name == 'token' else super(GrinchAccountRequirements, self)._handleCondition(name, data, uniqueName, group)


class GrinchQuest(Quest):

    def __init__(self, qID, data, progress=None):
        super(GrinchQuest, self).__init__(qID, data, progress)
        self.accountReqs = GrinchAccountRequirements(self.accountReqs.getSection())


class GrinchQuestBuilder(IQuestBuilder):

    @classmethod
    def isSuitableQuest(cls, questType, qID):
        return questType == EVENT_TYPE.BATTLE_QUEST and qID.startswith(GRINCH_PROGRESSION_QUEST_PREFIX)

    @classmethod
    def buildQuest(cls, questType, qID, data, progress=None, expiryTime=None):
        return GrinchQuest(qID, data, progress)


def registerGrinchQuestBuilder():
    from gui.shared.system_factory import registerQuestBuilder
    registerQuestBuilder(GrinchQuestBuilder)
