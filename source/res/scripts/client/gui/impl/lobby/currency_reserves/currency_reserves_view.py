# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/lobby/currency_reserves/currency_reserves_view.py
from __future__ import absolute_import
import logging
import typing
from PlayerEvents import g_playerEvents
from constants import PremiumConfigs, PREMIUM_TYPE
from frameworks.wulf import ViewFlags, ViewSettings
from gui.Scaleform.daapi.settings.views import VIEW_ALIAS
from gui.Scaleform.daapi.view.lobby.store.browser.shop_helpers import getWotPlusShopUrl, getBuyPremiumUrl
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from gui.game_control.wot_plus.utils import getMaxGoldReserveCapacityFromAllTiers
from gui.impl.gen.view_models.views.lobby.currency_reserves.currency_reserve_model import CurrencyEnum
from gui.impl.gen.view_models.views.lobby.currency_reserves.currency_reserves_view_model import CurrencyReservesViewModel
from gui.impl.lobby.currency_reserves.helpers import PiggyBankConstants, getDeltaTimeHelper, getFreeXpEarningVehicles
from gui.impl.pub import ViewImpl
from gui.shared.event_dispatcher import showWotPlusInfoPage, showTankPremiumAboutPage, showShop
from helpers import dependency
from helpers.server_settings import serverSettingsChangeListener
from piggy_bank_common.settings_constants import CREDITS_VALUE_KEY, FREE_XP_VALUE_KEY, CREDITS_THRESHOLD, FREE_XP_THRESHOLD
from renewable_subscription_common.schema import renewableSubscriptionsConfigSchema
from renewable_subscription_common.settings_constants import RS_TIER
from skeletons.gui.game_control import IGameSessionController, IWotPlusController
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.shared import IItemsCache
from uilogging.wot_plus.loggers import WotPlusReservesLogger
from uilogging.wot_plus.logging_constants import WotPlusInfoPageSource, ReservesKeys
_logger = logging.getLogger(__name__)
if typing.TYPE_CHECKING:
    from typing import Dict, Any

