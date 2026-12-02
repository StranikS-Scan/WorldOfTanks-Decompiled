# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/__init__.py
from __future__ import absolute_import

def initProgression():
    from .gui.game_control import registerGrinchProgressionGameControllers
    from .gui.impl.lobby import registerGrinchProgressionAwardFormatters, registerGrinchProgressionBonusPackers
    from .gui.server_events.event_items import registerGrinchQuestBuilder
    from .gui.server_events.token_style_resources import registerGrinchTokenStyleResources
    from .gui.impl.lobby.battle_results.missions_progress.wr_random_quests_progress import registerWrRandomQuestsProgressPresenter
    registerGrinchProgressionGameControllers()
    registerGrinchProgressionAwardFormatters()
    registerGrinchProgressionBonusPackers()
    registerGrinchTokenStyleResources()
    registerWrRandomQuestsProgressPresenter()
    registerGrinchQuestBuilder()
