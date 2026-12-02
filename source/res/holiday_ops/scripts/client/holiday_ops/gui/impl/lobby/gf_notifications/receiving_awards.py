# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/receiving_awards.py
from __future__ import absolute_import
from CurrentVehicle import g_currentVehicle
from gui.impl.gen.resources import R
from gui.impl.lobby.tooltips.additional_rewards_tooltip import AdditionalRewardsTooltip
from gui.shared import g_eventBus, events, EVENT_BUS_SCOPE
from helpers import dependency, isPlayerAccount
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.receiving_rewards_model import ReceivingRewardsModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.atmosphere_level_up_model import ButtonActionType
from holiday_ops.gui.impl.lobby.action_helper import getButtonAction, ACTION_TO_STATES
from holiday_ops.gui.impl.lobby.gf_notifications.award_notification_base import AwardNotificationBase, splitHugeBonuses, customSplitBonuses, fromRawBonusesToBonuses, bonusesSortOrder
from holiday_ops.gui.impl.lobby.gf_notifications.notifications_utils import isAcceptableState
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getChallengeBonusPacker
from holiday_ops.gui.impl.lobby.tooltips.ny_gift_machine_token_tooltip import NyGiftMachineTokenTooltip
from holiday_ops.gui.impl.lobby.tooltips.guest_tooltip import GuestTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_marketplace_token_tooltip import NyMarketplaceTokenTooltip
from holiday_ops.gui.shared.events import InitialNotificationEvent
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator
from shared_utils import findFirst, first
from skeletons.gui.shared import IItemsCache
_FIRST_LVL = 1

class HOReceivingAwards(AwardNotificationBase):
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, resId, *args, **kwargs):
        model = ReceivingRewardsModel()
        super(HOReceivingAwards, self).__init__(resId, model, *args, **kwargs)
        self.__rewards = []
        self.__currentLevel = 0
        self.__buttonAction = ButtonActionType.UNDEFINED

    @property
    def viewModel(self):
        return super(HOReceivingAwards, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        data = self._getPayload()
        self.__rewards = fromRawBonusesToBonuses(data.get('bonuses', []))
        self.__currentLevel = data.get('completedLevel', 0)
        battleCount = self.__itemsCache.items.getAccountDossier().getTotalStats().getBattlesCount()
        if self.__currentLevel == _FIRST_LVL and self._isPopUp:
            g_eventBus.handleEvent(InitialNotificationEvent(eventType=InitialNotificationEvent.INITIAL_NOTIFICATION_SHOWN), scope=EVENT_BUS_SCOPE.LOBBY)
            if battleCount > 0:
                self.__processVehicleChange()
        super(HOReceivingAwards, self)._onLoading(self)

    def _canNavigate(self):
        return super(HOReceivingAwards, self)._canNavigate() and self._hoController.isEnabled()

    def _update(self):
        self.__setRewards()

    def _getEvents(self):
        return super(HOReceivingAwards, self)._getEvents() + ((self.viewModel.onClick, self._onClick),)

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.lobby.tooltips.AdditionalRewardsTooltip():
            showCount = int(event.getArgument('showedCount'))
            bonuses = customSplitBonuses(self.__rewards)
            _, secondaryBonuses = splitHugeBonuses(bonuses)
            bonuses = sorted(secondaryBonuses, key=bonusesSortOrder)[showCount:]
            bonusPackers = getChallengeBonusPacker()
            packedBonuses = []
            for bonus in bonuses:
                if bonus.isShowInGUI():
                    bonusList = bonusPackers.pack(bonus)
                    for item in bonusList:
                        packedBonuses.append(item)

            return AdditionalRewardsTooltip(packedBonuses)
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_marketplace_token_tooltip():
            return NyMarketplaceTokenTooltip()
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_guest_tooltip():
            guestType = str(event.getArgument('guestType'))
            return GuestTooltip(guestType)
        return NyGiftMachineTokenTooltip() if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip() else super(HOReceivingAwards, self).createToolTipContent(event, contentID)

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(HOReceivingAwards, self).createToolTip(event)

    def __processVehicleChange(self):
        if not isPlayerAccount():
            return
        else:
            vehicleBonus = findFirst(lambda bonus: bonus.getName() == 'vehicles', self.__rewards)
            if vehicleBonus is not None:
                vehicle, _ = first(vehicleBonus.getVehicles(), (None, None))
                if vehicle is not None:
                    g_currentVehicle.selectVehicle(vehicle.invID)
            return

    def __setRewards(self):
        bonuses = customSplitBonuses(self.__rewards)
        hugeBonuses, otherBonuses = splitHugeBonuses(bonuses)
        self.__buttonAction = self.__getRewardsAwards(self.__currentLevel, bonuses)
        with self.getViewModel().transaction() as model:
            self._tooltips.clear()
            self._fillRewardsList(rewardsList=model.hugeRewards.getItems(), bonuses=hugeBonuses, sortMethod=bonusesSortOrder, packer=getChallengeBonusPacker())
            self._fillRewardsList(rewardsList=model.rewards.getItems(), bonuses=otherBonuses, sortMethod=bonusesSortOrder, packer=getChallengeBonusPacker())
            model.setIsPopUp(self._isPopUp)
            model.setLevel(self.__currentLevel)
            model.setIsButtonDisabled(not self._canNavigate() or not isAcceptableState(self.prbEntity))
            model.setButtonAction(self.__buttonAction)

    def __getRewardsAwards(self, level, bonuses):
        action = getButtonAction(level, bonuses)
        return action if action != ButtonActionType.UNDEFINED else ButtonActionType.TOREWARDS

    def _onClick(self):
        state, instantly = ACTION_TO_STATES.get(self.__buttonAction)
        if state and self._canNavigate():
            g_eventBus.handleEvent(events.HidePopoverEvent(events.HidePopoverEvent.HIDE_POPOVER))
            state.goTo(instantly=instantly)