class CurrencyReservesView(ViewImpl):
    _itemsCache = dependency.descriptor(IItemsCache)
    _gameSession = dependency.descriptor(IGameSessionController)
    _lobbyContext = dependency.descriptor(ILobbyContext)
    _wotPlusCtrl = dependency.descriptor(IWotPlusController)

    def __init__(self, layoutID):
        settings = ViewSettings(layoutID)
        settings.flags = ViewFlags.LOBBY_TOP_SUB_VIEW
        settings.model = CurrencyReservesViewModel()
        self._reservesInfo = self._itemsCache.items.stats.piggyBank
        self._reservesConfig = self._lobbyContext.getServerSettings().getPiggyBankConfig()
        self._wotPlusUILogger = WotPlusReservesLogger()
        super(CurrencyReservesView, self).__init__(settings)

    @property
    def viewModel(self):
        return super(CurrencyReservesView, self).getViewModel()

    def _initialize(self, *args, **kwargs):
        super(CurrencyReservesView, self)._initialize(*args, **kwargs)
        self._wotPlusUILogger.onViewInitialize()

    def _finalize(self):
        self._wotPlusUILogger.onViewFinalize()
        super(CurrencyReservesView, self)._finalize()

    def _getCallbacks(self):
        return ((PiggyBankConstants.PIGGY_BANK, self._onPiggyBankChanged), ('inventory.1.compDescr', self.__onVehiclesSyncCompleted))

    def _getEvents(self):
        return ((g_playerEvents.onConfigModelUpdated, self._onConfigModelUpdated),
         (self._lobbyContext.getServerSettings().onServerSettingsChange, self._onServerSettingsChange),
         (self._wotPlusCtrl.onDataChanged, self._onWotPlusDataChanged),
         (self._gameSession.onPremiumNotify, self._onPremiumNotify),
         (self.viewModel.onClose, self._onClose),
         (self.viewModel.creditReserve.onInfoButtonClick, self._onCreditReserveInfoButtonClick),
         (self.viewModel.creditReserve.onActionButtonClick, self._onCreditReserveActionButtonClick),
         (self.viewModel.goldReserve.onInfoButtonClick, self._onGoldReserveInfoButtonClick),
         (self.viewModel.goldReserve.onActionButtonClick, self._onGoldReserveActionButtonClick))

    def _onPremiumNotify(self, *args):
        self._updateCreditReserve()

    def _onLoading(self, highlightedComponentId=-1, makeTopView=False):
        super(CurrencyReservesView, self)._onLoading()
        logging.debug('CurrencyReserves::_onLoading')
        self._updateGoldReserve()
        self._updateCreditReserve()
        self._updateFreeXpReserve()
        self._updateTimeToOpen()

    def _onPiggyBankChanged(self, *args):
        self._updateGoldReserve()
        self._updateCreditReserve()
        self._updateFreeXpReserve()
        self._updateTimeToOpen()

    def __onVehiclesSyncCompleted(self, _):
        self._updateFreeXpReserve()

    def _updateTimeToOpen(self):
        timeToOpen = getDeltaTimeHelper(self._reservesConfig, self._reservesInfo)
        self.viewModel.setTimeToOpen(timeToOpen)

    def _updateFreeXpReserve(self):
        with self.viewModel.freeXpReserve.transaction() as freeXpReserve:
            freeXpReserve.setIsEnabled(self._reservesConfig.get('freeXpEnabled', False))
            freeXpReserve.setIsActive(bool(getFreeXpEarningVehicles()))
            freeXpReserve.setCurrency(CurrencyEnum.FREEXP)
            freeXpReserve.setAmount(self._reservesInfo.get(FREE_XP_VALUE_KEY, 0))
            freeXpReserve.setMaxCapacity(self._reservesConfig.get(FREE_XP_THRESHOLD, 0))

    def _updateCreditReserve(self):
        with self.viewModel.creditReserve.transaction() as creditReserve:
            creditReserve.setIsEnabled(self._reservesConfig.get('enabled', False))
            creditReserve.setIsActive(self._isPremiumPlusActive())
            creditReserve.setCurrency(CurrencyEnum.CREDITS)
            creditReserve.setAmount(self._reservesInfo.get(CREDITS_VALUE_KEY, 0))
            creditReserve.setMaxCapacity(self._reservesConfig.get(CREDITS_THRESHOLD, 0))

    def _updateGoldReserve(self):
        storage = self._wotPlusCtrl.getSettingsStorage()
        with self.viewModel.goldReserve.transaction() as goldReserve:
            goldReserve.setIsEnabled(storage.isGoldReserveFeatureEnabled())
            goldReserve.setIsActive(storage.isGoldReserveFeatureAvailable())
            goldReserve.setCurrency(CurrencyEnum.GOLD)
            goldReserve.setAmount(self._wotPlusCtrl.getGoldReserve())
            goldReserve.setMaxCapacity(getMaxGoldReserveCapacityFromAllTiers())

    @serverSettingsChangeListener(PremiumConfigs.PIGGY_BANK)
    def _onServerSettingsChange(self, diff):
        self._updateCreditReserve()
        self._updateFreeXpReserve()
        self._updateTimeToOpen()

    def _onConfigModelUpdated(self, gpKey):
        if renewableSubscriptionsConfigSchema.gpKey == gpKey:
            self._updateGoldReserve()

    def _onWotPlusDataChanged(self, data):
        if RS_TIER in data or 'piggyBank' in data:
            self._updateGoldReserve()

    def _onClose(self):
        self._wotPlusUILogger.logCloseEvent()
        state = getLobbyStateMachine().getStateFromView(self)
        if state:
            state.goBack()
        else:
            self.destroyWindow()

    def _isPremiumPlusActive(self):
        return self._itemsCache.items.stats.isActivePremium(PREMIUM_TYPE.PLUS)

    def _onGoldReserveInfoButtonClick(self):
        showWotPlusInfoPage(WotPlusInfoPageSource.GOLD_RESERVES, includeSubscriptionInfo=True)

    def _onGoldReserveActionButtonClick(self):
        self._wotPlusUILogger.logClickEvent(ReservesKeys.GOLD_ACTIVATE)
        showShop(getWotPlusShopUrl())

    def _onCreditReserveInfoButtonClick(self):
        self._wotPlusUILogger.logClickEvent(ReservesKeys.CREDITS_INFO)
        showTankPremiumAboutPage(alias=VIEW_ALIAS.BROWSER_OVERLAY)

    def _onCreditReserveActionButtonClick(self):
        self._wotPlusUILogger.logClickEvent(ReservesKeys.CREDITS_ACTIVATE)
        showShop(getBuyPremiumUrl())
