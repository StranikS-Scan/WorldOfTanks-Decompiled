# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/challenge/challenge_guest.py
from __future__ import absolute_import
import typing
from builtins import str
from future.utils import viewitems
from frameworks.wulf.view.submodel_presenter import SubModelPresenter
from gui import SystemMessages
from gui.impl.gen import R
from gui.shared import EVENT_BUS_SCOPE
from gui.shared.event_dispatcher import showStylePreview
from gui.shared.notifications import NotificationPriorityLevel
from gui.shared.utils import decorators
from helpers import dependency, server_settings
from holiday_ops.bonuses import EconomicBonusHelper, CREDITS_BONUS, toPrettyCumulativeBonusValue
from holiday_ops.gui.ho_constants import HOTabBarChallengeView, GuestsQuestsTokens, GuestQuestTokenActionType, parseCelebrityTokenActionType
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.economic_bonus_model import EconomicBonusModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_quest_card_model import HoQuestCardModel, CardState
from holiday_ops.gui.impl.lobby.dialogs.challenge.guest_quest_purchase_confirm import GuestQuestPurchaseDialogView
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getHOCelebrityGuestRewardBonuses, guestQuestBonusSortOrder
from holiday_ops.gui.impl.lobby.tooltips.decoration_tooltip import DecorationTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_economic_bonus_tooltip import NyEconomicBonusTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_gift_machine_token_tooltip import NyGiftMachineTokenTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_market_lack_the_res_tooltip import NyMarketLackTheResTooltip
from holiday_ops.gui.shared.event_dispatcher import pushHOQuestRewardsMessage
from holiday_ops.gui.shared.events import CelebrityAnimationEvent, CelebrityStoriesEvent
from holiday_ops.helpers.celebrity_quests_helpers import GuestsQuestsConfigHelper
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator, setHolidayOpsSetting, getHolidayOpsSetting
from holiday_ops.preview import getVehicleCDForPreview
from holiday_ops.processor import BuyCelebrityQuestProcessor
from holiday_ops.skeletons.game_control import ICelebrityController, IHolidayOpsTriggerHintsController, IHolidayOpsController
from holiday_ops_common.settings import CONFIG_NAME
from holiday_ops.messenger.m_constants import SCH_CLIENT_MSG_TYPE
from skeletons.gui.customization import ICustomizationService
from skeletons.gui.game_control import IWalletController
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.shared import IItemsCache
from skeletons.gui.system_messages import ISystemMessages
from account_helpers.AccountSettings import HolidayOps
if typing.TYPE_CHECKING:
    from holiday_ops_common.configs.guests_quests_config import GuestQuest
    from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_quests_celebrity_model import HoQuestsCelebrityModel
_TAB_NAME_TO_SERVER_GUEST_ID = {HOTabBarChallengeView.GUEST_A: GuestsQuestsTokens.GUEST_A}

def tooltipDataExtractor(data):
    return data[0]


