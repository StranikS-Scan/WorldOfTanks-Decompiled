# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/celebrity_quests_helpers.py
from __future__ import absolute_import
import typing
from itertools import groupby
from future.utils import viewvalues, viewitems
from account_helpers.AccountSettings import HolidayOps
from gui.shared.utils.requesters.tokens_requester import TOTAL_KEY
from helpers import dependency
from holiday_ops.constants import CELEBRITY_QUEST_GROUP
from holiday_ops.gui.ho_constants import GuestsQuestsTokens, GuestQuestTokenActionType
from holiday_ops.gui.server_events.events_constants import CELEBRITY_MARATHON_PREFIX, CELEBRITY_MARATHON_MASTERY_PREFIX, CELEBRITY_QUESTS_PREFIX
from holiday_ops.skeletons.game_control import ICelebritySceneController, IHolidayOpsController
from holiday_ops.variadic_discount import VariadicDiscount
from holiday_ops_common.ho_constants import CelebrityQuestTokenParts as QuestHelper, HOCurrency, SackLootBox, TOKEN_VARIADIC_DISCOUNT_PREFIX
from holiday_ops.helpers.holiday_ops_helper import getHolidayOpsSetting
from holiday_ops_common.settings import GuestsQuestsConsts
from shared_utils import findFirst, first
from skeletons.gui.server_events import IEventsCache
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from typing import Callable, Dict, Iterable, List, Optional, Union, Tuple
    from gui.server_events.bonuses import SimpleBonus
    from gui.shared.utils.requesters import TokensRequester
    from gui.server_events.event_items import TokenQuest, Quest
    from holiday_ops.gui.server_events.event_items import CelebrityQuest
    from holiday_ops_common.configs.guests_quests_config import GuestsQuestsConfig, GuestQuests, GuestQuest

def getCelebrityQuests():
    result = {}
    for token in iterCelebrityActiveQuestsIDs():
        quest = getCelebrityQuestByFullID(token)
        if quest:
            result[quest.getID()] = quest

    return result


def getRewardCelebrityQuests(fullReward=False):
    result = {}
    for token in iterCelebrityActiveQuestsIDs():
        quest = getRewardCelebrityQuestByFullID(token, fullReward=fullReward)
        if quest:
            result[quest.getID()] = quest

    return result


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def iterCelebrityActiveQuestsIDs(filterFunc=None, itemsCache=None):
    return (token for token in itemsCache.items.tokens.getTokens() if QuestHelper.isCelebrityFullQuestID(token) and (filterFunc is None or filterFunc(token)))


@dependency.replace_none_kwargs(eventsCache=IEventsCache)
def iterAllTypeCelebrityActiveQuestsIDs(eventsCache=None):
    filtered = eventsCache.getAllQuests(filterFunc=lambda q: q.isStarted() and QuestHelper.isCelebrityFullQuestID(q.getID()), specialQuestsGroup=CELEBRITY_QUEST_GROUP)
    sortedGroups = []
    for quest in sorted(filtered, key=QuestHelper.getFullQuestIDSortKey):
        sortedGroups.append(quest)

    return tuple((tuple(group) for _, group in groupby(sortedGroups, key=QuestHelper.getFullQuestInfo)))


def getCelebrityQuestBonusesByFullQuestID(token, fullReward=False):
    quest = getRewardCelebrityQuestByFullID(token, fullReward=fullReward)
    return quest.getBonuses() if quest is not None else []


@dependency.replace_none_kwargs(eventsCache=IEventsCache)
def getRewardCelebrityQuestByFullID(token, eventsCache=None, fullReward=False):
    return eventsCache.getQuestByID(QuestHelper.makeRewardsQuestIDFromFullQuestID(token, fullReward))


@dependency.replace_none_kwargs(eventsCache=IEventsCache)
def getRewardCelebrityQuestBonusesByID(token, eventsCache=None):
    quest = eventsCache.getQuestByID(token)
    return quest.getBonuses() if quest is not None else []


