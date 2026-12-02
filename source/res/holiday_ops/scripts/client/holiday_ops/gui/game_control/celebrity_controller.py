# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/game_control/celebrity_controller.py
from __future__ import absolute_import
import logging
import typing
from future.utils import viewitems
from Event import Event, EventManager
from gui.ClientUpdateManager import g_clientUpdateManager
from helpers import dependency
from holiday_ops.gui.ho_constants import GuestsQuestsTokens, GuestQuestTokenActionType, parseCelebrityTokenActionType, SyncDataKeys
from holiday_ops.helpers.celebrity_quests_helpers import GuestsQuestsConfigHelper
from holiday_ops.helpers.ho_notifications_helpers import checkAndNotifyAllDecorationReceived
from holiday_ops.skeletons.game_control import ICelebrityController, IHolidayOpsController
from holiday_ops_common.ho_constants import CurrentHOConstants, CelebrityQuestTokenParts
if typing.TYPE_CHECKING:
    from holiday_ops_common.configs.guests_quests_config import GuestQuest
_logger = logging.getLogger(__name__)

class CelebrityController(ICelebrityController):
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self):
        super(CelebrityController, self).__init__()
        self.__eventsManager = EventManager()
        self.onCelebActionTokenUpdated = Event(self.__eventsManager)
        self.onCelebCompletedTokensUpdated = Event(self.__eventsManager)
        self.onDoActionByCelebActionToken = Event(self.__eventsManager)
        self.onCelebRerollTokenReceived = Event(self.__eventsManager)

    def fini(self):
        self.__destroy()
        super(CelebrityController, self).fini()

    def onLobbyInited(self, _):
        self.__subscribe()

    def onDisconnected(self):
        self.__destroy()

    def onAvatarBecomePlayer(self):
        self.__destroy()

    def getAllTokens(self, guestNames=None, actionTypes=None):
        allTokens = []
        guestNames = guestNames if guestNames else GuestsQuestsTokens.GUESTS_ALL
        actionTypes = actionTypes if actionTypes else GuestQuestTokenActionType.ALL
        for guestName in guestNames:
            for actionType in actionTypes:
                allTokens.extend(GuestsQuestsConfigHelper.getGuestsActionTokens(guestName, actionType))

        return allTokens

    def getAllReceivedTokens(self, guestNames=None, actionTypes=None):
        receivedTokens = []
        for token in self.getAllTokens(guestNames, actionTypes):
            if self.__hoController.isTokenReceived(token):
                receivedTokens.append(token)

        return receivedTokens

    def getCompletedGuestQuestsCount(self, guestName):
        completedTokenName = GuestsQuestsTokens.getGuestCompletedTokenName(guestName)
        return self.__hoController.getTokenCount(completedTokenName)

    def isGuestQuestsCompletedFully(self, guestNames):
        for guestName in guestNames:
            guestQuests = GuestsQuestsConfigHelper.getHOQuestsByGuest(guestName)
            if guestQuests:
                completedCount = self.getCompletedGuestQuestsCount(guestName)
                if completedCount != len(guestQuests.getQuests()):
                    return False

        return True

    def isGuestQuestCompleted(self, guestQuest):
        questIdx = GuestsQuestsConfigHelper.getQuestIndex(guestQuest)
        guestName = GuestsQuestsConfigHelper.getGuestNameByQuest(guestQuest)
        completedCount = self.getCompletedGuestQuestsCount(guestName)
        return completedCount > questIdx

    def doActionByCelebActionToken(self, tokenID):
        if tokenID is None:
            return
        guestName, actionType, level = parseCelebrityTokenActionType(tokenID)
        if guestName is None:
            return
        elif level is not None and not self.__hoController.isTokenReceived(tokenID):
            return
        elif actionType in (GuestQuestTokenActionType.ANIM, GuestQuestTokenActionType.DECORATION):
            self.onDoActionByCelebActionToken(guestName, actionType, level)
            return
        elif actionType == GuestQuestTokenActionType.STORY:
            self.onDoActionByCelebActionToken(guestName, actionType, level)
            return
        else:
            return

    def __destroy(self):
        self.__unsubscribe()
        self.__eventsManager.clear()

    def __subscribe(self):
        g_clientUpdateManager.addCallbacks({'tokens': self.__onTokensUpdate,
         CurrentHOConstants.PDATA_KEY: self.__onCelebQuestCompleteCheck})

    def __unsubscribe(self):
        g_clientUpdateManager.removeObjectCallbacks(self)

    def __onTokensUpdate(self, tokens):
        if any((token in GuestsQuestsTokens.GUEST_DEPENDENCIES for token in tokens)):
            self.onCelebCompletedTokensUpdated()
        if any((token == CelebrityQuestTokenParts.REROLL_TOKEN for token in tokens)):
            self.onCelebRerollTokenReceived()

    def __onCelebQuestCompleteCheck(self, diff):
        if SyncDataKeys.COMPLETED_GUEST_QUESTS in diff:
            completedGuestQuests = diff.get(SyncDataKeys.COMPLETED_GUEST_QUESTS)
            for guestName, questIndex in viewitems(completedGuestQuests):
                self.__handleGuestQuestComplete(guestName, questIndex)

    def __handleGuestQuestComplete(self, guestName, questIndex):
        questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(guestName)
        quest = questsHolder.getQuestByQuestIndex(questIndex)
        if quest is None:
            return
        else:
            actionQuestToken = GuestsQuestsConfigHelper.getQuestActionToken(quest)
            guestName, actionType, __ = parseCelebrityTokenActionType(actionQuestToken)
            self.onCelebActionTokenUpdated(actionQuestToken)
            if actionType == GuestQuestTokenActionType.DECORATION:
                checkAndNotifyAllDecorationReceived()
            return
