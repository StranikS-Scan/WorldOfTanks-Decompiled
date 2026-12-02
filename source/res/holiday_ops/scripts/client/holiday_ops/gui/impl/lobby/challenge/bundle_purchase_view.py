# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/challenge/bundle_purchase_view.py
from __future__ import absolute_import
import typing
from collections import namedtuple
from account_helpers.AccountSettings import HolidayOps
from future.utils import viewitems
from helpers.server_settings import serverSettingsChangeListener
from constants import PREMIUM_ENTITLEMENTS
from frameworks.wulf import ViewSettings, WindowLayer
from gui import SystemMessages
from gui.ClientUpdateManager import g_clientUpdateManager
from gui.customization.shared import getPurchaseGoldForCredits
from gui.game_control.wallet import WalletController
from gui.impl import backport
from gui.impl.gen import R
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundsManager
from gui.impl.pub import ViewImpl
from gui.impl.pub.dialog_window import DialogFlags
from gui.impl.pub.lobby_window import LobbyWindow
from gui.impl.wrappers.function_helpers import replaceNoneKwargsModel
from gui.server_events.bonuses import CreditsBonus, CustomizationsBonus
from gui.shared import EVENT_BUS_SCOPE, g_eventBus
from gui.shared.event_dispatcher import showStylePreview, showExchangeCurrencyWindowModal
from gui.shared.gui_items import GUI_ITEM_TYPE, GUI_ITEM_TYPE_NAMES
from gui.shared.money import Currency, Money
from gui.shared.notifications import NotificationPriorityLevel
from gui.shared.utils import decorators
from gui.shared.view_helpers.blur_manager import CachedBlur
from items.components.c11n_constants import Rarity
from holiday_ops.gui.shared.event_dispatcher import pushHOSacksRareLootMessage
from holiday_ops.gui.shop import showBuyGoldForSack
from helpers import dependency, time_utils
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_purchase_model import PurchaseState
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import BundleType
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.bundle_purchase_dialog_view_model import BundlePurchaseDialogViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.bundle_sack_model import SackState, BundleSackModel
from holiday_ops.gui.impl.lobby.dialogs.dialog_helper import initBalance
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import packBonusModelAndTooltipData, getHOSackBonusPacker
from holiday_ops.gui.impl.lobby.tooltips.sack_random_reward_tooltip import SackRandomRewardTooltip
from holiday_ops.gui.shared.events import SackOwnerEvent
from holiday_ops.helpers.celebrity_quests_helpers import getSackOwnerLevel
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator, ADDITIONAL_BONUS_NAME_GETTERS, getHOGeneralConfig, setHolidayOpsSetting, getHolidayOpsSetting, getAdvancedBonusName
from holiday_ops.preview import getVehicleCDForPreview
from holiday_ops.processor import BuySackProcessor
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common.ho_constants import SackLootBox, SACK_CATEGORY_TO_LEVEL, SACK_LEVEL_TO_CATEGORY
from holiday_ops.messenger.m_constants import SCH_CLIENT_MSG_TYPE
from holiday_ops_common.settings import SackOwnerConsts
from shared_utils import first
from skeletons.gui.game_control import IWalletController
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.shared import IItemsCache
from skeletons.gui.system_messages import ISystemMessages
if typing.TYPE_CHECKING:
    from typing import Dict, List, Tuple
    from gui.server_events.bonuses import SimpleBonus
_BUNDLE_TYPE_TO_CATEGORY = {SackLootBox.LEVEL_1: BundleType.LEVEL1,
 SackLootBox.LEVEL_2: BundleType.LEVEL2,
 SackLootBox.LEVEL_3: BundleType.LEVEL3,
 SackLootBox.LEVEL_4: BundleType.LEVEL4,
 SackLootBox.LEVEL_5: BundleType.LEVEL5}
_LEVEL_TO_BUNDLE_TYPE = {1: BundleType.LEVEL1,
 2: BundleType.LEVEL2,
 3: BundleType.LEVEL3,
 4: BundleType.LEVEL4,
 5: BundleType.LEVEL5}
