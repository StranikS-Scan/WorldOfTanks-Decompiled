# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/ho_views_helpers.py
from __future__ import absolute_import
import logging
from future.utils import viewitems
from gui import GUI_SETTINGS
from gui.Scaleform.daapi.settings.views import VIEW_ALIAS
from gui.shared.event_dispatcher import showBrowserOverlayView
from helpers import time_utils
_logger = logging.getLogger(__name__)

def getTimerGameDayLeft():
    return time_utils.getDayTimeLeft() + 1


def showInfoVideo():
    url = GUI_SETTINGS.newYearInfo.get('baseURL')
    if url is None:
        _logger.error('newYearInfo.baseURL is missed')
    showBrowserOverlayView(url, alias=VIEW_ALIAS.WEB_VIEW_TRANSPARENT)
    return


_MARKETPLACE_BONUSES_ORDER = ({'getName': 'customizations',
  'getIcon': 'style'}, {'getName': 'customizations',
  'getIcon': 'projectionDecal'})

def marketPlaceKeySortOrder(bonus, _):
    for index, criteria in enumerate(_MARKETPLACE_BONUSES_ORDER):
        for method, value in viewitems(criteria):
            if not hasattr(bonus, method) or value not in getattr(bonus, method)():
                break
        else:
            return index

    return len(_MARKETPLACE_BONUSES_ORDER)


def resizeModelArray(currentLength, actualLength, array, itemModelClass):
    if currentLength != actualLength:
        if actualLength > currentLength:
            for _ in range(actualLength - currentLength):
                array.addViewModel(itemModelClass())

        else:
            for _ in range(currentLength - actualLength):
                array.removeItemByIndex(array.getItemsLength() - 1)
