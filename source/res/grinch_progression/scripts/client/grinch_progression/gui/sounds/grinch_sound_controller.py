# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/gui/sounds/grinch_sound_controller.py
from __future__ import absolute_import
import WWISE
from grinch_progression.skeletons.grinch_sound_controller import IGrinchSoundController
GRINCH_SOUND_REMAPPING = 'grinch_remapping'

class GrinchSoundController(IGrinchSoundController):

    def __init__(self):
        super(GrinchSoundController, self).__init__()
        self.__isRemappingActive = False

    def onAccountBecomePlayer(self):
        if not self.__isRemappingActive:
            self.__isRemappingActive = True
            WWISE.activateRemapping(GRINCH_SOUND_REMAPPING)
