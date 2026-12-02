# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/battle_results/missions_progress/ho_pbs_challenge_progress.py
from __future__ import absolute_import
import CGF
import logging
import typing
from collections import defaultdict, namedtuple
from account_helpers.settings_core.settings_constants import NewYearStorageKeys
from frameworks.wulf.view.array import fillViewModelsArray
from gui.battle_results.pbs_helpers.common import getBattleResults
from gui.battle_results.progress.progress_helpers import isQuestCompleted
from gui.impl.gen import R
from gui.impl.lobby.battle_results.missions_progress.progress_presenters_helpers import ProgressPresenterEntry
from gui.impl.lobby.battle_results.missions_progress.progression_presenter_interface import IProgressionCategoryPresenter
from gui.impl.pub.view_component import ViewComponent
from gui.server_events.conditions import Cumulativable
from gui.shared.system_factory import registerProgressionPresenter
from helpers.dependency import instance
from holiday_ops.gui.ho_constants import HOObjects
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.battle_results.progression.ho_pbs_challenges_progress_model import HoPbsChallengesProgressModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.battle_results.progression.ho_pbs_quest_progress_model import HoPbsQuestProgressModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.battle_results.progression.ho_pbs_stage_progress_model import HoPbsStageProgressModel as StageModel
from holiday_ops.gui.impl.lobby.challenge.helper import parseHoChallengeQuestsParams, packHoChallengeBonuses
from holiday_ops.gui.impl.lobby.tooltips.ho_challenge_token_tooltip import NyChallengeTokenTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_gift_machine_token_tooltip import NyGiftMachineTokenTooltip
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_challenge_token_tooltip_model import TokenType
from holiday_ops.helpers.celebrity_quests_helpers import getCelebrityQuestBonusesByFullQuestID
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator
from holiday_ops_common.ho_constants import BATTLE_PROGRESS_CATEGORY
from holiday_ops_common.ho_constants import CelebrityQuestTokenParts as QuestHelper, CelebrityBattleQuestTypes as QuestTypes
from skeletons.account_helpers.settings_core import ISettingsCore
from skeletons.gui.server_events import IEventsCache
from helpers import dependency
from skeletons.gui.shared.utils import IHangarSpace
from cgf_components.hangar_camera_manager import HangarCameraSystem
if typing.TYPE_CHECKING:
    from typing import Any, Dict, List, Optional, Union, Tuple
    from gui.impl.backport import TooltipData
    from holiday_ops.gui.server_events.event_items import CelebrityQuest
    _TooltipsData = Dict[str, Union[TooltipData, List]]
    _QuestsProgress = Dict[str, Tuple[Any, dict, dict]]
_error = logging.getLogger(__name__).error

def registerHoPbsProgressionPresenter():
    registerProgressionPresenter(BATTLE_PROGRESS_CATEGORY.HO_CHALLENGE, ProgressPresenterEntry(None, _HoPbsChallengeProgressPresenter))
    return


_ProgressInfo = namedtuple('_ProgressInfo', ('quest', 'pPrev', 'pCur', 'isReset', 'isCompleted', 'qNum', 'qType'))
_tokensMap = {'seal': TokenType.SIMPLE,
 'full_seal': TokenType.MASTERY}

