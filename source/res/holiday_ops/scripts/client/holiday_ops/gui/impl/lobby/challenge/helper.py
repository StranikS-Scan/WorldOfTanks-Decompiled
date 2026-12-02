# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/challenge/helper.py
from __future__ import absolute_import
import logging
import typing
from gui.Scaleform.daapi.view.lobby.missions.cards_formatters import MissionBonusAndPostBattleCondFormatter
from gui.Scaleform.genConsts.MISSIONS_ALIASES import MISSIONS_ALIASES
from gui.server_events.conditions import Win
from helpers import dependency
from helpers_common import reprSlots
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_mastery_progression_model import RewardState
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.mastery_progression_reward_level_model import MasteryProgressionRewardLevelModel
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getChallengeBonusPacker, getMasteryProgressionBonusPacker, packBonusModelAndTooltipData
from holiday_ops.helpers.celebrity_quests_helpers import getCelebrityMasteryQuests, getFullSealTokensCount, masteryProgressionTokenCountExtractor
from holiday_ops.helpers.holiday_ops_helper import getAdvancedBonusName
from holiday_ops_common.ho_constants import CelebrityQuestTokenParts, MASTERY_CHALLENGE_REWARD_TOKEN, MASTERY_CHALLENGE_REWARD_RECEIVED_TOKEN, MASTERY_CHALLENGE_DISCOUNT_TOKEN
from shared_utils import findFirst, first
from skeletons.gui.shared import IItemsCache
_logger = logging.getLogger(__name__)
if typing.TYPE_CHECKING:
    from typing import Dict, Optional, List
    from frameworks.wulf import Array
    from gui.impl.backport import TooltipData
    from gui.impl.gen.view_models.common.missions.bonuses.bonus_model import BonusModel
    from gui.server_events.bonuses import SimpleBonus
    from gui.shared.missions.packers.bonus import BonusUIPacker
    from holiday_ops.gui.server_events.event_items import CelebrityQuest
    from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_mastery_progression_model import HoMasteryProgressionModel
STYLE_3D = 'customizations_style_3d'
VEHICLES = 'vehicles'
PETS = 'pets'
OVERLAY_BONUS_NAMES = (STYLE_3D, VEHICLES, PETS)

def getSortedMasteryQuestsIDs(quests):
    if not quests:
        _logger.warning('Can not find mastery progression quests')
        return None
    else:
        return sorted(quests, key=lambda qID: int(qID.split(CelebrityQuestTokenParts.SEPARATOR)[-1]))


def getLastMasteryQuest():
    quests = getCelebrityMasteryQuests()
    sortedQuestIDs = getSortedMasteryQuestsIDs(quests)
    return None if sortedQuestIDs is None else quests[sortedQuestIDs[-1]]


def fillMasteryProgression(masteryProgression, tooltipsData=None):
    quests = getCelebrityMasteryQuests()
    sortedQIDs = getSortedMasteryQuestsIDs(quests)
    if sortedQIDs is None:
        return
    else:
        masteryProgression.setCurrentProgress(getFullSealTokensCount())
        masteryProgression.setHasOverlay(_getHasOverlay())
        masteryProgression.setRewardState(getMasteryProgressionRewardState())
        levelsModel = masteryProgression.getRewardsLevels()
        levelsModel.clear()
        for qID in sortedQIDs:
            quest = quests[qID]
            progressModel = MasteryProgressionRewardLevelModel()
            progressModel.setProgress(masteryProgressionTokenCountExtractor(quest))
            packBonusModelAndTooltipData(quest.getBonuses(), progressModel.getRewards(), getMasteryProgressionBonusPacker(), tooltipsData)
            levelsModel.addViewModel(progressModel)

        levelsModel.invalidate()
        return


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def getMasteryProgressionRewardState(itemsCache=None):
    tokens = itemsCache.items.tokens
    return RewardState.OBTAINED if tokens.getToken(MASTERY_CHALLENGE_REWARD_TOKEN) or tokens.getToken(MASTERY_CHALLENGE_REWARD_RECEIVED_TOKEN) else RewardState.AVAILABLE


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def getMasteryDiscountPercent(itemsCache=None):
    discountTokens = itemsCache.items.tokens.getTokensByPrefixAndPostfix(prefix=MASTERY_CHALLENGE_DISCOUNT_TOKEN)
    tokenID = first(discountTokens)
    if tokenID is None:
        return 0
    else:
        try:
            return int(tokenID[len(MASTERY_CHALLENGE_DISCOUNT_TOKEN):])
        except (ValueError, IndexError):
            _logger.warning('Failed to parse mastery discount token: %s', tokenID)
            return 0

        return


def _getHasOverlay():
    return any((getAdvancedBonusName(bonus) in OVERLAY_BONUS_NAMES for bonus in getLastMasteryQuest().getBonuses()))


def getMasteryBonus():
    lastMasteryQuest = getLastMasteryQuest()
    if lastMasteryQuest is None:
        return
    else:
        for bonus in lastMasteryQuest.getBonuses():
            bonusName = getAdvancedBonusName(bonus)
            if bonusName in OVERLAY_BONUS_NAMES:
                return bonus

        return


class HoChallengeQuestParams(object):
    __slots__ = ('iconKey', 'isCumulative', 'condCurrent', 'condTotal', 'levelCondition')

    def __init__(self, iconKey, isCumulative, condCurrent, condTotal, levelCondition):
        self.iconKey = iconKey
        self.isCumulative = isCumulative
        self.condCurrent = condCurrent
        self.condTotal = condTotal
        self.levelCondition = levelCondition

    __repr__ = reprSlots


class HoChallengeCondFormatter(MissionBonusAndPostBattleCondFormatter):

    def _packCondition(self, *args, **kwargs):
        pass

    def _getFormattedField(self, *args, **kwargs):
        pass

    def _packSeparator(self, key):
        pass

    def _packConditions(self, *args, **kwargs):
        pass


def parseHoChallengeQuestsParams(quest, condFormatter=HoChallengeCondFormatter()):
    activeQuestCurrent = activeQuestTotal = levelCondition = 0
    currConditions = first(condFormatter.format(quest))
    postBattleConditions = quest.postBattleCond.getConditions()
    anyCumulative = findFirst(lambda c: c.progressType == MISSIONS_ALIASES.CUMULATIVE, currConditions)
    if anyCumulative is not None:
        activeQuestCurrent, activeQuestTotal = anyCumulative.current, anyCumulative.total
        levelCondition = anyCumulative.total
    else:
        for item in postBattleConditions.items:
            data = item.getData()
            if data.get('max'):
                levelCondition = data.get('max')[0][1]
            if data.get('greaterOrEqual'):
                levelCondition = data.get('greaterOrEqual')[0][1]
            if not data and isinstance(item, Win):
                levelCondition = 1

    iconKey = currConditions[0].iconKey
    if iconKey == 'battles' and len(currConditions) == 2 and any((c.iconKey == 'win' for c in currConditions)):
        iconKey = 'win'
    return HoChallengeQuestParams(iconKey, anyCumulative is not None, activeQuestCurrent, activeQuestTotal, levelCondition)


def packHoChallengeBonuses(questBonuses, modelBonuses, tooltipsData=None, packer=getChallengeBonusPacker()):
    packBonusModelAndTooltipData(questBonuses, modelBonuses, packer, tooltipsData)