class ChallengeGuest(SubModelPresenter):
    __celebrityController = dependency.descriptor(ICelebrityController)
    __service = dependency.descriptor(ICustomizationService)
    __systemMessages = dependency.descriptor(ISystemMessages)
    __lobbyContext = dependency.descriptor(ILobbyContext)
    __wallet = dependency.descriptor(IWalletController)
    __triggerHintsController = dependency.descriptor(IHolidayOpsTriggerHintsController)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, viewModel, parentView):
        super(ChallengeGuest, self).__init__(viewModel, parentView)
        self._tooltips = {}
        self.__guestName = None
        self.__questIndex = None
        self.__questIdToIdx = {}
        self.__lastAvailableQuestID = None
        return

    @property
    def viewModel(self):
        return self.getViewModel()

    def initialize(self, *args, **kwargs):
        super(ChallengeGuest, self).initialize(self, *args, **kwargs)
        ctx = kwargs.get('ctx', {})
        tabName = ctx.get('tabName')
        self.__guestName = _TAB_NAME_TO_SERVER_GUEST_ID.get(tabName, GuestsQuestsTokens.GUEST_A)
        self._tooltips.clear()
        self.__questIdToIdx.clear()
        self.__lastAvailableQuestID = None
        self.__fillModel()
        self.__updateBonus()
        return

    def clear(self):
        super(ChallengeGuest, self).clear()
        self.__guestName = None
        self._tooltips.clear()
        self.__questIdToIdx.clear()
        self.__lastAvailableQuestID = None
        return

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_economic_bonus_tooltip():
            isMaxBonus = event.getArgument('isMaxBonus', False)
            tooltipID = event.getArgument('tooltipId', ':')
            if tooltipID in self._tooltips:
                _, index = self._tooltips[tooltipID]
            else:
                index = -1
            if isMaxBonus or index > -1:
                return NyEconomicBonusTooltip(isMaxBonus, index, self.__guestName)
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip():
            return NyGiftMachineTokenTooltip()
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_decoration_tooltip():
            toyID = event.getArgument('toyID')
            return DecorationTooltip(toyID)
        return NyMarketLackTheResTooltip(str(event.getArgument('resourceType')), int(event.getArgument('price'))) if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_market_lack_the_res_tooltip() else super(ChallengeGuest, self).createToolTipContent(event, contentID)

    @backportTooltipDecorator(dataExtractor=tooltipDataExtractor)
    def createToolTip(self, event):
        return super(ChallengeGuest, self).createToolTip(event)

    def _getListeners(self):
        return super(ChallengeGuest, self)._getListeners() + ((CelebrityStoriesEvent.STORIES_VIEW_CLOSED, self.__onActionViewClosed, EVENT_BUS_SCOPE.DEFAULT), (CelebrityAnimationEvent.ANIMATION_VIEW_CLOSED, self.__onActionViewClosed, EVENT_BUS_SCOPE.DEFAULT))

    def _getEvents(self):
        events = super(ChallengeGuest, self)._getEvents()
        serverSettings = self.__lobbyContext.getServerSettings()
        return events + ((self.viewModel.onBuyQuest, self.__onBuyQuest),
         (self.viewModel.onOpenActivity, self.__onOpenActivity),
         (self.viewModel.onShowStylePreview, self.__onShowStylePreview),
         (self.viewModel.onUpdateBonus, self.__updateBonus),
         (self.__hoController.currencies.onBalanceUpdated, self.__onBalanceUpdated),
         (serverSettings.onServerSettingsChange, self.__onServerSettingsChange),
         (self.__wallet.onWalletStatusChanged, self.__onWalletStatusChanged),
         (self.__celebrityController.onCelebCompletedTokensUpdated, self.__onCompletedTokensChanged))

    def __fillModel(self):
        with self.viewModel.transaction() as model:
            questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(self.__guestName)
            quests = questsHolder.getQuests()
            completedIdx = self.__celebrityController.getCompletedGuestQuestsCount(self.__guestName)
            model.setCompletedQuestsQuantity(completedIdx)
            model.setTotalQuestsQuantity(len(quests))
            model.setIsWalletAvailable(self.__wallet.isAvailable)
            self.__fillCards(model, quests)

    def __fillCards(self, model, quests):
        cards = model.getQuestsCelebrity()
        cards.clear()
        for idx, quest in enumerate(quests):
            questID = quest.getQuestID()
            if questID is None:
                continue
            currency, price = GuestsQuestsConfigHelper.getQuestPrice(quest)
            resourceBalance = self.__hoController.currencies.getResourceBalance(currency)
            self.__questIdToIdx[questID] = idx
            card = HoQuestCardModel()
            card.setId(questID)
            card.setPrice(price)
            card.setResource(currency)
            card.setIsNotEnough(price > resourceBalance)
            card.setState(self.__getQuestStatus(quest))
            card.setIsTriggerHintAnimationShown(self.__triggerHintsController.checkForGuestARequirements() and self.__guestName == GuestsQuestsTokens.GUEST_A)
            rewardsModel = card.getRewards()
            rewardsModel.clear()
            bonuses = self.__withFakeDecorationReward(quest.getQuestRewards())
            rewards = getHOCelebrityGuestRewardBonuses(bonuses, sortKey=guestQuestBonusSortOrder)
            for index, (bonus, tooltip) in enumerate(rewards):
                tooltipId = '{}:{}'.format(questID, index)
                bonus.setTooltipId(tooltipId)
                bonus.setIndex(index)
                rewardsModel.addViewModel(bonus)
                self._tooltips[tooltipId] = (tooltip, idx)

            cards.addViewModel(card)
            rewardsModel.invalidate()

        cards.invalidate()
        return

    @staticmethod
    def __withFakeDecorationReward(rewards):
        if not rewards:
            return rewards
        else:
            tokens = rewards.get('tokens')
            if not tokens:
                return rewards
            animTokenID = None
            for tokenID in tokens:
                _, actionType, __ = parseCelebrityTokenActionType(tokenID)
                if actionType == GuestQuestTokenActionType.DECORATION:
                    return rewards
                if actionType == GuestQuestTokenActionType.ANIM:
                    animTokenID = tokenID

            if animTokenID is None:
                return rewards
            guestName, _, level = parseCelebrityTokenActionType(animTokenID)
            decorationTokenID = GuestsQuestsTokens.generateDefaultActionToken(guestName, GuestQuestTokenActionType.DECORATION, level if level is not None else '')
            newTokens = dict(tokens)
            newTokens[decorationTokenID] = dict(tokens[animTokenID])
            newRewards = dict(rewards)
            newRewards['tokens'] = newTokens
            return newRewards

    def __onBuyQuest(self, args):
        questID = str(args.get('id'))
        questIndex = self.__questIdToIdx.get(questID)
        if self.__guestName is not None and questIndex is not None:
            self.__buyCelebrityQuest(self.__guestName, questIndex)
        return

    def __onOpenActivity(self, args):
        questID = str(args.get('id'))
        if questID is None:
            return
        else:
            quest = GuestsQuestsConfigHelper.getGuestQuestByQuestID(questID)
            tokenID = GuestsQuestsConfigHelper.getQuestActionToken(quest)
            self.__celebrityController.doActionByCelebActionToken(tokenID)
            if not getHolidayOpsSetting(HolidayOps.HO_GUEST_ACTIVITY_SHOWN):
                setHolidayOpsSetting(HolidayOps.HO_GUEST_ACTIVITY_SHOWN, True)
                with self.viewModel.transaction() as model:
                    questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(self.__guestName)
                    quests = questsHolder.getQuests()
                    self.__fillCards(model, quests)
            return

    def __onShowStylePreview(self, args):
        styleIntCD = int(args.get('intCD'))
        styleItem = self.__itemsCache.items.getItemByCD(styleIntCD)
        if styleItem is None:
            return
        else:
            showStylePreview(getVehicleCDForPreview(styleItem), styleItem, styleItem.getDescription())
            return

    def __onBalanceUpdated(self):
        self.__updateCards()

    @server_settings.serverSettingsChangeListener(CONFIG_NAME)
    def __onServerSettingsChange(self, _):
        self.__updateCards()

    def __onWalletStatusChanged(self, *_):
        with self.viewModel.transaction() as model:
            model.setIsWalletAvailable(self.__wallet.isAvailable)

    def __onCompletedTokensChanged(self):
        self.__fillModel()

    def __updateCards(self):
        with self.viewModel.transaction() as model:
            questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(self.__guestName)
            quests = questsHolder.getQuests()
            self.__fillCards(model, quests)

    def __getQuestStatus(self, quest):
        if self.__celebrityController.isGuestQuestCompleted(quest):
            if self.__lastAvailableQuestID == quest.getQuestID():
                return CardState.JUSTCOMPLETED
            return CardState.COMPLETED
        if GuestsQuestsConfigHelper.isQuestAvailable(quest):
            self.__lastAvailableQuestID = quest.getQuestID()
            return CardState.ACTIVE
        return CardState.LOCKED

    @decorators.adisp_process('holidayOps/buyCelebrityQuest')
    def __buyCelebrityQuest(self, guestName, questIndex):
        dialog = GuestQuestPurchaseDialogView(guestName, questIndex)
        result = yield BuyCelebrityQuestProcessor(guestName, questIndex, dialog).request()
        if result.success:
            serviceChannel = self.__systemMessages.proto.serviceChannel
            serviceChannel.pushClientMessage('', SCH_CLIENT_MSG_TYPE.HO_GUEST_QUEST_COMPLETED_MESSAGE, auxData=result.auxData)
            self.__questIndex = questIndex
        elif result.userMsg:
            SystemMessages.pushI18nMessage(result.userMsg, type=result.sysMsgType, priority=NotificationPriorityLevel.MEDIUM)

    def __onActionViewClosed(self, event):
        if event.ctx['justReceived']:
            self.viewModel.setIsBonusAnimated(True)
            if self.__questIndex in self.__getStyleIdxFromRewards(self.__guestName):
                questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(self.__guestName)
                quests = questsHolder.getQuests()
                quest = questsHolder.getQuestByQuestIndex(self.__questIndex)
                pushHOQuestRewardsMessage({'guestName': self.__guestName,
                 'bonuses': quest.getQuestRewards(),
                 'completedQuestsQuantity': self.__questIndex + 1,
                 'questIndex': self.__questIndex,
                 'totalQuestsQuantity': len(quests)})

    @staticmethod
    def __getStyleIdxFromRewards(guestName):
        questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(guestName)
        quests = questsHolder.getQuests()
        styleIndexes = []
        for idx, quest in enumerate(quests):
            customizations = quest.getQuestRewards().get('customizations')
            if customizations and customizations[0].get('custType') == 'style':
                styleIndexes.append(idx)

        return styleIndexes

    def __updateBonus(self):
        with self.viewModel.transaction() as model:
            bonusesData = EconomicBonusHelper.getBonusesDataInventory()
            bonusesDataMax = EconomicBonusHelper.getMaxBonuses()
            bonuses = {k:(v, bonusesDataMax[k]) for k, v in viewitems(bonusesData) if k != CREDITS_BONUS}
            activeBonus = bonusesData[CREDITS_BONUS]
            maxActiveBonus = bonusesDataMax[CREDITS_BONUS]
            model.setCurrentActiveBonus(toPrettyCumulativeBonusValue(activeBonus))
            model.setMaxActiveBonus(toPrettyCumulativeBonusValue(maxActiveBonus))
            model.setIsBonusAnimated(False)
            eBonuses = model.getEconomicBonuses()
            eBonuses.clear()
            for bonusName, (value, maxValue) in viewitems(bonuses):
                eBonus = EconomicBonusModel()
                eBonus.setBonusName(bonusName)
                eBonus.setBonusValue(toPrettyCumulativeBonusValue(value))
                eBonus.setMaxBonus(toPrettyCumulativeBonusValue(maxValue))
                eBonuses.addViewModel(eBonus)

            eBonuses.invalidate()
