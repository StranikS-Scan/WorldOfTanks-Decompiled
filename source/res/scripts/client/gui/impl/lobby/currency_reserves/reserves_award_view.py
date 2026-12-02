# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/lobby/currency_reserves/reserves_award_view.py
from __future__ import absolute_import
from constants import PREMIUM_TYPE
from frameworks.wulf import ViewSettings, WindowFlags, WindowLayer
from gui.Scaleform.daapi.view.lobby.store.browser.shop_helpers import getBuyPremiumUrl, getWotPlusShopUrl
from gui.impl.gen import R
from gui.impl.gen.view_models.views.lobby.currency_reserves.reserves_award_view_model import ReservesAwardViewModel
from gui.impl.lobby.common.view_helpers import packBonusModelAndTooltipData
from gui.impl.lobby.common.view_wrappers import createBackportTooltipDecorator
from gui.impl.lobby.currency_reserves.sounds import RESERVES_AWARD_SOUND_SPACE
from gui.impl.pub import ViewImpl
from gui.impl.pub.lobby_window import LobbyNotificationWindow
from gui.server_events.bonuses import getNonQuestBonuses
from gui.shared.event_dispatcher import showShop
from helpers import dependency
from piggy_bank_common.settings_constants import CREDITS_VALUE_KEY, GOLD_VALUE_KEY
from skeletons.gui.game_control import IWotPlusController
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.shared import IItemsCache
from uilogging.wot_plus.logging_constants import WotPlusKeys, ReservesKeys
from uilogging.wot_plus.loggers import WotPlusEventLogger

class ReservesAwardView(ViewImpl):
    _itemsCache = dependency.descriptor(IItemsCache)
    _lobbyContext = dependency.descriptor(ILobbyContext)
    _wotPlusCtrl = dependency.descriptor(IWotPlusController)
    _COMMON_SOUND_SPACE = RESERVES_AWARD_SOUND_SPACE

    def __init__(self, layoutID, *args, **kwargs):
        settings = ViewSettings(layoutID)
        settings.model = ReservesAwardViewModel()
        settings.args = args
        settings.kwargs = kwargs
        self._wotPlusUILogger = WotPlusEventLogger(WotPlusKeys.RESERVE_AWARD_VIEW)
        super(ReservesAwardView, self).__init__(settings)
        self.__tooltipData = {}

    @property
    def viewModel(self):
        return super(ReservesAwardView, self).getViewModel()

    @createBackportTooltipDecorator()
    def createToolTip(self, event):
        return super(ReservesAwardView, self).createToolTip(event)

    def getTooltipData(self, event):
        tooltipId = event.getArgument('tooltipId')
        return None if tooltipId is None else self.__tooltipData.get(tooltipId)

    def _initialize(self, *args, **kwargs):
        self.viewModel.onClose += self._onClose
        self.viewModel.onPremiumAccountExtend += self._onPremiumAccountExtend
        self.viewModel.onSubscriptionExtend += self._onSubscriptionExtend

    def _finalize(self):
        self.__tooltipData.clear()
        self.viewModel.onClose -= self._onClose
        self.viewModel.onPremiumAccountExtend -= self._onPremiumAccountExtend
        self.viewModel.onSubscriptionExtend -= self._onSubscriptionExtend

    def _onLoading(self, rewards, *args, **kwargs):
        super(ReservesAwardView, self)._onLoading(*args, **kwargs)
        creditsEarned = rewards.get(CREDITS_VALUE_KEY, 0)
        goldEarned = rewards.get(GOLD_VALUE_KEY, 0)
        showCreditWarning = self._isPiggyBankEnabled() and not self._isPremiumPlusActive() and creditsEarned != 0
        showGoldWarning = self._isGoldReserveEnabled() and not self._wotPlusCtrl.hasSubscription() and goldEarned != 0
        with self.viewModel as model:
            bonuses = []
            for bonusName, bonusValue in rewards.items():
                if not bonusValue:
                    continue
                bonuses.extend(getNonQuestBonuses(bonusName, bonusValue))

            rewardArray = model.getRewards()
            rewardArray.clear()
            packBonusModelAndTooltipData(bonuses, rewardArray, tooltipData=self.__tooltipData)
            model.setShowCreditWarning(showCreditWarning)
            model.setShowGoldWarning(showGoldWarning)

    def _isPremiumPlusActive(self):
        return self._itemsCache.items.stats.isActivePremium(PREMIUM_TYPE.PLUS)

    def _isPiggyBankEnabled(self):
        return self._lobbyContext.getServerSettings().getPiggyBankConfig().get('enabled', False)

    def _isGoldReserveEnabled(self):
        return self._wotPlusCtrl.getSettingsStorage().isGoldReserveFeatureEnabled()

    def _onPremiumAccountExtend(self):
        self._wotPlusUILogger.logClickEvent(ReservesKeys.CREDITS_INFO)
        showShop(getBuyPremiumUrl())
        self.destroyWindow()

    def _onSubscriptionExtend(self):
        self._wotPlusUILogger.logClickEvent(ReservesKeys.GOLD_INFO)
        showShop(getWotPlusShopUrl())
        self.destroyWindow()

    def _onClose(self):
        self._wotPlusUILogger.logCloseEvent()
        self.destroyWindow()


class ReservesAwardWindow(LobbyNotificationWindow):

    def __init__(self, rewards):
        super(ReservesAwardWindow, self).__init__(wndFlags=WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN, layer=WindowLayer.TOP_WINDOW, content=ReservesAwardView(R.views.mono.reserves.reserves_award(), rewards))
