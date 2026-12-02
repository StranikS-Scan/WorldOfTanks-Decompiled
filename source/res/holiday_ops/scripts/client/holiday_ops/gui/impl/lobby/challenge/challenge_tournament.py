# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/challenge/challenge_tournament.py
from __future__ import absolute_import
from builtins import str
import logging
import typing
from account_helpers.AccountSettings import HolidayOps
from PlayerEvents import g_playerEvents
from frameworks.wulf.view.submodel_presenter import SubModelPresenter
from gui.impl.gen import R
from gui.impl.lobby.pet_system.tooltips.pet_tooltip import PetTooltip
from gui.pet_system.requester import INVALID_PET_ID
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from gui.server_events.bonuses import PetsBonus
from gui.shared.event_dispatcher import showStylePreview
from gui.shared.utils.scheduled_notifications import SimpleNotifier
from helpers import dependency, time_utils
from holiday_ops.gui.game_control.ho_trigger_hints_controller import TriggerHintsStates
from holiday_ops.gui.ho_constants import SyncDataKeys
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.challenge_mission_model import ChallengeMissionModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_card_model import CardState, HoChallengeCardModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_progress_model import HoChallengeProgressModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_upcoming_card_model import HoChallengeUpcomingCardModel
from holiday_ops.gui.impl.lobby.challenge.helper import fillMasteryProgression, getLastMasteryQuest, packHoChallengeBonuses, parseHoChallengeQuestsParams, getMasteryProgressionRewardState
from holiday_ops.gui.impl.lobby.states import TournamentState
from holiday_ops.gui.impl.lobby.tooltips.ho_challenge_token_tooltip import NyChallengeTokenTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_gift_machine_token_tooltip import NyGiftMachineTokenTooltip
from holiday_ops.gui.shared.event_dispatcher import showHOMasteryProgressioDialog
from holiday_ops.helpers.celebrity_quests_helpers import getCelebrityMarathonQuests, getCelebrityQuestBonusesByFullQuestID, getCelebrityQuestByFullID, getRewardCelebrityQuestBonusesByID, getSealTokensCount, iterAllTypeCelebrityActiveQuestsIDs, marathonTokenCountExtractor
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator, getHolidayOpsSetting, hoCreateToolTipContentDecorator, setHolidayOpsSetting
from holiday_ops.preview import getVehicleCDForPreview
from holiday_ops.skeletons.game_control import ICelebritySceneController, IHolidayOpsController, IHolidayOpsTriggerHintsController
from holiday_ops_common.ho_constants import CelebrityQuestTokenParts, MASTERY_CHALLENGE_REWARD_TOKEN
from shared_utils import findFirst, first
from skeletons.gui.shared import IItemsCache
_logger = logging.getLogger(__name__)
if typing.TYPE_CHECKING:
    from typing import Dict
    from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_tournament_celebrity_model import HoTournamentCelebrityModel
_VISITED_MASK = {CelebrityQuestTokenParts.QUEST: HolidayOps.HO_CELEBRITY_DAY_QUESTS_VISITED_MASK}

