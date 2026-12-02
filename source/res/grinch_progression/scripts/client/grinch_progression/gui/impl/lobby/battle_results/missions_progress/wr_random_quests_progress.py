# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/gui/impl/lobby/battle_results/missions_progress/wr_random_quests_progress.py
from __future__ import absolute_import
import typing
from constants import BATTLE_PROGRESS_CATEGORY
from gui.battle_results.progress.progress_filters import commonBattleQuestsProgressFilter
from gui.impl.gen import R
from gui.impl.lobby.battle_results.missions_progress.common_battle_quests_progress import CommonBattleQuestsProgressPresenter
from gui.impl.lobby.battle_results.missions_progress.progress_presenters_helpers import ProgressPresenterEntry
from gui.shared.system_factory import registerProgressionPresenter
from grinch_progression.gui.impl.lobby.views.quests_helper import isSpecialQuestQuest
from grinch_progression_common.grinch_progression_constants import BATTLE_PROGRESS_CATEGORY as GP_BATTLE_PROGRESS_CATEGORY
if typing.TYPE_CHECKING:
    from typing import Dict, List, Tuple
    from gui.battle_results.reusable import _ReusableInfo
    from gui.server_events.event_items import Quest
    _ProgressData = Tuple[Quest, Dict[str, Dict[str, int]], Dict[str, Dict[str, int]], bool, bool]
_PLUGIN_PATH = 'coui://grinch_progression/gui/gameface/_dist/production/mono/plugins/grinch_progression/wr_random_quests/wr_random_quests.js'

def registerWrRandomQuestsProgressPresenter():
    registerProgressionPresenter(GP_BATTLE_PROGRESS_CATEGORY.WR_RANDOM_QUESTS, ProgressPresenterEntry(wrRandomQuestsProgressFilter, WrRandomQuestsProgressPresenter))
    registerProgressionPresenter(BATTLE_PROGRESS_CATEGORY.COMMON_QUESTS, ProgressPresenterEntry(commonQuestsWithoutWrProgressFilter, CommonBattleQuestsProgressPresenter))


def wrRandomQuestsProgressFilter(reusable, allCommonQuests):
    return [ data for data in commonBattleQuestsProgressFilter(reusable, allCommonQuests) if isSpecialQuestQuest(data[0].getID()) ]


def commonQuestsWithoutWrProgressFilter(reusable, allCommonQuests):
    return [ data for data in commonBattleQuestsProgressFilter(reusable, allCommonQuests) if not isSpecialQuestQuest(data[0].getID()) ]


class WrRandomQuestsProgressPresenter(CommonBattleQuestsProgressPresenter):

    @classmethod
    def getPathToResource(cls):
        return _PLUGIN_PATH

    @classmethod
    def getViewAlias(cls):
        return R.aliases.grinch_progression.progression.WrRandomQuests()
