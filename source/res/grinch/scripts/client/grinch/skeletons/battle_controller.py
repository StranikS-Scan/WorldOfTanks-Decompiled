# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/skeletons/battle_controller.py
from __future__ import absolute_import
import typing
from skeletons.gui.game_control import IGameController
if typing.TYPE_CHECKING:
    from typing import Dict, Optional
    from Event import Event
    from grinch.gui.prebattle_hints.random_prb_hints import GrinchPrbRandomHintManager

class IGrinchController(IGameController):
    onPrimeTimeStatusUpdated = None
    onSeasonStatusUpdated = None
    onConfigChanged = None

    @property
    def prbHintManager(self):
        return None

    def isEnabled(self):
        raise NotImplementedError

    def isAvailable(self):
        raise NotImplementedError

    def isEventPrbActive(self):
        raise NotImplementedError

    def isFrozen(self):
        raise NotImplementedError

    def getConfig(self):
        raise NotImplementedError

    def selectMode(self):
        raise NotImplementedError

    def selectRandomMode(self):
        raise NotImplementedError

    def getSquadConfig(self):
        raise NotImplementedError

    def getEndDate(self):
        raise NotImplementedError

    def getStartDate(self):
        raise NotImplementedError