@dependency.replace_none_kwargs(eventsCache=IEventsCache)
def getCelebrityQuestByFullID(token, eventsCache=None):
    return eventsCache.getQuestByID(QuestHelper.makeQuestIDFromFullQuestID(token))


@dependency.replace_none_kwargs(eventsCache=IEventsCache)
def getAllRewardsQuests(eventsCache=None):
    return eventsCache.getAllQuests(lambda q: QuestHelper.isRewardQuestID(q.getID()), specialQuestsGroup=CELEBRITY_QUEST_GROUP)


@dependency.replace_none_kwargs(eventsCache=IEventsCache)
def getCelebrityMarathonQuests(filterFunc=None, eventsCache=None):
    filterFunc = filterFunc or (lambda q: True)
    return eventsCache.getAllQuests(lambda q: q.getID().startswith(CELEBRITY_MARATHON_PREFIX) and not q.getID().startswith(CELEBRITY_MARATHON_MASTERY_PREFIX) and filterFunc)


@dependency.replace_none_kwargs(eventsCache=IEventsCache)
def getCelebrityMasteryQuests(filterFunc=None, eventsCache=None):
    filterFunc = filterFunc or (lambda q: True)
    return eventsCache.getAllQuests(lambda q: q.getID().startswith(QuestHelper.MARATHON_MASTERY_PREFIX) and filterFunc)


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def getFullSealTokensCount(itemsCache=None):
    return itemsCache.items.tokens.getTokenCount(QuestHelper.FULL_SEAL_TOKEN)


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def getSealTokensCount(itemsCache=None):
    return itemsCache.items.tokens.getTokenCount(QuestHelper.SEAL_TOKEN)


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def getCelebrityTokens(itemsCache=None):
    tokens = itemsCache.items.tokens.getTokens()
    celebrityTokens = {k:v for k, v in viewitems(tokens) if k.startswith(CELEBRITY_QUESTS_PREFIX)}
    return celebrityTokens


@dependency.replace_none_kwargs(hoCtrl=IHolidayOpsController)
def getCelebrityQuestSimplificationCost(quest, level, hoCtrl=None):
    celebrityConfig = hoCtrl.serverSettings.getCelebrityConfig()
    return celebrityConfig.calculateSimplificationCost(quest.level, level)


@dependency.replace_none_kwargs(hoCtrl=IHolidayOpsController)
def getCelebrityQuestCount(hoCtrl=None):
    celebrityConfig = hoCtrl.serverSettings.getCelebrityConfig()
    return celebrityConfig.getQuestCount()


@dependency.replace_none_kwargs(celebrityController=ICelebritySceneController)
def getFinalCelebrityMarathonQuest(celebrityController=None):
    return max((quest for quest in viewvalues(celebrityController.marathonQuests)), key=marathonTokenCountExtractor)


def marathonTokenCountExtractor(quest):
    tokenCondition = findFirst(lambda t: t.getID() == QuestHelper.SEAL_TOKEN, quest.accountReqs.getTokens())
    return 0 if tokenCondition is None else tokenCondition.getNeededCount()


def masteryProgressionTokenCountExtractor(quest):
    tokenCondition = findFirst(lambda t: t.getID() == QuestHelper.FULL_SEAL_TOKEN, quest.accountReqs.getTokens())
    return 0 if tokenCondition is None else tokenCondition.getNeededCount()


def isSackOwnerPageVisited():
    return getHolidayOpsSetting(HolidayOps.HO_SACK_OWNER_PAGE_VISITED)


@dependency.replace_none_kwargs(celebrityController=ICelebritySceneController)
def isUnseenCelebrityQuestsAvailable(celebrityController=None):
    visitedDayQuestsMask = getHolidayOpsSetting(HolidayOps.HO_CELEBRITY_DAY_QUESTS_VISITED_MASK)
    visitedDayQuestsMask |= celebrityController.completedDayQuestsMask
    for token in iterCelebrityActiveQuestsIDs():
        qType, qNum = QuestHelper.getFullQuestOrderInfo(token)
        qNumMask = 1 << qNum - 1
        anyUnseen = qType == QuestHelper.QUEST and visitedDayQuestsMask & qNumMask == 0
        if anyUnseen:
            return True

    return False


