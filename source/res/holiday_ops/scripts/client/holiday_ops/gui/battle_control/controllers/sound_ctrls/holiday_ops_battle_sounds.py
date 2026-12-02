# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/battle_control/controllers/sound_ctrls/holiday_ops_battle_sounds.py
from __future__ import absolute_import
import WWISE
from gui.battle_control.controllers.sound_ctrls.common import SoundPlayersBattleController
from helpers import dependency
from holiday_ops.skeletons.game_control import IHolidayOpsController
HO_SOUND_REMAPPING = 'holidayOps'

class HolidayOpsSoundController(SoundPlayersBattleController):
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self):
        super(HolidayOpsSoundController, self).__init__()
        self.__isNyEnabled = self.__hoController.isEnabled()

    def startControl(self, *args):
        if self.__isNyEnabled:
            WWISE.activateRemapping(HO_SOUND_REMAPPING)
        super(HolidayOpsSoundController, self).startControl(*args)

    def stopControl(self):
        if self.__isNyEnabled:
            WWISE.deactivateRemapping(HO_SOUND_REMAPPING)
        super(HolidayOpsSoundController, self).stopControl()

    def _initializeSoundPlayers(self):
        return []
