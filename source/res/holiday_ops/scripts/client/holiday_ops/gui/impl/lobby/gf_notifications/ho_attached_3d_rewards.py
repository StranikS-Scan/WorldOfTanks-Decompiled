# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/ho_attached_3d_rewards.py
from __future__ import absolute_import
from account_helpers.settings_core.settings_constants import OnceOnlyHints
import BigWorld
from frameworks.wulf import Array
from frameworks.wulf.view.array import fillViewModelsArray
from gui.Scaleform.daapi.view.lobby.customization.shared import isC11nEnabled
from gui.shared.event_dispatcher import showHangar
from gui.shared.utils import flashObject2Dict
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_attached_3d_rewards_model import HoAttached3DRewardsModel
from holiday_ops.gui.impl.lobby.gf_notifications.award_notification_base import AwardNotificationBase, MAX_HUGE_REWARDS, fromRawBonusesToBonuses
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getChallengeBonusPacker, packBonusModelAndTooltipData, formatedBonusSortOrder
from holiday_ops.helpers.holiday_ops_helper import hoCreateToolTipContentDecorator, backportTooltipDecorator
from holiday_ops.helpers.navigation import HolidayOpsNavigation
from holiday_ops.skeletons.game_control import IGFNotificationsController
from skeletons.account_helpers.settings_core import ISettingsCore
from skeletons.gui.customization import ICustomizationService
_RARITY_BONUSES_ORDER = ({'getName': 'attachment',
  'getIcon': 'attachment',
  'getRarity': 'legendary'}, {'getName': 'attachment',
  'getIcon': 'attachment',
  'getRarity': 'epic'}, {'getName': 'attachment',
  'getIcon': 'attachment',
  'getRarity': 'rare'})

def attached3DNotificationBonusSortOrder(bonusItems):
    bonus, _, __ = bonusItems
    return formatedBonusSortOrder(bonus, _RARITY_BONUSES_ORDER)


class HOAttached3DRewards(AwardNotificationBase):
    __customizationService = dependency.descriptor(ICustomizationService)
    __settingsCore = dependency.descriptor(ISettingsCore)
    __gfNotificationController = dependency.descriptor(IGFNotificationsController)

    def __init__(self, resId, *args, **kwargs):
        model = HoAttached3DRewardsModel()
        super(HOAttached3DRewards, self).__init__(resId, model, *args, **kwargs)
        self.__bonuses = []

    @property
    def viewModel(self):
        return super(HOAttached3DRewards, self).getViewModel()

    @staticmethod
    def __prepareRawData(rawData):
        rewards = {}
        for key, data in rawData.items():
            if isinstance(data, list):
                listOfBonuses = []
                for item in data:
                    listOfBonuses.append(flashObject2Dict(item))

                rewards[key] = listOfBonuses
            rewards[key] = data

        return rewards

    def _onLoading(self, *args, **kwargs):
        self.__bonuses = fromRawBonusesToBonuses(self._getPayload().get('bonuses', {}))
        super(HOAttached3DRewards, self)._onLoading(self)

    def _update(self):
        self.__setRewards()

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(HOAttached3DRewards, self).createToolTip(event)

    @hoCreateToolTipContentDecorator
    def createToolTipContent(self, event, contentID):
        return super(HOAttached3DRewards, self).createToolTipContent(event, contentID)

    def _getEvents(self):
        events = super(HOAttached3DRewards, self)._getEvents()
        return events + ((self.viewModel.onGoToExterior, self.__onGoToExterior), (self.viewModel.onGoToGarage, self.__onGoToGarage))

    def __setRewards(self):
        bonuses = self.__bonuses
        with self.getViewModel().transaction() as model:
            self._tooltips.clear()
            tempArray = Array()
            packBonusModelAndTooltipData(bonuses, tempArray, getChallengeBonusPacker(), self._tooltips, sortKey=attached3DNotificationBonusSortOrder)
            valuableBonuses = []
            for bonusModel in tempArray:
                valuableBonuses.append(bonusModel)

            hugeBonuses = valuableBonuses[:MAX_HUGE_REWARDS]
            fillViewModelsArray(hugeBonuses, model.hugeRewards.getItems())
            canNavigate = self._canNavigate() and self._hoController.isEnabled()
            model.setIsButtonDisabled(not canNavigate)
            model.setIsPopUp(self._isPopUp)
            model.setIsFirstAttach(not self.__settingsCore.serverSettings.getOnceOnlyHintsSetting(OnceOnlyHints.NEW_C11N_SECTION_HINT))

    def __onGoToExterior(self):
        BigWorld.callback(0.0, lambda : self.__customizationService.showCustomization() if isC11nEnabled() else self.__onGoToGarage())

    def __onGoToGarage(self):
        if HolidayOpsNavigation.getCurrentMenuName() is not None:
            showHangar()
        else:
            self.__gfNotificationController.selectRandomBattle(showHangar)
        return
