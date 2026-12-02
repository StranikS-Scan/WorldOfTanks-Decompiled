# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/game_control/awards_controller.py
from __future__ import absolute_import
import logging
from chat_shared import SYS_MESSAGE_TYPE
from constants import INVOICE_ASSET
from gui.game_control.AwardController import ServiceChannelHandler, MultiTypeServiceChannelHandler, CustomizationRewardHandler, AwardController, BattlePassRewardHandler
from gui.server_events.bonuses import getMergedBonusesFromDicts, PetsBonus
from helpers import dependency
from holiday_ops.gui.ho_constants import HO_ATM_AWARD_SCREEN_LEVELS, HO_LEVEL_PREFIX
from holiday_ops.gui.impl.lobby.challenge.helper import getLastMasteryQuest
from holiday_ops.gui.impl.lobby.gf_notifications.ho_challenge_rewards import checkAnyValuableBonus
from holiday_ops.gui.server_events.events_constants import CELEBRITY_MARATHON_PREFIX, CELEBRITY_MARATHON_MASTERY_PREFIX, HO_PIGGY_BANK_MARATHON_PREFIX
from holiday_ops.gui.shared.event_dispatcher import showHOLevelUpWindow, pushHOLevelUpMessage, pushHOChallengeRewardsMessage, pushHOMasteryRewardsMessage, pushHOPiggyBankSingleRewardMessage, pushHOPiggyBankMultipleRewardsMessage, showHOPetRewardWindow, pushHOAttached3DRewardsMessage, pushHOSackOwnerMissionCompletedMessage
from holiday_ops.helpers.celebrity_quests_helpers import getSackOwnerLevel
from holiday_ops.helpers.ho_piggy_bank_helper import PiggyBankConfigHelper
from holiday_ops.helpers.ho_sacks_helper import sacksQuestsFilter
from holiday_ops.helpers.holiday_ops_helper import parseHOLevelToken
from holiday_ops.skeletons.game_control import ICelebritySceneController, IHolidayOpsController, IHolidayOpsTutorialController
from items.components.c11n_constants import Rarity
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.system_messages import ISystemMessages
_logger = logging.getLogger(__name__)

class HOAwardController(AwardController):

    def postponeOrCall(self, handler, ctx, priority=0):
        if self.canShow():
            handler(ctx)
        else:
            _logger.debug('Postponed award call: %s, %s', handler, ctx)
            self._delayedHandlers.insert(0 if isinstance(handler, BattlePassRewardHandler) else len(self._delayedHandlers), (handler, ctx, priority))

    def handlePostponed(self, *_):
        self._delayedHandlers.sort(key=lambda delayedHandler: delayedHandler[2])
        while self.canShow() and self._delayedHandlers:
            handler, ctx, priority = self._delayedHandlers.pop()
            _logger.debug('Calling postponed award handler: %s, %s %d', handler, ctx, priority)
            handler(ctx)


class HOServiceChannelHandler(ServiceChannelHandler):
    PRIORITY = 0

    def handle(self, *args):
        if self._needToShowAward(args):
            self._awardCtrl.postponeOrCall(self._showAward, args, self.PRIORITY)