@dependency.replace_none_kwargs(hoController=IHolidayOpsController)
def hasCelebrityBubble(hoController=None):
    isSackOwnerAvailable = hoController.isSackOwnerTokenReceived()
    isSackOwnerVisited = isSackOwnerPageVisited() if isSackOwnerAvailable else True
    sacksCount = getTotalSacksCount()
    isAllAvailableDiscountApplied = checkIsAllAvailableDiscountApplied()
    return isUnseenCelebrityQuestsAvailable() or not isAllAvailableDiscountApplied or not isSackOwnerVisited or sacksCount > 0


@dependency.replace_none_kwargs(hoController=IHolidayOpsController)
def getSackOwnerLevel(hoController=None):
    token = GuestsQuestsTokens.TOKEN_SACK_OWNER
    return hoController.getTokenCount(token) - 1 if hoController.isTokenReceived(token) else -1


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def getTotalSacksCount(itemsCache=None):
    itemsByType = itemsCache.items.tokens.getLootBoxesCountByType()
    return itemsByType.get(SackLootBox.TYPE, {}).get(TOTAL_KEY, 0)


@dependency.replace_none_kwargs(celebrityController=ICelebritySceneController)
def checkIsAllAvailableDiscountApplied(celebrityController=None):
    marathonQuests = getCelebrityMarathonQuests()
    for quest in viewvalues(marathonQuests):
        rewardLevel = marathonTokenCountExtractor(quest)
        if rewardLevel > celebrityController.completedQuestsCount:
            continue
        for bonus in quest.getBonuses():
            if bonus.getName() != 'battleToken':
                continue
            for tokenID in bonus.getValue():
                if tokenID.startswith(TOKEN_VARIADIC_DISCOUNT_PREFIX):
                    discount = VariadicDiscount(tokenID)
                    if discount.getSelectedVehicle() is None and discount.getVehiclesByDiscount():
                        return False

    return True


def checkSacksBuyingAbility():
    sackOwnerLevel = getSackOwnerLevel()
    return sackOwnerLevel + 1 < len(SackLootBox.ALL)


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def _guestsQuestsAvailableDependenciesChecker(dependencies, itemsCache=None):
    tokens = itemsCache.items.tokens
    for dependencyType, dependencyData in viewitems(dependencies):
        if dependencyType == GuestsQuestsConsts.TOKEN:
            for tokenID, tokenCount in viewitems(dependencyData):
                if tokens.getTokenCount(tokenID) != tokenCount:
                    return False

    return True


def _getGuestRewardsActionTypeChecker(guestName, tokenType):
    tokenMask = 'ho:{}:{}'.format(guestName, tokenType)
    return lambda t: t.startswith(tokenMask)


