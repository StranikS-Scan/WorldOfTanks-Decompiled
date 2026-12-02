# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/lobby/currency_reserves/helpers.py
from __future__ import absolute_import
import logging
import AccountCommands
import BigWorld
from gui.shared.utils.requesters.ItemsRequester import REQ_CRITERIA
from helpers import dependency, time_utils
from piggy_bank_common.settings_constants import CREDITS_VALUE_KEY, GOLD_VALUE_KEY, FREE_XP_VALUE_KEY
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.shared import IItemsCache
_logger = logging.getLogger(__name__)

class PiggyBankConstants(object):
    MAX_AMOUNT = 750000
    FREE_XP_MAX_AMOUNT = 50000
    SMASH_MAX_DELAY = 300
    OPEN_SOON_THRESHOLD_DEFAULT = 86400
    PIGGY_BANK = 'piggyBank'


@dependency.replace_none_kwargs(lobbyContext=ILobbyContext, itemsCache=IItemsCache)
def isFreeXpReserveLimitReached(lobbyContext=None, itemsCache=None):
    config = lobbyContext.getServerSettings().getPiggyBankConfig()
    current = itemsCache.items.stats.piggyBank.get('freeXP', 0)
    return current >= config.get('freeXpThreshold', 0)


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def getFreeXpEarningVehicles(itemsCache=None):
    return itemsCache.items.getVehicles(REQ_CRITERIA.INVENTORY | REQ_CRITERIA.VEHICLE.FREE_XP_RESERVE)


def getOpenTimeHelper(config, data):
    if not config or not data:
        _logger.error('Incorrect config or data given')
        return 0
    lastSmashTimestamp = data.get('lastSmashTimestamp', 0)
    cycleLength = config.get('cycleLength', 0)
    cycleStartTime = config.get('cycleStartTime', 0)
    if cycleLength <= 0:
        return 0
    if lastSmashTimestamp <= cycleStartTime:
        openTime = cycleStartTime
    else:
        openTime = cycleStartTime + ((lastSmashTimestamp - cycleStartTime) / cycleLength + 1) * cycleLength
    openTime += PiggyBankConstants.SMASH_MAX_DELAY
    return time_utils.makeLocalServerTime(openTime)


def getDeltaTimeHelper(config, data):
    return time_utils.getTimeDeltaFromNow(getOpenTimeHelper(config, data))


def _onCmdResponseReceived(requestID, resultID, errorStr, errorMsg=None):
    if not AccountCommands.isCodeValid(requestID):
        _logger.error('Received invalid response: resultId: %s, requestId: %s, error: %s, message: %s', resultID, requestID, errorStr, errorMsg)


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def _getCurrentReserves(itemsCache=None):
    data = itemsCache.items.stats.piggyBank
    return (data.get(CREDITS_VALUE_KEY, 0), data.get(GOLD_VALUE_KEY, 0), data.get(FREE_XP_VALUE_KEY, 0))


def setReservesPiggyBankDev(creditsVal, goldVal, freeXPVal):
    account = BigWorld.player()
    if account is None:
        _logger.warning('No account player found. Skipping set reserves command.')
        return
    else:
        account._doCmdInt3(AccountCommands.CMD_SET_RESERVES_PIGGY_BANK_DEV, creditsVal, goldVal, freeXPVal, _onCmdResponseReceived)
        return


def setCreditsReserveDev(creditsVal):
    _, goldVal, freeXPVal = _getCurrentReserves()
    setReservesPiggyBankDev(creditsVal, goldVal, freeXPVal)


def setGoldReserveDev(goldVal):
    creditsVal, _, freeXPVal = _getCurrentReserves()
    setReservesPiggyBankDev(creditsVal, goldVal, freeXPVal)


def setFreeXPReserveDev(freeXPVal):
    creditsVal, goldVal, _ = _getCurrentReserves()
    setReservesPiggyBankDev(creditsVal, goldVal, freeXPVal)


def smashPiggyBankDev():
    account = BigWorld.player()
    if account is None:
        _logger.warning('No account player found. Skipping smash command.')
        return
    else:
        account._doCmdNoArgs(AccountCommands.CMD_SMASH_PIGGY_BANK_DEV, _onCmdResponseReceived)
        return
