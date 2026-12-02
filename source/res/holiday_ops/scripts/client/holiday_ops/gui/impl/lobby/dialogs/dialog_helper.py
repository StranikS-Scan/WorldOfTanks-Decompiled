# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/dialogs/dialog_helper.py
from __future__ import absolute_import
from frameworks.wulf.view.array import fillViewModelsArray
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.balance_model import BalanceModel
from helpers import dependency
from skeletons.gui.shared import IItemsCache

@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def initBalance(balanceArray, currencies, itemsCache=None):
    money = itemsCache.items.stats.money
    currencyModelsList = []
    for currency in currencies:
        cur = BalanceModel()
        cur.setCurrency(currency)
        cur.setAmount(money.get(currency, 0))
        currencyModelsList.append(cur)

    fillViewModelsArray(currencyModelsList, balanceArray)
