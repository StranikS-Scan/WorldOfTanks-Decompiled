# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/challenge/ho_mastery_progression_overlay.py
from __future__ import absolute_import, division
import logging
import typing
from frameworks.wulf import ViewSettings, WindowLayer
from gui import SystemMessages
from gui.ClientUpdateManager import g_clientUpdateManager
from gui.customization.shared import getSingleVehicleForCustomization
from gui.game_control.wallet import WalletController
from gui.impl.gen import R
from gui.impl.lobby.common.view_wrappers import createBackportTooltipDecorator
from gui.impl.lobby.pet_system.states import PetStorageState
from gui.impl.pub import ViewImpl
from gui.impl.pub.dialog_window import DialogFlags
from gui.impl.pub.lobby_window import LobbyWindow
from gui.pet_system.requester import INVALID_PET_ID
from gui.server_events.bonuses import PetsBonus
from gui.shared.event_dispatcher import showStylePreview, showVehiclePreview
from gui.shared.money import Currency, Money
from gui.shared.notifications import NotificationPriorityLevel
from gui.shared.utils import decorators
from gui.shared.view_helpers.blur_manager import CachedBlur
from helpers import dependency
from helpers.server_settings import serverSettingsChangeListener
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_purchase_model import PurchaseState
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_mastery_progression_overlay_model import HoMasteryProgressionOverlayModel
from holiday_ops.gui.impl.lobby.challenge.helper import OVERLAY_BONUS_NAMES, fillMasteryProgression, getSortedMasteryQuestsIDs
from holiday_ops.gui.impl.lobby.dialogs.dialog_helper import initBalance
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getMasteryProgressionBonusPacker, packBonusModelAndTooltipData
from holiday_ops.gui.impl.lobby.tooltips.ho_challenge_token_tooltip import NyChallengeTokenTooltip
from holiday_ops.gui.shop import showBuyGoldForMasteryReward
from holiday_ops.helpers.celebrity_quests_helpers import getCelebrityMasteryQuests
from holiday_ops.helpers.holiday_ops_helper import getAdvancedBonusName, getMasteryChallengeRewardConfig
from holiday_ops.gui.impl.lobby.challenge.helper import getMasteryDiscountPercent
from holiday_ops.messenger.m_constants import SCH_CLIENT_MSG_TYPE
from holiday_ops.processor import BuyMasteryRewardProcessor
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common.ho_constants import CelebrityQuestTokenParts, MASTERY_CHALLENGE_REWARD_TOKEN, MASTERY_CHALLENGE_REWARD_RECEIVED_TOKEN, MASTERY_CHALLENGE_DISCOUNT_TOKEN
from math_common import round_py2_style_int
from pet_system_common.pet_constants import PETS_SYSTEM_CONFIG
from shared_utils import first
from skeletons.gui.game_control import IWalletController
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.pet_system import IPetSystemController
from skeletons.gui.shared import IItemsCache
from skeletons.gui.system_messages import ISystemMessages
if typing.TYPE_CHECKING:
    from frameworks.wulf import Array
    from gui.SystemMessages import ResultMsg
    from gui.server_events.bonuses import CustomizationsBonus, SimpleBonus, VehiclesBonus
    from gui.shared.missions.packers.bonus import BonusUIPacker
    from typing import List
_logger = logging.getLogger(__name__)

