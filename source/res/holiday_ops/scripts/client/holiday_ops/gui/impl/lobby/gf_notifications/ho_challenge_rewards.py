# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/ho_challenge_rewards.py
from __future__ import absolute_import
import typing
from frameworks.wulf import Array
from frameworks.wulf.view.array import fillViewModelsArray
from gui.impl.gen import R
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_challenge_rewards_model import HoChallengeRewardsModel
from holiday_ops.gui.impl.lobby.gf_notifications.award_notification_base import AwardNotificationBase, MAX_HUGE_REWARDS, MAX_ADD_REWARDS, fromRawBonusesToBonuses
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getChallengeBonusPacker, packBonusModelAndTooltipData, formatedBonusSortOrder, isBonusInOrder
from holiday_ops.gui.impl.lobby.tooltips.ny_gift_machine_token_tooltip import NyGiftMachineTokenTooltip
from holiday_ops.helpers.holiday_ops_helper import hoCreateToolTipContentDecorator, backportTooltipDecorator, ADDITIONAL_BONUS_NAME_GETTERS, getAdvancedBonusName
from holiday_ops.skeletons.game_control import ICelebritySceneController
from shared_utils import first
if typing.TYPE_CHECKING:
    from gui.server_events.bonuses import SimpleBonus
    from gui.impl.gen.view_models.common.bonus_model import BonusModel
_VALUABLE_BONUSES_NAMES = ('tmanToken', 'customizations_style', 'customizations_style_3d', 'attachment', 'variadicDiscount', 'singleAchievements')
BONUSES_ORDER = ('tmanToken', 'customizations_style', 'vehicles', 'playerBadges', 'singleAchievements')

def __getAdditionalNameItems(bonus):
    item, _ = first(bonus.getItems().items())
    return item.descriptor.name if item is not None else bonus.getName()


BONUS_NAME_GETTERS = {'items': __getAdditionalNameItems}
BONUS_NAME_GETTERS.update(ADDITIONAL_BONUS_NAME_GETTERS)

def _isModernizedBonus(bonusName):
    return bonusName.startswith('modernized')


def isValuableBonus(bonus):
    bonusName = getAdvancedBonusName(bonus, BONUS_NAME_GETTERS)
    return bonusName in _VALUABLE_BONUSES_NAMES or _isModernizedBonus(bonusName)


def checkAnyValuableBonus(bonuses):
    return any((isValuableBonus(bonus) for bonus in bonuses))


_VALUABLE_BONUSES_ORDER = ({'getName': 'customizations',
  'getIcon': 'attachment',
  'getRarity': 'legendary'},
 {'getName': 'customizations',
  'getIcon': 'attachment',
  'getRarity': 'epic'},
 {'getName': 'customizations',
  'getIcon': 'attachment',
  'getRarity': 'rare'},
 {'getName': 'tmanToken'},
 {'getName': 'items',
  'getOverlayType': 'equipmentModernized_3'},
 {'getName': 'items',
  'getOverlayType': 'equipmentModernized_2'},
 {'getName': 'items',
  'getOverlayType': 'equipmentModernized_1'},
 {'getName': 'customizations',
  'getIcon': 'style_3d'},
 {'getName': 'customizations',
  'getIcon': 'style'},
 {'getName': 'customizations',
  'getIcon': 'projectionDecal'},
 {'getName': 'customizations',
  'getIcon': 'inscription'},
 {'getName': 'variadicDiscount',
  'getLevel': '11'},
 {'getName': 'variadicDiscount',
  'getLevel': '10'},
 {'getName': 'variadicDiscount',
  'getLevel': '9'},
 {'getName': 'variadicDiscount',
  'getLevel': '8'},
 {'getName': 'variadicDiscount',
  'getLevel': '7'},
 {'getName': 'variadicDiscount',
  'getLevel': '6'},
 {'getName': 'variadicDiscount',
  'getLevel': '5'},
 {'getName': 'dossier_achievement'})

def isValuableBonusModel(bonusModel):
    return isBonusInOrder(bonusModel, _VALUABLE_BONUSES_ORDER)


def challengeNotificationBonusSortOrder(bonusItems):
    bonus, _, __ = bonusItems
    return formatedBonusSortOrder(bonus, _VALUABLE_BONUSES_ORDER)


def _bonusesSortOrder(bonus):
    bonusName = getAdvancedBonusName(bonus, BONUS_NAME_GETTERS)
    return BONUSES_ORDER.index(bonusName) if bonusName in BONUSES_ORDER else len(BONUSES_ORDER)


class HOChallengeRewards(AwardNotificationBase):
    __celebritySceneController = dependency.descriptor(ICelebritySceneController)

    def __init__(self, resId, *args, **kwargs):
        model = HoChallengeRewardsModel()
        super(HOChallengeRewards, self).__init__(resId, model, *args, **kwargs)
        self.__bonuses = []
        self.__completedQuestsCount = 0

    @property
    def viewModel(self):
        return super(HOChallengeRewards, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        data = self._getPayload()
        self.__bonuses = fromRawBonusesToBonuses(data.get('bonuses', {}))
        self.__completedQuestsCount = data.get('completedQuestsCount', 0)
        super(HOChallengeRewards, self)._onLoading(self)

    def _update(self):
        self.__setRewards()

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(HOChallengeRewards, self).createToolTip(event)

    @hoCreateToolTipContentDecorator
    def createToolTipContent(self, event, contentID):
        return NyGiftMachineTokenTooltip() if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip() else super(HOChallengeRewards, self).createToolTipContent(event, contentID)

    def __setRewards(self):
        bonuses = self.__bonuses
        with self.getViewModel().transaction() as model:
            self._tooltips.clear()
            tempArray = Array()
            packBonusModelAndTooltipData(bonuses, tempArray, getChallengeBonusPacker(), self._tooltips, sortKey=challengeNotificationBonusSortOrder)
            valuableBonuses = []
            for bonusModel in tempArray:
                if isValuableBonusModel(bonusModel):
                    valuableBonuses.append(bonusModel)

            hugeBonuses = valuableBonuses[:MAX_HUGE_REWARDS]
            addBonuses = valuableBonuses[MAX_HUGE_REWARDS:MAX_HUGE_REWARDS + MAX_ADD_REWARDS]
            fillViewModelsArray(hugeBonuses, model.hugeRewards.getItems())
            fillViewModelsArray(addBonuses, model.rewards.getItems())
            model.setIsPopUp(self._isPopUp)
            model.setCompletedQuestsQuantity(self.__completedQuestsCount)
            model.setTotalQuestsQuantity(self.__celebritySceneController.questsCount)
            model.setQuestsQuantity(self.__celebritySceneController.questsCount)