class GuestsQuestsConfigHelper(object):
    __slots__ = ()

    @staticmethod
    @dependency.replace_none_kwargs(hoCtrl=IHolidayOpsController)
    def getHOGuestsQuestsConfig(hoCtrl=None):
        return hoCtrl.serverSettings.getGuestsQuestsConfig()

    @classmethod
    def getQuestsIDs(cls):
        config = cls.getHOGuestsQuestsConfig()
        questsIDs = []
        for guestName in GuestsQuestsTokens.GUESTS_ALL:
            questsIDs.extend([ quest.getQuestID() for quest in config.getQuestsByGuest(guestName).getQuests() ])

        return questsIDs

    @classmethod
    def hasQuestID(cls, questID):
        return questID in cls.getQuestsIDs()

    @classmethod
    def getHOQuestsByGuest(cls, guestName):
        config = cls.getHOGuestsQuestsConfig()
        return config.getQuestsByGuest(guestName)

    @classmethod
    def getAnimatedGuestQuests(cls, guestName):
        return cls._getGuestsActionQuests(guestName, GuestQuestTokenActionType.ANIM)

    @classmethod
    def getStoryGuestQuests(cls, guestName):
        return cls._getGuestsActionQuests(guestName, GuestQuestTokenActionType.STORY)

    @classmethod
    def getDecorationGuestQuests(cls, guestName):
        return cls._getGuestsActionQuests(guestName, GuestQuestTokenActionType.DECORATION)

    @classmethod
    def getGuestQuestByQuestID(cls, questID):
        for guestName in GuestsQuestsTokens.GUESTS_ALL:
            questsHolder = cls.getHOQuestsByGuest(guestName)
            quest = questsHolder.getQuestByQuestID(questID)
            if quest:
                return quest

        return None

    @classmethod
    def getGuestsActionTokens(cls, guestName, tokenType=''):
        config = cls.getHOGuestsQuestsConfig()
        quests = config.getQuestsByGuest(guestName)
        if quests:
            checker = _getGuestRewardsActionTypeChecker(guestName, tokenType)
            tokenRewards = []
            for quest in quests.getQuests():
                tokenRewards.extend(quest.getQuestTokensRewards(checker))

            return tokenRewards
        return []

    @classmethod
    def getQuestActionToken(cls, quest, tokenType=''):
        if quest is None:
            return
        else:
            guestName = cls.getGuestNameByQuest(quest)
            checker = _getGuestRewardsActionTypeChecker(guestName, tokenType)
            tokens = quest.getQuestTokensRewards(checker)
            return first(tokens)

    @classmethod
    def getQuestPrice(cls, guestQuest):
        price = guestQuest.getQuestPrice()
        currency = findFirst(None, price, HOCurrency.CRYSTAL)
        return (currency, price.get(currency, 0))

    @classmethod
    def getQuestIndex(cls, guestQuest):
        searchID = guestQuest.getQuestID()
        guestName = cls.getGuestNameByQuest(guestQuest)
        questsHolder = cls.getHOQuestsByGuest(guestName)
        for idx, quest in enumerate(questsHolder.getQuests()):
            if quest.getQuestID() == searchID:
                return idx

    @classmethod
    def isQuestAvailable(cls, guestQuest):
        return guestQuest.isQuestAvailable(_guestsQuestsAvailableDependenciesChecker)

    @classmethod
    def getGuestNameByQuest(cls, quest):
        questID = quest.getQuestID()
        for guestName in GuestsQuestsTokens.GUESTS_ALL:
            quests = cls.getHOQuestsByGuest(guestName)
            if quests is None:
                continue
            if quests.getQuestByQuestID(questID) is not None:
                return guestName

        return

    @classmethod
    def hasAnyAvailableGuestQuest(cls, guestName):
        guestQuests = cls.getHOQuestsByGuest(guestName)
        if guestQuests is None:
            return False
        else:
            for quest in guestQuests.getQuests():
                if cls.isQuestAvailable(quest):
                    return True

            return False

    @classmethod
    def getQuestsWithRewards(cls, tokenIDs):
        quests = set()
        for guestName in GuestsQuestsTokens.GUESTS_ALL:
            questsHolder = cls.getHOQuestsByGuest(guestName)
            for quest in questsHolder.getQuests():
                if any((tID for tID in tokenIDs if tID in quest.getQuestTokensRewards())):
                    quests.add(quest)

        return quests

    @classmethod
    def _getGuestsActionQuests(cls, guestName, tokenType=''):
        quests = cls.getHOQuestsByGuest(guestName)
        if quests:
            checker = _getGuestRewardsActionTypeChecker(guestName, tokenType)
            actionQuests = [ quest for quest in quests.getQuests() if any(quest.getQuestTokensRewards(checker)) ]
            return actionQuests
        return []

    @classmethod
    def _getTokensRewardCount(cls, tokenID):
        count = 0
        checker = lambda tID: tID == tokenID
        for guestName in GuestsQuestsTokens.GUESTS_ALL:
            questsHolder = cls.getHOQuestsByGuest(guestName)
            for quest in questsHolder.getQuests():
                tokens = quest.getQuestTokensRewards(checker)
                count += sum((v.get('count', 0) for v in viewvalues(tokens)))

        return count