class HOMasteryProgressionOverlay(ViewImpl):
    __itemsCache = dependency.descriptor(IItemsCache)
    __wallet = dependency.descriptor(IWalletController)
    __lobbyContext = dependency.descriptor(ILobbyContext)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __petController = dependency.descriptor(IPetSystemController)
    __systemMessages = dependency.descriptor(ISystemMessages)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.mastery_progression_overlay(), model=HoMasteryProgressionOverlayModel(), args=args, kwargs=kwargs)
        super(HOMasteryProgressionOverlay, self).__init__(settings)
        self.__isRequestToBuyProcessing = False
        self.__mainReward = None
        self.__mainRewardHelper = None
        self._tooltips = {}
        self._bonuses = None
        return

    def _onLoading(self, *args, **kwargs):
        super(HOMasteryProgressionOverlay, self)._onLoading(*args, **kwargs)
        g_clientUpdateManager.addMoneyCallback(self.__onMoneyChangeHandler)
        self.__updateMainReward()

    def _finalize(self):
        self._tooltips.clear()
        self._bonuses = None
        self.__mainReward = None
        g_clientUpdateManager.removeObjectCallbacks(self)
        super(HOMasteryProgressionOverlay, self)._finalize()
        return

    @property
    def viewModel(self):
        return super(HOMasteryProgressionOverlay, self).getViewModel()

    def canBeClosed(self):
        return not self.__isRequestToBuyProcessing

    def __updateMainReward(self):
        bonuses = _getMasteryBonuses()
        mainReward = _findMainBonus(bonuses)
        if not mainReward:
            _logger.error('Failed to get main reward')
            return
        self.__mainReward = mainReward
        self.__update()

    def __update(self):
        fillMasteryProgression(self.viewModel.masteryProgression, self._tooltips)
        rewardConfig = getMasteryChallengeRewardConfig()
        self.viewModel.setIsPurchasableReward(rewardConfig.isPurchasable())
        if rewardConfig.isPurchasable():
            self.__updatePrice()
        self.__fillRewardsList([self.__mainReward], self.viewModel.getMainReward(), packer=getMasteryProgressionBonusPacker())
        if isinstance(self.__mainReward, PetsBonus):
            isEqualIDs = self.__getPromoPetID() == first(self.__mainReward.getValue())
            self.viewModel.setIsPetSystemEnabled(self.__petController.isEnabled and isEqualIDs)

    def __updatePrice(self):
        price = Money(**getMasteryChallengeRewardConfig().getPrice())
        currency = price.getCurrency() or Currency.GOLD
        totalPriceValue = int(price.get(currency, 0))
        discountPercent = getMasteryDiscountPercent()
        priceWithDiscount = round_py2_style_int(totalPriceValue * (100 - discountPercent) / 100)
        money = self.__itemsCache.items.stats.money
        isEnough = money.get(currency, 0) >= priceWithDiscount
        currencyStatus = self.__wallet.componentsStatuses.get(currency)
        if self.__wallet.isNotAvailable or currencyStatus != WalletController.STATUS.AVAILABLE:
            status = PurchaseState.UNAVAILABLE
        else:
            status = PurchaseState.AVAILABLE
        with self.viewModel.transaction() as model:
            model.setPurchaseState(status)
            model.setCurrency(currency)
            model.setPrice(totalPriceValue)
            model.setPriceWithDiscount(priceWithDiscount)
            model.setDiscountPercent(discountPercent)
            model.setIsEnough(isEnough)
            initBalance(model.getBalance(), [Currency.GOLD])

    def __fillRewardsList(self, bonuses, rewardsList, packer):
        rewardsList.clear()
        self._bonuses = bonuses
        packBonusModelAndTooltipData(self._bonuses, rewardsList, packer, self._tooltips)

    def _getEvents(self):
        events = super(HOMasteryProgressionOverlay, self)._getEvents()
        return events + ((self.viewModel.onBuy, self.__onBuy),
         (self.viewModel.onBuyGold, _onBuyGold),
         (self.viewModel.onGoToPetDen, self.__onGoToPetDen),
         (self.viewModel.onPreviewShow, self.__onPreviewShow),
         (self.__wallet.onWalletStatusChanged, self.__onWalletStatusChanged),
         (self.__lobbyContext.getServerSettings().onServerSettingsChange, self.__onServerSettingsChanged),
         (self.__itemsCache.onSyncCompleted, self.__onSyncCompleted))

    def _getCallbacks(self):
        return (('tokens', self.__onTokensChanged),)

    @createBackportTooltipDecorator()
    def createToolTip(self, event):
        return super(HOMasteryProgressionOverlay, self).createToolTip(event)

    def createToolTipContent(self, event, contentID):
        if event.contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_challenge_token_tooltip():
            tokenType = str(event.getArgument('tokenType'))
            return NyChallengeTokenTooltip(tokenType)
        return super(HOMasteryProgressionOverlay, self).createToolTipContent(event, contentID)

    def getTooltipData(self, event):
        tooltipId = event.getArgument('tooltipId')
        return None if tooltipId is None else self._tooltips.get(tooltipId)

    def __onMoneyChangeHandler(self, *_):
        self.__updatePrice()

    @decorators.adisp_process('holidayOps/masteryProgressionPurchase')
    def __onBuy(self):
        self.__isRequestToBuyProcessing = True
        petID = self.__getRewardPetID()
        res = yield BuyMasteryRewardProcessor().request()
        self.__isRequestToBuyProcessing = False
        if res.success:
            res.auxData.update({'petID': petID})
            self.__onBuySucceed(res)
            self.destroyWindow()
        if res.userMsg:
            _onBuyError(res)

    def __getPromoPetID(self):
        petsPromo = self.__petController.getPetsPromoConfig()
        return next(iter(petsPromo.getPets())) if petsPromo.isEnabled() else INVALID_PET_ID

    def __getRewardPetID(self):
        if isinstance(self.__mainReward, PetsBonus):
            petID = first(self.__mainReward.getValue())
            if petID is not None:
                return petID
        return INVALID_PET_ID

    def __onBuySucceed(self, result):
        self.__systemMessages.proto.serviceChannel.pushClientMessage(result.userMsg, msgType=SCH_CLIENT_MSG_TYPE.MASTERY_PURCHASED_MESSAGE, auxData=result.auxData)

    def __onGoToPetDen(self):
        petID = self.__getPromoPetID()
        PetStorageState.goTo(ctx={'petID': petID})
        self.destroyWindow()

    def __onPreviewShow(self, event):
        bIndex = event.get('index')
        bonus = self._bonuses[int(bIndex)]
        if bonus.getName() == 'vehicles':
            _onVehiclePreview(bonus)
        elif bonus.getName() == 'customizations':
            _onStylePreviewOpen(bonus)
        else:
            _logger.error('onPreviewShow invalid bonus')

    def __onWalletStatusChanged(self, *_):
        self.__updatePrice()

    @serverSettingsChangeListener(PETS_SYSTEM_CONFIG)
    def __onServerSettingsChanged(self, _):
        self.__update()

    def __onTokensChanged(self, tokens):
        if CelebrityQuestTokenParts.FULL_SEAL_TOKEN in tokens:
            self.__update()
        elif any((token in tokens for token in (MASTERY_CHALLENGE_REWARD_TOKEN, MASTERY_CHALLENGE_REWARD_RECEIVED_TOKEN))):
            self.destroyWindow()
        elif any((token.startswith(MASTERY_CHALLENGE_DISCOUNT_TOKEN) for token in tokens)):
            self.__updatePrice()

    def __onSyncCompleted(self, *_):
        self.__updateMainReward()


