# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: one_time_gift/scripts/client/one_time_gift/skeletons/gui/game_control.py
from __future__ import absolute_import
import typing
from one_time_gift.helpers.server_settings import OneTimeGiftConfig
from skeletons.gui.game_control import IGameController
from one_time_gift_common.one_time_gift_constants import BranchListType, TechTreeBranch
if typing.TYPE_CHECKING:
    from typing import Callable, Optional
    T_PROCESSOR_CALLBACK = Callable[[bool], None]

class IOneTimeGiftController(IGameController):
    onSettingsChanged = None
    onRewardNotificationUpdate = None
    onEntryPointUpdated = None
    onPlayerOTGStatusChanged = None
    onBattleResultsCountIncrease = None

    @property
    def isEntryPointEnabled(self):
        raise NotImplementedError

    @property
    def canReceiveBaseOTGRewards(self):
        raise NotImplementedError

    @property
    def canReceiveWDRRewards(self):
        raise NotImplementedError

    @property
    def isEntryPointActive(self):
        raise NotImplementedError

    @property
    def introShown(self):
        raise NotImplementedError

    @introShown.setter
    def introShown(self, value):
        raise NotImplementedError

    @property
    def isBattlesReminderPending(self):
        raise NotImplementedError

    @isBattlesReminderPending.setter
    def isBattlesReminderPending(self, value):
        raise NotImplementedError

    @property
    def isLoginPopupHandled(self):
        raise NotImplementedError

    @isLoginPopupHandled.setter
    def isLoginPopupHandled(self, value):
        raise NotImplementedError

    def getAvailabilityError(self):
        raise NotImplementedError

    def getBranchById(self, branchId, fromList):
        raise NotImplementedError

    def getBranchesSortedForNation(self, fromList):
        raise NotImplementedError

    def getConfig(self):
        raise NotImplementedError

    def getEndTime(self):
        raise NotImplementedError

    def getStartTime(self):
        raise NotImplementedError

    def getNotificationReminderTimerStart(self):
        raise NotImplementedError

    def getHoStartTime(self):
        raise NotImplementedError

    def getNotificationTriggerStart(self):
        raise NotImplementedError

    def getRemindBattlesAmount(self):
        raise NotImplementedError

    def getWDRShopCoins(self):
        raise NotImplementedError

    def isAdditionalRewardReceived(self):
        raise NotImplementedError

    def isBranchListPurchased(self, branchListType):
        raise NotImplementedError

    def isCollectorsCompensationReceived(self):
        raise NotImplementedError

    def isWDRBranchCompensationReceived(self):
        raise NotImplementedError

    def isActive(self):
        raise NotImplementedError

    def isEnabled(self):
        raise NotImplementedError

    def isSimplifiedOtg(self):
        raise NotImplementedError

    def isFullListBranchReceived(self):
        raise NotImplementedError

    def isWDRBranchReceived(self):
        raise NotImplementedError

    def isNewbieBranchReceived(self):
        raise NotImplementedError

    def isPlayerNewbie(self):
        raise NotImplementedError

    def enterOTGStateMachine(self):
        pass

    def onEntryPointClicked(self):
        raise NotImplementedError

    def onShowInfoClicked(self, ctx=None):
        raise NotImplementedError

    def onViewError(self):
        raise NotImplementedError