class HOAtmosphereHandler(HOServiceChannelHandler):
    PRIORITY = 1
    __lobbyContext = dependency.descriptor(ILobbyContext)

    def __init__(self, awardCtrl):
        super(HOAtmosphereHandler, self).__init__(SYS_MESSAGE_TYPE.tokenQuests.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        if not super(HOAtmosphereHandler, self)._needToShowAward(ctx):
            return False
        _, message = ctx
        isNewYearToken = False
        for token in message.data.get('completedQuestIDs', ''):
            if parseHOLevelToken(token) in HO_ATM_AWARD_SCREEN_LEVELS:
                isNewYearToken = True
                break

        return isNewYearToken

    def _showAward(self, ctx):
        self.__showLevelUpWindow(ctx[-1].data)

    def __showLevelUpWindow(self, data):
        completedQuestIDs = data.get('completedQuestIDs', set())
        allQuests = self.eventsCache.getQuestsByIDs(completedQuestIDs)
        rewards = {parseHOLevelToken(qID):allQuests[qID].getBonuses() for qID in completedQuestIDs if qID.startswith(HO_LEVEL_PREFIX) and allQuests.get(qID) is not None}
        if rewards:
            levels = [ level for level in sorted(rewards.keys()) if level in HO_ATM_AWARD_SCREEN_LEVELS ]
            self.__showWindow({'completedLevels': levels,
             'levelRewards': rewards})

    @classmethod
    def __showWindow(cls, ctx):
        showHOLevelUpWindow(**ctx)


class HOReceivingAwardsHandler(HOServiceChannelHandler):
    PRIORITY = -1

    def __init__(self, awardCtrl):
        super(HOReceivingAwardsHandler, self).__init__(SYS_MESSAGE_TYPE.tokenQuests.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        if not super(HOReceivingAwardsHandler, self)._needToShowAward(ctx):
            return False
        else:
            _, message = ctx
            for token in message.data.get('completedQuestIDs', ''):
                levelToken = parseHOLevelToken(token)
                if levelToken is not None and levelToken not in HO_ATM_AWARD_SCREEN_LEVELS:
                    return True

            return False

    def _showAward(self, ctx):
        data = ctx[-1].data
        completedQuestIDs = data.get('completedQuestIDs', set())
        allQuests = self.eventsCache.getQuestsByIDs(completedQuestIDs)
        rewardsPerLevel = {parseHOLevelToken(qID):allQuests[qID].getRawBonuses() for qID in completedQuestIDs if qID.startswith(HO_LEVEL_PREFIX) and allQuests.get(qID) is not None}
        for level in sorted(rewardsPerLevel.keys()):
            rewards = rewardsPerLevel[level]
            if level not in HO_ATM_AWARD_SCREEN_LEVELS:
                pushHOLevelUpMessage({'completedLevel': level,
                 'bonuses': rewards})


class HOCelebrityHandler(HOServiceChannelHandler):
    PRIORITY = -1
    __celebritySceneController = dependency.descriptor(ICelebritySceneController)

    def __init__(self, awardCtrl):
        super(HOCelebrityHandler, self).__init__(SYS_MESSAGE_TYPE.tokenQuests.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        if not super(HOCelebrityHandler, self)._needToShowAward(ctx):
            return False
        _, message = ctx
        completedQuestIDs = message.data.get('completedQuestIDs', set())
        return any((qID.startswith(CELEBRITY_MARATHON_PREFIX) and not qID.startswith(CELEBRITY_MARATHON_MASTERY_PREFIX) for qID in completedQuestIDs))

    def _showAward(self, ctx):
        completedQuestIDs = ctx[-1].data.get('completedQuestIDs', set())
        allQuests = self.eventsCache.getQuestsByIDs(completedQuestIDs)
        bonuses = []
        rawBonuses = []
        for qID in completedQuestIDs:
            if qID.startswith(CELEBRITY_MARATHON_PREFIX) and allQuests.get(qID) is not None:
                bonuses.extend(allQuests[qID].getBonuses())
                rawBonuses.append(allQuests[qID].getRawBonuses())

        if checkAnyValuableBonus(bonuses):
            mergedBonuses = getMergedBonusesFromDicts(rawBonuses)
            pushHOChallengeRewardsMessage({'bonuses': mergedBonuses,
             'completedQuestsCount': self.__celebritySceneController.completedQuestsCount})
        return


class HOCelebrityMasteryHandler(HOServiceChannelHandler):
    PRIORITY = -1
    REWARDS_WITH_VIDEO = (PetsBonus,)

    def __init__(self, awardCtrl):
        super(HOCelebrityMasteryHandler, self).__init__(SYS_MESSAGE_TYPE.tokenQuests.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        if not super(HOCelebrityMasteryHandler, self)._needToShowAward(ctx):
            return False
        else:
            completedQuestIDs = ctx[-1].data.get('completedQuestIDs', set())
            if not any((qID.startswith(CELEBRITY_MARATHON_MASTERY_PREFIX) for qID in completedQuestIDs)):
                return False
            mainMasteryQuest = getLastMasteryQuest()
            if mainMasteryQuest is None:
                return False
            hasVideoReward = any((isinstance(bonus, self.REWARDS_WITH_VIDEO) for bonus in mainMasteryQuest.getBonuses()))
            return mainMasteryQuest.getID() in completedQuestIDs and not hasVideoReward

    def _showAward(self, ctx):
        mainMasteryQuest = getLastMasteryQuest()
        if mainMasteryQuest is not None:
            pushHOMasteryRewardsMessage({'bonuses': mainMasteryQuest.getRawBonuses()})
        return


class HOLootBoxReceivedHandler(MultiTypeServiceChannelHandler):
    _hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, awardCtrl):
        super(HOLootBoxReceivedHandler, self).__init__((SYS_MESSAGE_TYPE.battleResults.index(), SYS_MESSAGE_TYPE.invoiceReceived.index(), SYS_MESSAGE_TYPE.tokenQuests.index()), awardCtrl)

    def _showAward(self, ctx):
        _, message = ctx
        if message.type == SYS_MESSAGE_TYPE.invoiceReceived.index() and message.data.get('assetType', None) in (INVOICE_ASSET.DATA, INVOICE_ASSET.PURCHASE):
            tokens = message.data.get('data', {}).get('tokens', {})
        else:
            tokens = message.data.get('tokens', {})
        self._hoController.prepareNotifications(tokens)
        return


class HOPiggyRewardHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(HOPiggyRewardHandler, self).__init__(SYS_MESSAGE_TYPE.tokenQuests.index(), awardCtrl)
        self.__qIDs = []

    def _needToShowAward(self, ctx):
        if not super(HOPiggyRewardHandler, self)._needToShowAward(ctx):
            return False
        _, message = ctx
        completedQuestIDs = message.data.get('completedQuestIDs', set())
        self.__qIDs = PiggyBankConfigHelper.questsFilter(completedQuestIDs)
        return bool(self.__qIDs)

    def _showAward(self, _):
        allQuests = self.eventsCache.getQuestsByIDs(self.__qIDs)
        bonuses = [ allQuests[qID].getRawBonuses() for qID in self.__qIDs if qID.startswith(HO_PIGGY_BANK_MARATHON_PREFIX) and allQuests.get(qID) is not None ]
        data = {'bonuses': bonuses}
        if len(self.__qIDs) == 1:
            pushHOPiggyBankSingleRewardMessage(data)
        else:
            pushHOPiggyBankMultipleRewardsMessage(data)
        return


class HOSackOwnerMissionRewardHandler(ServiceChannelHandler):
    __systemMessages = dependency.descriptor(ISystemMessages)
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, awardCtrl):
        super(HOSackOwnerMissionRewardHandler, self).__init__(SYS_MESSAGE_TYPE.battleResults.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        if not super(HOSackOwnerMissionRewardHandler, self)._needToShowAward(ctx):
            return False
        _, message = ctx
        return any(sacksQuestsFilter(message.data.get('completedQuestIDs', set())))

    def _showAward(self, _):
        pushHOSackOwnerMissionCompletedMessage({'missionsCompleted': self.__hoController.sacksHelper.getMissionsCompleted(),
         'missionsTotal': self.__hoController.sacksHelper.getMissionsTotal(),
         'sackOwnerLevel': getSackOwnerLevel() + 1})


class HOPetPurchaseRewardHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(HOPetPurchaseRewardHandler, self).__init__(SYS_MESSAGE_TYPE.petBuy.index(), awardCtrl)

    def _showAward(self, ctx):
        _, message = ctx
        petID = message.data.get('petID')
        showHOPetRewardWindow(petID)


class HOPetAcquireRewardHandler(ServiceChannelHandler):

    def __init__(self, awardCtrl):
        super(HOPetAcquireRewardHandler, self).__init__(SYS_MESSAGE_TYPE.tokenQuests.index(), awardCtrl)

    def _needToShowAward(self, ctx):
        if not super(HOPetAcquireRewardHandler, self)._needToShowAward(ctx):
            return False
        _, message = ctx
        return 'pets' in message.data

    def _showAward(self, ctx):
        _, message = ctx
        pets = message.data.get('pets', set())
        if pets:
            petID = next(iter(pets))
            showHOPetRewardWindow(petID)


class HOCustomizationRewardHandler(CustomizationRewardHandler):
    _hoTutorial = dependency.descriptor(IHolidayOpsTutorialController)

    def __init__(self, awardCtrl):
        super(HOCustomizationRewardHandler, self).__init__(awardCtrl)
        self._delayedSpecialElements = []

    def fini(self):
        super(HOCustomizationRewardHandler, self).fini()
        self._delayedSpecialElements = None
        return

    def _showAward(self, ctx):
        messageData = ctx[1].data
        completedQuestIDs = messageData.get('completedQuestIDs', set())
        isCelebrityMarathonTokens = any((qID.startswith(CELEBRITY_MARATHON_PREFIX) and not qID.startswith(CELEBRITY_MARATHON_MASTERY_PREFIX) for qID in completedQuestIDs))
        for elemInfo in self._getAttachments(ctx):
            if ctx[1].type != SYS_MESSAGE_TYPE.battleResults.index() and not isCelebrityMarathonTokens:
                for delayedElem in self._delayedSpecialElements:
                    if delayedElem.elemData.get('id') == elemInfo.elemData.get('id'):
                        delayedElem.elemData['value'] += elemInfo.elemData['value']
                        break
                else:
                    self._delayedSpecialElements.append(elemInfo)

        self._delayedSpecialElements.sort(key=self.sortedMethod)
        if self._hangarSpace.spaceInited:
            self._onSpaceCreate()
        else:
            self._hangarSpace.onSpaceCreate += self._onSpaceCreate

    def _showReward(self):
        if not self._delayedSpecialElements:
            return
        for elemData, element in self._delayedSpecialElements:
            if element.rarity not in Rarity.UI_EFFECT:
                pushHOAttached3DRewardsMessage({'bonuses': {'customizations': [elemData.copy()]}})

        self._delayedSpecialElements = []

    def _onSpaceCreate(self):
        self._hangarSpace.onSpaceCreate -= self._onSpaceCreate
        if self._hoTutorial.canStartTutorial():
            self._hoTutorial.onIntroEnd += self._onInterruptClosed
            return
        self._showReward()

    def _onInterruptClosed(self, *_):
        if self._delayedSpecialElements:
            self._showReward()
