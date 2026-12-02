# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/gui/game_control/__init__.py
from __future__ import absolute_import
from gui.shared.system_factory import registerGameControllers
from grinch_progression.gui.game_control.grinch_progression_controller import GrinchProgressionController
from grinch_progression.gui.sounds.grinch_sound_controller import GrinchSoundController

def registerGrinchProgressionGameControllers():
    from grinch_progression.skeletons.game_controller import IGrinchProgressionController
    from grinch_progression.skeletons.grinch_sound_controller import IGrinchSoundController
    registerGameControllers([(IGrinchProgressionController, GrinchProgressionController, False), (IGrinchSoundController, GrinchSoundController, False)])
