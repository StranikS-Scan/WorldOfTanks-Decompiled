# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/ho_currencies_helper.py
from __future__ import absolute_import
import typing
from future.utils import viewvalues
from gui.ClientUpdateManager import g_clientUpdateManager
from Event import Event, EventManager
from gui.shared.money import DynamicMoney
from helpers import dependency
from holiday_ops.helpers.gift_machine_helper import getCoinType, getCoinToken
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from skeletons.gui.shared import IItemsCache
from holiday_ops_common.ho_constants import HOCurrency
if typing.TYPE_CHECKING:
    from gui.shared.gui_items.loot_box import LootBox

class HOCurrenciesHelper(object):
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self):
        self.__balance = DynamicMoney()
        self._eManager = EventManager()
        self.onBalanceUpdated = Event(self._eManager)
        self.onHOCoinsUpdate = Event(self._eManager)
        self.__coinsCount = None
        return

    def onLobbyInited(self):
        self.__initBalanceCurrencies()
        self.__updateCoinsCount()
        self.__addEventHandlers()

    def clear(self):
        self.__removeEventHandlers()

    def __addEventHandlers(self):
        g_clientUpdateManager.addCallbacks({'cache.dynamicCurrencies': self.__updateDynamicCurrencies,
         'tokens': self.__onTokensChanged})

    @staticmethod
    def getResourceConverterCoefficients():
        generalConfig = getHOGeneralConfig()
        return generalConfig.getResourceConverterCoefficients()

    @staticmethod
    def calculateInitialValueByReceived(value):
        generalConfig = getHOGeneralConfig()
        return generalConfig.calculateInitialValueByReceived(value)

    def __removeEventHandlers(self):
        g_clientUpdateManager.removeObjectCallbacks(self)

    def getResourcesBalance(self):
        return {currency:self.getResourceBalance(currency) for currency in HOCurrency.ALL}

    def getResourceBalance(self, currencyCode, default=0):
        return int(self.__balance.get(currencyCode, default))

    def getCoins(self):
        for lootBox in viewvalues(self.__itemsCache.items.tokens.getLootBoxes()):
            if lootBox.getType() == getCoinType():
                return lootBox

        return None

    def getCoinsCount(self):
        return self.__coinsCount

    def __initBalanceCurrencies(self):
        self.__updateBalanceCurrencies()
        self.onBalanceUpdated()

    def __updateBalanceCurrencies(self):
        self.__balance = self.__itemsCache.items.stats.getDynamicMoney()

    def __updateDynamicCurrencies(self, currencies):
        changed = [ currency for currency in currencies if currency in HOCurrency.ALL ]
        if not changed:
            return
        for currency in changed:
            if self.getResourceBalance(currency) != currencies.get(currency, 0):
                self.__updateBalanceCurrencies()
                self.onBalanceUpdated()
                return

    def __onTokensChanged(self, tokens):
        coinToken = getCoinToken()
        if any((token for token in tokens if token == coinToken)):
            self.__updateCoinsCount()
            self.onHOCoinsUpdate()

    def __updateCoinsCount(self):
        coins = self.getCoins()
        self.__coinsCount = coins.getInventoryCount() if coins else 0
