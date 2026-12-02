# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/friends/resource_box_presenter.py
from __future__ import absolute_import
import logging
from future.utils import listvalues
from adisp import adisp_process
from constants import PremiumConfigs
from frameworks.wulf.view.submodel_presenter import SubModelPresenter
from gui import SystemMessages
from gui.ClientUpdateManager import g_clientUpdateManager
from gui.impl.backport import BackportTooltipWindow
from gui.impl.gen import R
from gui.shared import event_dispatcher
from gui.shared.gui_items.customization.c11n_items import Style
from helpers import dependency
from holiday_ops.gui.impl.lobby.helpers import ho_bonus_packer
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import packBonusModelAndTooltipData
from holiday_ops.preview import getVehicleCDForPreview
from holiday_ops.processor import PiggyBankRewardsProcessor
from holiday_ops.skeletons.game_control import IHolidayOpsController, IFriendServiceController
from holiday_ops_common.configs.piggy_bank_config import PiggyBankItem
from shared_utils import first
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.server_events import IEventsCache
from skeletons.gui.shared import IItemsCache
_logger = logging.getLogger(__name__)

class ResourceBoxPresenter(SubModelPresenter):
    __lobbyContext = dependency.descriptor(ILobbyContext)
    __itemsCache = dependency.descriptor(IItemsCache)
    __eventsCache = dependency.descriptor(IEventsCache)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __friendsService = dependency.descriptor(IFriendServiceController)

    def __init__(self, viewModel, parentView):
        super(ResourceBoxPresenter, self).__init__(viewModel, parentView)
        self.__piggyBankProgressToken = None
        self.__tooltips = {}
        self.__isInFriendHangar = self.__friendsService.isInFriendHangar
        return

    def initialize(self, *args, **kwargs):
        super(ResourceBoxPresenter, self).initialize(*args, **kwargs)
        g_clientUpdateManager.addCallbacks({'tokens': self.__onTokensUpdate})
        self.__updateResourceBoxModel()

    def createToolTip(self, event):
        if event.contentID == R.views.common.tooltip_window.backport_tooltip_content.BackportTooltipContent():
            tooltipId = event.getArgument('tooltipId')
            window = BackportTooltipWindow(self.__tooltips[tooltipId], self.getParentWindow(), event) if tooltipId is not None else None
            if window is not None:
                window.load()
            return window
        else:
            return super(ResourceBoxPresenter, self).createToolTip(event)

    def finalize(self):
        g_clientUpdateManager.removeObjectCallbacks(self)
        super(ResourceBoxPresenter, self).finalize()

    def update(self):
        self.__updateResourceBoxModel()

    def _getEvents(self):
        events = super(ResourceBoxPresenter, self)._getEvents()
        viewModel = self.getViewModel()
        return events + ((viewModel.onGetReward, self.__onGetReward),
         (viewModel.onStylePreview, self.__onStylePreview),
         (viewModel.onOpenAnimationTrigger, self.__onOpenAnimationTrigger),
         (self.__lobbyContext.getServerSettings().onServerSettingsChange, self.__onServerSettingsChange),
         (self.__eventsCache.onSyncCompleted, self.__updateResourceBoxModel))

    def __updateResourceBoxModel(self):
        with self.getViewModel().transaction() as model:
            hiddenQuests = self.__eventsCache.getHiddenQuests()
            completedQuestsCount = 0
            maxProgressValue = 0
            receivedRewardsCount = 0
            savedTokensCount = self.__hoController.getPiggyTokensCount()
            rewards = []
            pointsForAwards = model.getPointsForAwards()
            pointsForAwards.clear()
            tokenCount = self.__getTokenCount()
            for configItem in self.__config.getItems():
                conditions = listvalues(configItem.getDependencies().get('token', {}))
                rewardsTokenQuest = None
                if conditions:
                    pointsForAwards.addNumber(conditions[0])
                    maxProgressValue = max(maxProgressValue, conditions[0])
                    rewardTokens = configItem.getRewards().get('tokens', {})
                    if rewardTokens:
                        rewardsTokenQuest = hiddenQuests.get(first(rewardTokens))
                        rewards.extend(rewardsTokenQuest.getBonuses())
                if rewardsTokenQuest and rewardsTokenQuest.isCompleted():
                    receivedRewardsCount += 1
                if tokenCount >= conditions[0]:
                    completedQuestsCount += 1

            pointsForAwards.invalidate()
            model.setSavedProgressValue(savedTokensCount)
            model.setIsOpenAnimationTriggered(self.__hoController.getIsPiggyOpenAnimationTriggered())
            if tokenCount != savedTokensCount:
                self.__hoController.setIsPiggyOpenAnimationTriggered(False)
                model.setIsOpenAnimationTriggered(False)
            rewardsModel = model.getRewards()
            rewardsModel.clear()
            packBonusModelAndTooltipData(rewards, rewardsModel, ho_bonus_packer.getChallengeBonusPacker(), self.__tooltips)
            rewardsModel.invalidate()
            model.setMaxProgressValue(maxProgressValue)
            model.setCurrentProgressValue(tokenCount)
            model.setAvailableRewardsCount(completedQuestsCount)
            model.setReceivedRewardsCount(receivedRewardsCount)
        return

    @property
    def __config(self):
        return self.__hoController.serverSettings.getPiggyBank()

    @adisp_process
    def __onGetReward(self):
        result = yield PiggyBankRewardsProcessor().request()
        if result.userMsg:
            SystemMessages.pushMessage(result.userMsg, type=SystemMessages.SM_TYPE.ErrorSimple)

    def __getTokenCount(self):
        configItem = self.__config.getItemByIndex(0)
        self.__piggyBankProgressToken = first(configItem.getDependencies().get('token', {}))
        return self.__itemsCache.items.tokens.getTokenCount(self.__piggyBankProgressToken) if self.__piggyBankProgressToken is not None else 0

    def __syncPiggyToken(self):
        tokenCount = self.__getTokenCount()
        savedTokensCount = self.__hoController.getPiggyTokensCount()
        if tokenCount != savedTokensCount:
            self.__hoController.setPiggyTokensCount(tokenCount)

    def __onOpenAnimationTrigger(self):
        self.__hoController.setIsPiggyOpenAnimationTriggered(True)
        self.getViewModel().setIsOpenAnimationTriggered(True)
        self.__syncPiggyToken()

    def __onStylePreview(self, args):
        styleIntCD = int(args.get('intCD'))
        styleItem = self.__itemsCache.items.getItemByCD(styleIntCD)
        if not isinstance(styleItem, Style):
            return
        if self.__isInFriendHangar:
            self.__friendsService.leaveFriendHangar()
        event_dispatcher.showStylePreview(getVehicleCDForPreview(styleItem), styleItem, styleItem.getDescription())

    def __onTokensUpdate(self, tokens):
        if self.__piggyBankProgressToken in tokens:
            self.__updateResourceBoxModel()

    def __onServerSettingsChange(self, diff):
        if PremiumConfigs.PIGGY_BANK in diff:
            self.__updateResourceBoxModel()
