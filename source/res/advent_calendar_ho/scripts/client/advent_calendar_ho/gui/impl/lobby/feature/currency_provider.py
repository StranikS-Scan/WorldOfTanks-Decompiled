# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/currency_provider.py
from __future__ import absolute_import
from advent_calendar.gui.impl.lobby.feature.currency_provider import CurrencyProvider
from helpers import dependency
from holiday_ops.skeletons.game_control import IHolidayOpsController
ANY_RESOURCE = 'anyResource'

class HOCurrencyProvider(CurrencyProvider):
    _hoController = dependency.descriptor(IHolidayOpsController)

    @property
    def icon(self):
        pass

    @property
    def name(self):
        return ANY_RESOURCE

    def init(self):
        super(HOCurrencyProvider, self).init()
        self._hoController.currencies.onBalanceUpdated += self.__onBalanceUpdated

    def fini(self):
        self._hoController.currencies.onBalanceUpdated -= self.__onBalanceUpdated
        super(HOCurrencyProvider, self).fini()

    def getBalance(self, code):
        return self._hoController.currencies.getResourceBalance(code)

    def __onBalanceUpdated(self):
        self.onBalanceUpdated()