class _HoPbsChallengeProgressPresenter(ViewComponent[HoPbsChallengesProgressModel], IProgressionCategoryPresenter):
    __hangarSpace = dependency.descriptor(IHangarSpace)
    __settingsCore = dependency.descriptor(ISettingsCore)

    def __init__(self, arenaUniqueID, **__):
        super(_HoPbsChallengeProgressPresenter, self).__init__(model=HoPbsChallengesProgressModel)
        self.__arenaUniqueID = arenaUniqueID
        self._tooltips = {}

    @property
    def viewModel(self):
        return self.getViewModel()

    @classmethod
    def getPathToResource(cls):
        return HoPbsChallengesProgressModel.PATH

    @classmethod
    def getViewAlias(cls):
        return R.aliases.holiday_ops.progression.HoChallenge()

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(_HoPbsChallengeProgressPresenter, self).createToolTip(event)

    def createToolTipContent(self, event, contentID):
        if event.contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip():
            return NyGiftMachineTokenTooltip()
        if event.contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_challenge_token_tooltip():
            bonusName = str(event.getArgument('name'))
            return NyChallengeTokenTooltip(_tokensMap[bonusName])
        return super(_HoPbsChallengeProgressPresenter, self).createToolTipContent(event, contentID)

    def _finalize(self):
        self._tooltips.clear()
        super(_HoPbsChallengeProgressPresenter, self)._finalize()

    def _getEvents(self):
        return ((self.viewModel.onNavigate, self.__moveToChallenge),)

    def __moveToChallenge(self):
        from holiday_ops.gui.impl.lobby.states import TournamentState
        TournamentState.goTo(instantly=True)
        if not self.__settingsCore.serverSettings.getNewYearStorage().get(NewYearStorageKeys.NY_INTRO_SHOWN, False):
            return
        cameraManager = CGF.getSystem(self.__hangarSpace.spaceID, HangarCameraSystem)
        if cameraManager:
            cameraManager.switchByCameraName(HOObjects.CHALLENGE, True)

    def _onLoading(self, *args, **kwargs):
        super(_HoPbsChallengeProgressPresenter, self)._onLoading(*args, **kwargs)
        self.__updateModel()

    def __updateModel(self):
        battleResults = getBattleResults(self.__arenaUniqueID)
        if not battleResults:
            return
        questsProgress = battleResults.reusable.personal.getQuestsProgress()
        pInfoByQids = _makeProgressInfos(questsProgress)
        if not pInfoByQids:
            return
        pInfos, pCntByQNum = _groupProgressInfoByStages(pInfoByQids)
        stageModels, tooltips = _packStageModels(questsProgress, pInfos, pCntByQNum)
        self._tooltips.update(tooltips)
        with self.viewModel.transaction() as tx:
            fillViewModelsArray(stageModels, tx.getStages())
        plugins = self.getParentView().viewModel.getPathToPlugins()
        plugins.set(self.getViewAlias(), self.getPathToResource())


def _makeProgressInfos(questsProgress):
    pInfoByQids = {}
    getQuestByID = instance(IEventsCache).getQuestByID
    for qID, qProgress in questsProgress.items():
        quest = getQuestByID(qID)
        if quest is None or not QuestHelper.isCelebrityFullQuestID(qID):
            continue
        pGroupBy, pPrev, pCur = qProgress
        if not (pPrev or max(pCur.values()) != 0):
            continue
        isCompleted = isQuestCompleted(pGroupBy, pPrev, pCur)
        _, qNum, qType = QuestHelper.getFullQuestIDSortKey(qID)
        isReset = not isCompleted and quest.bonusCond.isInRow() and pCur.get('battlesCount', 0) == 0
        pInfoByQids[qID] = _ProgressInfo(quest, {pGroupBy: pPrev}, {pGroupBy: pCur}, isReset, isCompleted, qNum, qType)

    return pInfoByQids


def _groupProgressInfoByStages(pInfoByQids):
    pInfos = []
    prevQuestNum = -1
    pCntByQNum = defaultdict(int)
    qIDs = sorted(pInfoByQids, key=QuestHelper.getFullQuestIDSortKey)
    for qID in qIDs:
        pInfo = pInfoByQids[qID]
        qNum = pInfo.qNum
        if prevQuestNum == qNum and not pInfo.isCompleted:
            pInfos[-1].append(pInfo)
        else:
            pInfos.append([pInfo])
            prevQuestNum = qNum
        pCntByQNum[pInfo.qNum] += 1

    return (pInfos, pCntByQNum)


def _packStageModels(questsProgress, pInfos, pCntByQNum):
    stageModels = []
    tooltipsData = {}
    for stage in pInfos:
        stageModel = StageModel()
        stageModels.append(stageModel)
        questModels = stageModel.getQuests()
        for pInfo in stage:
            questModel = _packQuestModelFromBattleResults(pInfo)
            questModels.addViewModel(questModel)

        _packBonusModels(stage, stageModel, tooltipsData, pCntByQNum, questsProgress)

    return (stageModels, tooltipsData)


def _packCumulativeProgress(pInfo, questModel):
    if pInfo.isReset:
        return True
    condsRoot = pInfo.quest.bonusCond.getConditions()
    if condsRoot.isEmpty():
        return False
    for questCond in condsRoot.items:
        if not isinstance(questCond, Cumulativable):
            continue
        progPerGroup = questCond.getProgressPerGroup(pInfo.pCur, pInfo.pPrev)
        for curProg, totalProg, diff, _ in progPerGroup.values():
            if not diff:
                continue
            questModel.setCurrentProgress(totalProg if pInfo.isCompleted else curProg)
            questModel.setTotalProgress(totalProg)
            questModel.setEarned(diff)
            return True

    return False


