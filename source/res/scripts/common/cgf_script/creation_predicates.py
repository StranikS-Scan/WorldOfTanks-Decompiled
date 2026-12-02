# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/common/cgf_script/creation_predicates.py
import BigWorld

def inBattleCreationPredicate(_=None):
    player = BigWorld.player()
    return hasattr(player, 'isOnArena')