class ChallengeTournament(SubModelPresenter):
    __celebritySceneController = dependency.descriptor(ICelebritySceneController)
    __triggerHintsController = dependency.descriptor(IHolidayOpsTriggerHintsController)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, viewModel, parentView):
        super(ChallengeTournament, self).__init__(viewModel, parentView)
        self._tooltips = {}
        self.__notifier = None
        self.__bonusedPetId = INVALID_PET_ID
        return

    @property
    def viewModel(self):
        return self.getViewModel()

    def initialize(self, *args, **kwargs):
        super(ChallengeTournament, self).initialize(self, *args, **kwargs)
        self.__celebritySceneController.onEnterChallenge()
        _setQuestCompletion()
        self.__fillProgressionBonusPetID()
        self.__notifier = SimpleNotifier(self.__getTimer, self.__onQuestsUpdated)
        with self.viewModel.transaction() as model:
            self.__updateModel(model)

    def finalize(self):
        super(ChallengeTournament, self).finalize()
        state = getLobbyStateMachine().getStateByCls(TournamentState)
        if state is not None:
            state.switchBlur(False)
        self.__celebritySceneController.onExitChallenge()
        self.__notifier.stopNotification()
        self.__notifier.clear()
        return

    @hoCreateToolTipContentDecorator
    def createToolTipContent(self, event, contentID):
        if event.contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip():
            return NyGiftMachineTokenTooltip()
        elif event.contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_challenge_token_tooltip():
            tokenType = str(event.getArgument('tokenType'))
            return NyChallengeTokenTooltip(tokenType)
        elif contentID == R.views.mono.pet_system.tooltips.pet_tooltip():
            if self.__bonusedPetId == INVALID_PET_ID:
                logging.warning('bonused PetId is invalid')
                return None
            return PetTooltip(petID=self.__bonusedPetId)
        else:
            return super(ChallengeTournament, self).createToolTipContent(event, contentID)

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(ChallengeTournament, self).createToolTip(event)

    def _getEvents(self):
        events = super(ChallengeTournament, self)._getEvents()
        return events + ((self.viewModel.onUpdateTimeTill, self.__onUpdateTimeTill),
         (self.viewModel.onVisited, self.__onVisited),
         (self.viewModel.onBlurScene, self.__onBlurScene),
         (self.viewModel.onStylePreviewShow, self.__onStylePreviewShow),
         (self.viewModel.masteryProgression.onGoToDetails, self.__onGoToDetails),
         (self.__celebritySceneController.onQuestsUpdated, self.__onQuestsUpdated),
         (self.__hoController.onDataUpdated, self.__onDataUpdated),
         (g_playerEvents.onDisconnected, self.__stopNotification))

    def _getCallbacks(self):
        return (('tokens', self.__onTokensChanged),)

    @staticmethod
    def __getTimer():
        return time_utils.getDayTimeLeft()

    def __updateModel(self, model):
        self.__setPreviousQuestQuantity(model)
        model.setQuestsQuantity(self.__celebritySceneController.questsCount)
        model.setCompletedQuestsQuantity(getSealTokensCount())
        model.setTimeTill(time_utils.getDayTimeLeft())
        self.__setQuestsInfo()
        self.__fillProgression(model)
        fillMasteryProgression(model.masteryProgression, self._tooltips)
        if self.__triggerHintsController.triggerHintsState == TriggerHintsStates.TOURNAMENT and self.__triggerHintsController.checkForTournamentRequirements():
            self.__triggerHintsController.hide()

    def __onTokensChanged(self, tokens):
        with self.viewModel.transaction() as model:
            if any((token.startswith(CelebrityQuestTokenParts.PREFIX) for token in tokens)):
                self.__updateModel(model)
            elif MASTERY_CHALLENGE_REWARD_TOKEN in tokens:
                model.masteryProgression.setRewardState(getMasteryProgressionRewardState())

    def __setPreviousQuestQuantity(self, model):
        previousQuestCount = getHolidayOpsSetting(HolidayOps.HO_CHALLENGE_LAST_QUEST_COMPLETION_COUNT) or 0
        model.setPreviousCompletedQuestsQuantity(previousQuestCount)
        setHolidayOpsSetting(HolidayOps.HO_CHALLENGE_LAST_QUEST_COMPLETION_COUNT, self.__celebritySceneController.completedQuestsCount)

    def __setQuestsInfo(self):
        if not self.viewModel:
            return
        with self.viewModel.transaction() as tx:
            dailyCardsModel = tx.getChallengeCards()
            dailyCardsModel.clear()
            upcomingCardsModel = tx.getUpcomingCards()
            upcomingCardsModel.clear()
            for token in iterAllTypeCelebrityActiveQuestsIDs():
                self.__makeChallengeCardModel(dailyCardsModel, token)

            dailyCardsLen = len(dailyCardsModel)
            if dailyCardsLen < self.__celebritySceneController.questsCount:
                self.__makeAndFillUpcomingChallengeCardModel(upcomingCardsModel, dailyCardsLen + 1)
                if dailyCardsLen == 1:
                    self.__makeAndFillUpcomingChallengeCardModel(upcomingCardsModel, dailyCardsLen + 2)
                self.__notifier.startNotification()
            else:
                self.__notifier.stopNotification()
            dailyCardsModel.invalidate()
            upcomingCardsModel.invalidate()

    def __stopNotification(self):
        self.__notifier.stopNotification()

    def __makeChallengeCardModel(self, model, token):
        firstQuestToken = token[0]
        singleBonuses = getCelebrityQuestBonusesByFullQuestID(firstQuestToken)
        fullBonuses = getCelebrityQuestBonusesByFullQuestID(firstQuestToken, fullReward=True)
        if any([singleBonuses, fullBonuses]):
            questInfo = CelebrityQuestTokenParts.getFullQuestOrderInfo(firstQuestToken)
            cardModel = HoChallengeCardModel()
            qType, qNum = questInfo
            cardModel.setIsVisited(_getQuestVisited(qType, qNum))
            cardModel.setToken(firstQuestToken)
            packHoChallengeBonuses(singleBonuses, cardModel.getSingleMissionRewards(), self._tooltips)
            packHoChallengeBonuses(fullBonuses, cardModel.getFullMissionRewards(), self._tooltips)
            self.__fillChallengeCardModel(cardModel, token)
            model.addViewModel(cardModel)

    @staticmethod
    def __fillChallengeCardModel(cardModel, token):
        hasCompletedQuest, hasIncompleteQuest = False, False
        for missionToken in token:
            quest = getCelebrityQuestByFullID(missionToken)
            if quest is None:
                return
            params = parseHoChallengeQuestsParams(quest)
            missionModel = ChallengeMissionModel()
            missionModel.setCurrentProgress(params.condCurrent)
            missionModel.setFinalProgress(params.condTotal)
            missionModel.setIsCumulative(params.isCumulative)
            missionModel.setIcon(params.iconKey)
            missionModel.setDescription(quest.getDescription())
            missionModel.setGoalValue(params.levelCondition)
            missionModel.setIsCompleted(quest.isCompleted())
            missions = cardModel.getMissions()
            missions.addViewModel(missionModel)
            questCompleted = quest.isCompleted()
            hasCompletedQuest |= questCompleted
            hasIncompleteQuest |= not questCompleted

        completionState = CardState.INPROGRESS if hasCompletedQuest and hasIncompleteQuest else (CardState.COMPLETED if hasCompletedQuest else CardState.ACTIVE)
        _setState(cardModel, completionState, token)
        return

    def __makeAndFillUpcomingChallengeCardModel(self, model, cardsLen):
        cardModel = HoChallengeUpcomingCardModel()
        singleRewardQuestID = CelebrityQuestTokenParts.makeUpcomingRewardsQuestID(cardsLen)
        bonuses = getRewardCelebrityQuestBonusesByID(singleRewardQuestID)
        packHoChallengeBonuses(bonuses, cardModel.getSingleMissionRewards(), self._tooltips)
        fullRewardQuestID = CelebrityQuestTokenParts.makeUpcomingRewardsQuestID(cardsLen, fullReward=True)
        fullBonuses = getRewardCelebrityQuestBonusesByID(fullRewardQuestID)
        packHoChallengeBonuses(fullBonuses, cardModel.getFullMissionRewards(), self._tooltips)
        model.addViewModel(cardModel)

    def __fillProgression(self, model):
        marathonQuests = getCelebrityMarathonQuests()
        if not marathonQuests:
            _logger.warning("Can't find marathon quests")
            return
        sortedMarathonQIDs = sorted(marathonQuests, key=lambda qID: int(qID.split(CelebrityQuestTokenParts.SEPARATOR)[-1]))
        progressiveRewards = model.getProgressRewards()
        progressiveRewards.clear()
        for qID in sortedMarathonQIDs:
            quest = marathonQuests[qID]
            progressModel = HoChallengeProgressModel()
            progressModel.setRewardLevel(marathonTokenCountExtractor(quest))
            packHoChallengeBonuses(quest.getBonuses(), progressModel.getRewards(), self._tooltips)
            progressiveRewards.addViewModel(progressModel)

        progressiveRewards.invalidate()

    def __fillProgressionBonusPetID(self):
        quest = getLastMasteryQuest()
        if quest is not None:
            for bonus in quest.getBonuses():
                if isinstance(bonus, PetsBonus):
                    self.__bonusedPetId = first(bonus.getValue())

        return

    def __onDataUpdated(self, keys, _):
        if SyncDataKeys.SELECTED_DISCOUNTS in keys:
            with self.viewModel.transaction() as tx:
                self.__fillProgression(tx)

    def __onVisited(self, args=None):
        with self.viewModel.transaction() as tx:
            dailyCards = tx.getChallengeCards()
            cardModel = findFirst(lambda c: c.getToken() == args.get('token'), dailyCards, None)
            if cardModel is None:
                return
            qType, qNum = CelebrityQuestTokenParts.getFullQuestOrderInfo(cardModel.getToken())
            cardModel.setIsVisited(True)
            dailyCards.invalidate()
            _setQuestVisited(qType, qNum, True)
        return

    def __onBlurScene(self, args=None):
        state = getLobbyStateMachine().getStateByCls(TournamentState)
        hasBlur = args.get('hasBlur', False)
        state.switchBlur(hasBlur)

    def __onStylePreviewShow(self, args):
        styleIntCD = int(args.get('intCD'))
        styleItem = self.__itemsCache.items.getItemByCD(styleIntCD)
        if styleItem is None:
            return
        else:
            showStylePreview(getVehicleCDForPreview(styleItem), styleItem, styleItem.getDescription())
            return

    @staticmethod
    def __onGoToDetails():
        showHOMasteryProgressioDialog()

    def __onUpdateTimeTill(self):
        self.viewModel.setTimeTill(time_utils.getDayTimeLeft())

    def __onQuestsUpdated(self):
        with self.viewModel.transaction() as tx:
            self.__updateModel(tx)