_BUNDLE_TYPE_TO_LEVEL = {v.value:k for k, v in viewitems(_LEVEL_TO_BUNDLE_TYPE)}
BALANCE_ORDER = (Currency.CREDITS, Currency.GOLD)

def __getAdditionalNameItems(bonus):
    item = first(bonus.getItems())
    return item.descriptor.name if item is not None else bonus.getName()


_BONUS_NAME_GETTERS = {'items': __getAdditionalNameItems}
_BONUS_NAME_GETTERS.update(ADDITIONAL_BONUS_NAME_GETTERS)
_BONUSES_ORDER = ('customizations_style',
 'customizations',
 'randomHOToy',
 'randomHOCrewInstruction',
 'randomHOInstruction',
 'randomHOGuide',
 'randomHOBooklet',
 'largeRepairkit',
 'largeMedkit',
 'autoExtinguishers',
 'tokens',
 'booster_credits',
 'booster_xp',
 'booster_crew_xp',
 'booster_free_xp_and_crew_xp',
 Currency.GOLD,
 Currency.CREDITS,
 'freeXP',
 PREMIUM_ENTITLEMENTS.PLUS,
 PREMIUM_ENTITLEMENTS.BASIC,
 'smallRepairkit',
 'smallMedkit',
 'handExtinguishers',
 'slots')

class BonusCriteria(namedtuple('BonusCriteria', ('name', 'c11nType', 'rarity'))):

    def __new__(cls, name=None, c11nType=None, rarity=None):
        return super(BonusCriteria, cls).__new__(cls, name, c11nType, rarity)

    def _matchesFields(self, name, c11nTypeName, rarity):
        if self.name is not None and name != self.name:
            return False
        elif self.c11nType is not None and c11nTypeName != GUI_ITEM_TYPE_NAMES[self.c11nType]:
            return False
        else:
            return False if self.rarity is not None and rarity != self.rarity else True

    def matches(self, uiModel):
        return self._matchesFields(uiModel.getName(), uiModel.getIcon(), uiModel.getRarity())

    def matchesC11nItem(self, bonus, item):
        return self._matchesFields(bonus.getName(), item.get('custType'), bonus.getC11nItem(item).rarity)


_CUSTOMIZATIONS_NAME = 'customizations'
_INSTANT_BONUSES_ORDER = (BonusCriteria(name=_CUSTOMIZATIONS_NAME, c11nType=GUI_ITEM_TYPE.ATTACHMENT, rarity=Rarity.LEGENDARY),
 BonusCriteria(name=_CUSTOMIZATIONS_NAME, c11nType=GUI_ITEM_TYPE.ATTACHMENT, rarity=Rarity.EPIC),
 BonusCriteria(name=_CUSTOMIZATIONS_NAME, c11nType=GUI_ITEM_TYPE.ATTACHMENT, rarity=Rarity.RARE),
 BonusCriteria(name=_CUSTOMIZATIONS_NAME, c11nType=GUI_ITEM_TYPE.STYLE),
 BonusCriteria(name=_CUSTOMIZATIONS_NAME, c11nType=GUI_ITEM_TYPE.PROJECTION_DECAL),
 BonusCriteria(name=_CUSTOMIZATIONS_NAME, c11nType=GUI_ITEM_TYPE.INSCRIPTION))

def _bonusesSortOrder(bonus):
    bonusName = getAdvancedBonusName(bonus, _BONUS_NAME_GETTERS)
    return _BONUSES_ORDER.index(bonusName) if bonusName in _BONUSES_ORDER else len(_BONUSES_ORDER)


def _bonusesSortKey(bonus):
    return (_bonusesSortOrder(bonus), -bonus.getValue()) if isinstance(bonus, CreditsBonus) else (_bonusesSortOrder(bonus), 0)


def _instantBonusesUIModelSortOrder(uiModel):
    for index, criteria in enumerate(_INSTANT_BONUSES_ORDER):
        if criteria.matches(uiModel):
            return index

    return len(_INSTANT_BONUSES_ORDER)