class HOMasteryProgressioOverlayWindow(LobbyWindow):

    def __init__(self, parent=None, *args, **kwargs):
        super(HOMasteryProgressioOverlayWindow, self).__init__(DialogFlags.TOP_FULLSCREEN_WINDOW, content=HOMasteryProgressionOverlay(*args, **kwargs), layer=WindowLayer.FULLSCREEN_WINDOW, parent=parent)
        self._blur = None
        return

    def _initialize(self):
        super(HOMasteryProgressioOverlayWindow, self)._initialize()
        self._blur = CachedBlur(enabled=True, ownLayer=self.layer - 1)

    def _finalize(self):
        if self._blur:
            self._blur.fini()
            self._blur = None
        super(HOMasteryProgressioOverlayWindow, self)._finalize()
        return


def _findMainBonus(bonuses):
    mainBonus = []
    for bonus in bonuses:
        bonusName = getAdvancedBonusName(bonus)
        if bonusName in OVERLAY_BONUS_NAMES:
            mainBonus.append(bonus)

    return None if len(mainBonus) != 1 else mainBonus[0]


def _getMasteryBonuses():
    quests = getCelebrityMasteryQuests()
    sortedQIDs = getSortedMasteryQuestsIDs(quests)
    return () if sortedQIDs is None else quests[sortedQIDs[-1]].getBonuses()


def _onBuyGold():
    price = Money(**getMasteryChallengeRewardConfig().getPrice())
    currency = price.getCurrency() or Currency.GOLD
    value = price.get(currency, 0)
    if value and currency and currency == Currency.GOLD:
        priceWithDiscount = round_py2_style_int(value * (100 - getMasteryDiscountPercent()) / 100)
        showBuyGoldForMasteryReward(priceWithDiscount)


def _onStylePreviewOpen(bonus):
    customization = first(bonus.getCustomizations())
    if not customization:
        _logger.error('Invalid customization')
        return
    styleItem = bonus.getC11nItem(customization)
    if not styleItem or styleItem.itemTypeName != 'style':
        _logger.error('Bonus not style')
        return
    if not styleItem.is3D:
        _logger.error('Bonus is not 3d style')
        return
    showStylePreview(getSingleVehicleForCustomization(styleItem), styleItem, styleItem.getDescription())


def _onVehiclePreview(bonus):
    vehicle, _ = first(bonus.getVehicles())
    showVehiclePreview(vehicle.compactDescr)


def _onBuyError(result):
    SystemMessages.pushMessage(result.userMsg, type=result.sysMsgType, priority=NotificationPriorityLevel.MEDIUM)
