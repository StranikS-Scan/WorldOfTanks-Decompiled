# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/game_control/steam_completion_controller.py
from __future__ import absolute_import
from gui.game_control.account_completion import SteamCompletionController
from helpers import dependency
from holiday_ops.skeletons.game_control import IHolidayOpsTutorialController

class HOSteamCompletionController(SteamCompletionController):
    __nyTutorialController = dependency.descriptor(IHolidayOpsTutorialController)

    @property
    def isLockNotificationManagerNeeded(self):
        return super(HOSteamCompletionController, self).isLockNotificationManagerNeeded or self.__nyTutorialController.canStartTutorial()
