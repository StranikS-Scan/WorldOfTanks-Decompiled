# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: new_year/scripts/client/new_year/interactive_state_machine/sm_utils.py
from gui_lootboxes.gui.lb_gui_constants import GLOW

def isCoolRewards(rewards):
    for reward in rewards:
        meta = reward.get('meta', {})
        if GLOW in meta:
            return True

    return False