def _setQuestCompletion():
    for token in iterAllTypeCelebrityActiveQuestsIDs():
        firstQuestToken = token[0]
        firstQuest = getCelebrityQuestByFullID(firstQuestToken)
        firstQuestInfo = CelebrityQuestTokenParts.getFullQuestOrderInfo(firstQuestToken)
        firstQType, firstQInfo = firstQuestInfo
        _setQuestCompleted(firstQType, firstQInfo, firstQuest.isCompleted())


def _getQuestVisited(questType, questNum):
    return _getUIFlagBit(_VISITED_MASK[questType], questNum - 1)


def _setQuestVisited(questType, questNum, value):
    return _setUIFlagBit(_VISITED_MASK[questType], questNum - 1, value)


def _setState(cardModel, completionState, token):
    firstQuestToken = token[0]
    firstQuest = getCelebrityQuestByFullID(firstQuestToken)
    firstQuestInfo = CelebrityQuestTokenParts.getFullQuestOrderInfo(firstQuestToken)
    if completionState == CardState.COMPLETED and not _getQuestCompleted(*firstQuestInfo):
        completionState = CardState.JUSTCOMPLETED
    cardModel.setState(completionState)
    firstQType, firstQInfo = firstQuestInfo
    _setQuestCompleted(firstQType, firstQInfo, firstQuest.isCompleted())


def _getQuestCompleted(questType, questNum):
    return _getUIFlagBit(HolidayOps.HO_CELEBRITY_DAY_QUESTS_COMPLETED_MASK, questNum - 1)


def _setQuestCompleted(questType, questNum, value):
    return _setUIFlagBit(HolidayOps.HO_CELEBRITY_DAY_QUESTS_COMPLETED_MASK, questNum - 1, value)


def _getUIFlagBit(name, bitNum):
    return bool(getHolidayOpsSetting(name) >> bitNum & 1)


def _setUIFlagBit(name, bitNum, value):
    setHolidayOpsSetting(name, getHolidayOpsSetting(name) & ~(1 << bitNum) | int(value) << bitNum)
