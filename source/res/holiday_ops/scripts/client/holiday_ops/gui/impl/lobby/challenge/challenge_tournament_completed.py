# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/challenge/challenge_tournament_completed.py
from __future__ import absolute_import
import logging
import typing
from future.utils import viewvalues
from frameworks.wulf import Array
from frameworks.wulf.view.submodel_presenter import SubModelPresenter
from gui.impl.gen import R
from gui.impl.lobby.pet_system.tooltips.pet_tooltip import PetTooltip
from gui.impl.lobby.tooltips.additional_rewards_tooltip import AdditionalRewardsTooltip
from gui.server_events.bonuses import mergeBonuses
from gui.shared.event_dispatcher import showStylePreview
from helpers import dependency, uniprof
from holiday_ops.gui.ho_constants import SyncDataKeys
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getChallengeBonusPacker, packBonusModelAndTooltipData, challengeQuestBonusSortOrder
from holiday_ops.helpers.celebrity_quests_helpers import getCelebrityMarathonQuests, getAllRewardsQuests, getCelebrityMasteryQuests
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator, hoCreateToolTipContentDecorator
from holiday_ops.preview import getVehicleCDForPreview
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops.variadic_discount import VARIADIC_DISCOUNT_NAME
from holiday_ops_common.ho_constants import CelebrityQuestTokenParts
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_completed_model import HoChallengeCompletedModel
_logger = logging.getLogger(__name__)

class ChallengeTournamentCompleted(SubModelPresenter):
    __itemsCache = dependency.descriptor(IItemsCache)
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, viewModel, parentView):
        super(ChallengeTournamentCompleted, self).__init__(viewModel, parentView)
        self._tooltips = {}
        self._remainingBonuses = []

    @property
    def viewModel(self):
        return self.getViewModel()

    @uniprof.regionDecorator(label='ho_challenge_tournament_completed', scope='enter')
    def initialize(self, *args, **kwargs):
        super(ChallengeTournamentCompleted, self).initialize(self, *args, **kwargs)
        self.__fillModel()

    @uniprof.regionDecorator(label='ho_challenge_tournament_completed', scope='exit')
    def finalize(self):
        super(ChallengeTournamentCompleted, self).finalize()

    def clear(self):
        self._tooltips.clear()
        super(ChallengeTournamentCompleted, self).clear()

    @hoCreateToolTipContentDecorator
    def createToolTipContent(self, event, contentID):
        if contentID == R.views.lobby.tooltips.AdditionalRewardsTooltip():
            showCount = int(event.getArgument('showCount', 0))
            return AdditionalRewardsTooltip(self._remainingBonuses[-showCount:], showCount)
        elif contentID == R.views.mono.pet_system.tooltips.pet_tooltip():
            tooltipData = self.getTooltipData(event)
            if tooltipData is None:
                return
            petId = tooltipData.specialArgs[0]
            return PetTooltip(petID=petId)
        else:
            return super(ChallengeTournamentCompleted, self).createToolTipContent(event, contentID)

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(ChallengeTournamentCompleted, self).createToolTip(event)

    def getTooltipData(self, event):
        tooltipId = event.getArgument('tooltipId')
        return None if tooltipId is None else self._tooltips.get(tooltipId)

    def _getEvents(self):
        events = super(ChallengeTournamentCompleted, self)._getEvents()
        return events + ((self.viewModel.onStylePreview, self.__onShowStylePreview), (self.__hoController.onDataUpdated, self.__onDataUpdated))

    def __fillModel(self):
        with self.viewModel.transaction() as tx:
            marathonQuests = getCelebrityMarathonQuests()
            if not marathonQuests:
                _logger.warning("Can't find marathon quests")
                return
            discountRewards = tx.getDiscountRewards()
            remainingRewards = tx.getRemainingRewards()
            discountRewards.clear()
            remainingRewards.clear()
            self._remainingBonuses[:] = []
            bonuses = []
            for quest in viewvalues(marathonQuests):
                bonuses.extend(quest.getBonuses())

            for q in viewvalues(getAllRewardsQuests()):
                bonuses.extend(q.getBonuses())

            for masteryQuest in viewvalues(getCelebrityMasteryQuests()):
                bonuses.extend(masteryQuest.getBonuses())

            merged = mergeBonuses(bonuses)
            tempList = Array()
            packBonusModelAndTooltipData(merged, tempList, getChallengeBonusPacker(), self._tooltips, sortKey=challengeQuestBonusSortOrder)
            for item in tempList:
                if item.getName() == VARIADIC_DISCOUNT_NAME:
                    discountRewards.addViewModel(item)
                    continue
                if item.getName() in (CelebrityQuestTokenParts.SEAL, CelebrityQuestTokenParts.FULL_SEAL, 'discount'):
                    continue
                remainingRewards.addViewModel(item)
                self._remainingBonuses.append(item)

            remainingRewards.invalidate()
            discountRewards.invalidate()

    def __onCelebActionTokenUpdated(self, _):
        self.__fillModel()

    def __onDataUpdated(self, keys, _):
        if SyncDataKeys.SELECTED_DISCOUNTS in keys:
            self.__fillModel()

    def __onShowStylePreview(self, args):
        styleIntCD = int(args.get('intCD'))
        styleItem = self.__itemsCache.items.getItemByCD(styleIntCD)
        if styleItem is None:
            return
        else:
            showStylePreview(getVehicleCDForPreview(styleItem), styleItem, styleItem.getDescription())
            return