def _packQuestModelFromBattleResults(pInfo):
    params = parseHoChallengeQuestsParams(pInfo.quest)
    qModel = HoPbsQuestProgressModel()
    qModel.setDescription(pInfo.quest.getDescription())
    qModel.setIconKey(params.iconKey)
    isCumulative = _packCumulativeProgress(pInfo, qModel)
    if not isCumulative:
        if not pInfo.isCompleted:
            _error('We assume non-cumulative quests must be completed to have any progress.')
        totalProg = params.levelCondition
        qModel.setCurrentProgress(totalProg)
        qModel.setTotalProgress(totalProg)
        qModel.setEarned(totalProg)
    qModel.setIsCumulative(params.isCumulative)
    return qModel


def _packQuestModelFromCache(quest):
    params = parseHoChallengeQuestsParams(quest)
    if params.isCumulative:
        total = params.condTotal
        curr = total if quest.isCompleted() else params.condCurrent
    else:
        total = params.levelCondition
        curr = total if quest.isCompleted() else 0
    qModel = HoPbsQuestProgressModel()
    qModel.setDescription(quest.getDescription())
    qModel.setIconKey(params.iconKey)
    qModel.setTotalProgress(total)
    qModel.setCurrentProgress(curr)
    qModel.setEarned(0)
    qModel.setIsCumulative(params.isCumulative)
    return qModel


def _packBonusModels(stage, stageModel, tooltipsData, pCntByQNum, questsProgress):
    getQuestByID = instance(IEventsCache).getQuestByID
    bonusModels = stageModel.getBonuses()
    pInfo = stage[0]
    if len(stage) == 2:
        qBonuses = getCelebrityQuestBonusesByFullQuestID(pInfo.quest.getID())
        packHoChallengeBonuses(qBonuses, bonusModels, tooltipsData)
        return
    elif pCntByQNum[pInfo.qNum] == 2:
        if pInfo.isCompleted:
            rqID = _getRewardQuestIDFromQuestsProgress(pInfo, questsProgress)
            rewardQuest = getQuestByID(rqID)
            if rewardQuest:
                qBonuses = rewardQuest.getBonuses()
                packHoChallengeBonuses(qBonuses, bonusModels, tooltipsData)
                return
        qBonuses = getCelebrityQuestBonusesByFullQuestID(pInfo.quest.getID(), fullReward=True)
        packHoChallengeBonuses(qBonuses, bonusModels, tooltipsData)
        return
    else:
        singleRewardQuest = getQuestByID(QuestHelper.makeUpcomingRewardsQuestID(pInfo.qNum))
        fullRewardQuest = getQuestByID(QuestHelper.makeUpcomingRewardsQuestID(pInfo.qNum, fullReward=True))
        if singleRewardQuest is None or fullRewardQuest is None:
            return
        elif fullRewardQuest.isCompleted() or singleRewardQuest.isCompleted() and not pInfo.isCompleted:
            qBonuses = fullRewardQuest.getBonuses()
            packHoChallengeBonuses(qBonuses, bonusModels, tooltipsData)
            return
        qBonuses = singleRewardQuest.getBonuses()
        packHoChallengeBonuses(qBonuses, bonusModels, tooltipsData)
        otherQType = QuestTypes.DILIGENCE if pInfo.qType == QuestTypes.SKILL else QuestTypes.SKILL
        otherQid = QuestHelper.makeQuestIDFromDigits(otherQType, pInfo.qNum)
        otherQ = getQuestByID(otherQid)
        if otherQ:
            questModel = _packQuestModelFromCache(otherQ)
            stageModel.getQuests().addViewModel(questModel)
        return


def _getRewardQuestIDFromQuestsProgress(pInfo, questsProgress):
    if not pInfo.isCompleted:
        return
    else:
        singleRewardQid = QuestHelper.makeUpcomingRewardsQuestID(pInfo.qNum)
        fullRewardQid = QuestHelper.makeUpcomingRewardsQuestID(pInfo.qNum, True)
        hasSingle = singleRewardQid in questsProgress
        hasFull = fullRewardQid in questsProgress
        if hasSingle and hasFull:
            if pInfo.qType == QuestTypes.SKILL:
                qID = singleRewardQid
            elif pInfo.qType == QuestTypes.DILIGENCE:
                qID = fullRewardQid
            else:
                qID = None
                _error('There ought to be only two types of quests.')
        elif hasSingle:
            qID = singleRewardQid
        elif hasFull:
            qID = fullRewardQid
        else:
            qID = None
            _error('We assume that if a quest is complete we receive the reward quest in battle results.')
        return qID