def _instantBonusesC11nItemSortOrder(bonus, item):
    for index, criteria in enumerate(_INSTANT_BONUSES_ORDER):
        if criteria.matchesC11nItem(bonus, item):
            return index

    return len(_INSTANT_BONUSES_ORDER)


def _instantBonusesSortOrder(bonusItems):
    uiModel, _, _ = bonusItems
    return _instantBonusesUIModelSortOrder(uiModel)


def fillBonuses(rewardsModel, bonusesList, bonusPacker, tooltips, sortKey=None):
    rewardsModel.clear()
    packBonusModelAndTooltipData(bonusesList, rewardsModel, bonusPacker, tooltips, sortKey=sortKey)
    rewardsModel.invalidate()


class BundlePurchaseDialogView(ViewImpl):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __systemMessages = dependency.descriptor(ISystemMessages)
    __lobbyContext = dependency.descriptor(ILobbyContext)
    __wallet = dependency.descriptor(IWalletController)
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.dialogs.challenge.bundle_purchase_dialog(), model=BundlePurchaseDialogViewModel(), args=args, kwargs=kwargs)
        super(BundlePurchaseDialogView, self).__init__(settings)
        self._tooltips = {}
        self.__currentBundleLevel = self.__getBundleLevelOnInit()
        self.__helper = self.__hoController.sacksHelper
        self.__isRequestToBuyProcessing = False

    @property
    def viewModel(self):
        return super(BundlePurchaseDialogView, self).getViewModel()

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(BundlePurchaseDialogView, self).createToolTip(event)

    def createToolTipContent(self, event, contentID):
        return SackRandomRewardTooltip(event.getArgument('resourceType')) if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_sack_random_reward_tooltip() else super(BundlePurchaseDialogView, self).createToolTipContent(event, contentID)

    def canBeClosed(self):
        return not self.__isRequestToBuyProcessing

    def _onLoading(self, *args, **kwargs):
        super(BundlePurchaseDialogView, self)._onLoading(*args, **kwargs)
        g_clientUpdateManager.addMoneyCallback(self.__onMoneyChangeHandler)
        self.__updateModel()

    def _finalize(self):
        g_clientUpdateManager.removeObjectCallbacks(self)
        super(BundlePurchaseDialogView, self)._finalize()

    def _getEvents(self):
        return ((self.viewModel.onBuy, self.__onBuy),
         (self.viewModel.onSwitchBundle, self.__onSwitchBundle),
         (self.viewModel.onStylePreview, self.__onShowStylePreview),
         (self.viewModel.onOpenConverter, self.__onOpenConverter),
         (self.viewModel.onBuyGold, self.__onBuyGold),
         (self.__wallet.onWalletStatusChanged, self.__onWalletStatusChanged),
         (self.__lobbyContext.getServerSettings().onServerSettingsChange, self.__onServerSettingsChanged),
         (self.__hoController.sacksHelper.onUpdated, self.__onSacksUpdated))

    def __updateModel(self):
        with self.viewModel.transaction():
            self.__updateCurrentBundle()
            self.__updatePrice()
            self.__makeAndFillReward()
            self.__updateBundles()

    @replaceNoneKwargsModel
    def __updateCurrentBundle(self, model=None):
        model.setCurrentBundle(_LEVEL_TO_BUNDLE_TYPE.get(self.__currentBundleLevel, BundleType.LEVEL1).value)
        model.setIsBundleReceived(self.__currentBundleLevel <= self.__getCurrentLevel())
        model.setIsApplied(self.__currentBundleLevel == self.__getCurrentLevel())
        eventEndTimeTill = getHOGeneralConfig().getEventEndTime() - time_utils.getServerUTCTime()
        model.setTimeTill(eventEndTimeTill)

    @replaceNoneKwargsModel
    def __updateBundles(self, model=None):
        sacks = self.__helper.getAllBoxes()
        sacksModel = model.getSacks()
        sacksModel.clear()
        for sack in sacks:
            sackModel = BundleSackModel()
            sackModel.setBundleType(_BUNDLE_TYPE_TO_CATEGORY.get(sack.getCategory(), BundleType.LEVEL1).value)
            sackModel.setSackState(self.__getSackState(SACK_CATEGORY_TO_LEVEL.get(sack.getCategory(), 1)))
            sacksModel.addViewModel(sackModel)

        sacksModel.invalidate()

    @replaceNoneKwargsModel
    def __updatePrice(self, model=None):
        currency, price = self.__helper.getBoxPrices(self.__currentBundleLevel)
        currencyStatus = self.__wallet.componentsStatuses.get(currency)
        currentSackState = self.__getSackState(self.__currentBundleLevel)
        money = self.__itemsCache.items.stats.money
        if self.__wallet.isNotAvailable:
            status = PurchaseState.UNAVAILABLE
        elif currencyStatus != WalletController.STATUS.AVAILABLE:
            status = PurchaseState.UNAVAILABLE
        elif currentSackState == SackState.LOCKED:
            status = PurchaseState.LOCKED
        else:
            status = PurchaseState.AVAILABLE
        model.setCurrency(currency)
        model.setPrice(price)
        model.setPurchaseState(status)
        model.setIsEnough(money.get(currency, 0) >= price)
        self.__updateBalance(model.getBalance())

    @staticmethod
    def __updateBalance(model):
        initBalance(model, BALANCE_ORDER)

    @replaceNoneKwargsModel
    def __makeAndFillReward(self, model=None):
        bonusPacker = getHOSackBonusPacker()
        instant, bonuses = self.__helper.getBoxBonusesInfo(SACK_LEVEL_TO_CATEGORY.get(self.__currentBundleLevel, 1))
        bonuses.sort(key=_bonusesSortKey)
        instantRewards = model.getInstantRewards()
        fillBonuses(model.getRewards(), bonuses, bonusPacker, self._tooltips)
        if instant:
            fillBonuses(instantRewards, instant, bonusPacker, self._tooltips, sortKey=_instantBonusesSortOrder)
        else:
            instantRewards.clear()
            instantRewards.invalidate()

    def __getBundleLevelOnInit(self):
        currentLevel = self.__getCurrentLevel()
        if currentLevel < len(SackLootBox.ALL):
            return currentLevel + 1
        isVisited = getHolidayOpsSetting(HolidayOps.HO_SACK_INFO_VISITED)
        if not isVisited:
            setHolidayOpsSetting(HolidayOps.HO_SACK_INFO_VISITED, True)
            return 1
        return getHolidayOpsSetting(HolidayOps.HO_SACK_INFO_LAST_SELECTED)

    def __onMoneyChangeHandler(self, *_):
        self.__updatePrice()

    def __onWalletStatusChanged(self, *_):
        self.__updatePrice()

    @serverSettingsChangeListener(SackOwnerConsts.CONFIG_NAME)
    def __onServerSettingsChanged(self, *_):
        self.__updateModel()

    def __onSacksUpdated(self):
        self.__updateModel()

    @decorators.adisp_process('holidayOps/buyBundle')
    def __onBuy(self):
        g_eventBus.handleEvent(SackOwnerEvent(SackOwnerEvent.START_PURCHASE), scope=EVENT_BUS_SCOPE.LOBBY)
        self.__isRequestToBuyProcessing = True
        result = yield BuySackProcessor(self.__currentBundleLevel - 1).request()
        if result.success:
            self.__hoController.onBoughtToy()
            self.__hoController.setHangToyEffectEnabled(True)
            serviceChannel = self.__systemMessages.proto.serviceChannel
            serviceChannel.pushClientMessage(result.auxData, SCH_CLIENT_MSG_TYPE.HO_SACK_BOUGHT_MESSAGE)
            instant, _ = self.__helper.getBoxBonusesInfo(SACK_LEVEL_TO_CATEGORY.get(self.__currentBundleLevel, 1))
            sortedInstantRewards = self.__getSortedInstantC11nItems(instant)
            rewards = sortedInstantRewards.get('customizations', [])
            if rewards:
                pushHOSacksRareLootMessage(rewards[0])
                if len(rewards) > 1:
                    serviceChannel.pushClientMessage(result.auxData, SCH_CLIENT_MSG_TYPE.SACK_BUNDLE_REWARDS_MESSAGE, auxData={'rewards': sortedInstantRewards})
        elif result.userMsg:
            SystemMessages.pushMessage(text=backport.text(R.strings.system_messages.holidayOps.sack.bought.error.body()), type=SystemMessages.SM_TYPE.ErrorHeader, priority=NotificationPriorityLevel.MEDIUM, messageData={'header': backport.text(R.strings.system_messages.holidayOps.sack.bought.error.header())})
        g_eventBus.handleEvent(SackOwnerEvent(SackOwnerEvent.END_PURCHASE), scope=EVENT_BUS_SCOPE.LOBBY)
        self.__isRequestToBuyProcessing = False
        self.destroyWindow()

    def __onSwitchBundle(self, args):
        bundleType = args.get('bundleType')
        if bundleType is None:
            return
        else:
            self.__currentBundleLevel = _BUNDLE_TYPE_TO_LEVEL.get(bundleType, 1)
            if getHolidayOpsSetting(HolidayOps.HO_SACK_INFO_VISITED):
                setHolidayOpsSetting(HolidayOps.HO_SACK_INFO_LAST_SELECTED, self.__currentBundleLevel)
            self.__updateModel()
            return

    def __onOpenConverter(self):
        currency, price = self.__helper.getBoxPrices(self.__currentBundleLevel)
        if price and currency and currency == Currency.CREDITS:
            priceMoney = Money(**{currency: price})
            purchaseGold = getPurchaseGoldForCredits(priceMoney)
            showExchangeCurrencyWindowModal(gold=purchaseGold)

    def __onBuyGold(self):
        currency, price = self.__helper.getBoxPrices(self.__currentBundleLevel)
        if price and currency and currency == Currency.GOLD:
            showBuyGoldForSack(price)

    def __onShowStylePreview(self, args):
        styleIntCD = int(args.get('intCD'))
        styleItem = self.__itemsCache.items.getItemByCD(styleIntCD)
        if styleItem is None:
            return
        else:
            showStylePreview(getVehicleCDForPreview(styleItem), styleItem, styleItem.getDescription())
            self.destroyWindow()
            return

    def __getSortedInstantC11nItems(self, instant):
        pairs = []
        for bonus in instant:
            if not bonus.isShowInGUI() or not isinstance(bonus, CustomizationsBonus):
                continue
            for item in bonus.getCustomizations():
                if item is not None:
                    pairs.append((bonus, item))

        pairs.sort(key=lambda pair: _instantBonusesC11nItemSortOrder(pair[0], pair[1]))
        result = {}
        for bonus, item in pairs:
            result.setdefault(bonus.getName(), []).append(item)

        return result

    @classmethod
    def __getCurrentLevel(cls):
        return getSackOwnerLevel() + 1

    @classmethod
    def __getSackState(cls, sackLevel):
        currentLevel = cls.__getCurrentLevel()
        if sackLevel == currentLevel:
            return SackState.RECEIVED
        return SackState.LOCKED if sackLevel > currentLevel + 1 else SackState.AVAILABLE


class BundlePurchaseDialogWindow(LobbyWindow):
    __slots__ = ('_blur', '_doBlur')

    def __init__(self, parent=None, doBlur=True, layer=WindowLayer.FULLSCREEN_WINDOW, *args, **kwargs):
        super(BundlePurchaseDialogWindow, self).__init__(DialogFlags.TOP_FULLSCREEN_WINDOW, content=BundlePurchaseDialogView(*args, **kwargs), layer=layer, parent=parent)
        self._blur = None
        self._doBlur = doBlur
        return

    def _initialize(self):
        super(BundlePurchaseDialogWindow, self)._initialize()
        if self._doBlur:
            self._blur = CachedBlur(enabled=True, ownLayer=self.layer - 1)
        HolidayOpsSoundsManager.setOverlayState(True)

    def _finalize(self):
        if self._blur:
            self._blur.fini()
            self._blur = None
        HolidayOpsSoundsManager.setOverlayState(False)
        super(BundlePurchaseDialogWindow, self)._finalize()
        return
