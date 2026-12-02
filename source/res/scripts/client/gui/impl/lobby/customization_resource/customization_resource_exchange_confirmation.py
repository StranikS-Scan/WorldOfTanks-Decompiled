# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/lobby/customization_resource/customization_resource_exchange_confirmation.py
from collections import namedtuple
from gui.impl.gen.view_models.views.lobby.customization_resource.customization_resource_main_view_model import ExchangeCaptchaState
ConfirmationTab = namedtuple('ConfirmationTab', ('tabId', 'selectedCount'))
ConfirmationSummary = namedtuple('ConfirmationSummary', ('tabs', 'itemsCount', 'reward'))

def buildConfirmationSummary(dataProvider, selection):
    tabs = []
    itemsCount = 0
    reward = 0
    for tabId in dataProvider.getTabs():
        tabItems = dataProvider.getItems(tabId)
        selectedCount = selection.getSelectedCountForTab(tabItems)
        if selectedCount <= 0:
            continue
        tabs.append(ConfirmationTab(tabId, selectedCount))
        itemsCount += selectedCount
        reward += sum((selection.getSelectedCount(item) * item.exchangePrice for item in tabItems))

    return ConfirmationSummary(tuple(tabs), itemsCount, reward)


def getCaptchaState(value, expectedValue):
    if value is None:
        return ExchangeCaptchaState.EMPTY
    else:
        value = unicode(value).strip()
        if not value:
            return ExchangeCaptchaState.EMPTY
        try:
            isValid = int(value) == expectedValue
        except (TypeError, ValueError):
            isValid = False

        return ExchangeCaptchaState.VALID if isValid else ExchangeCaptchaState.INVALID
