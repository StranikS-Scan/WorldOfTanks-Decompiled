# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/messenger/formatters/service_channel.py
from __future__ import absolute_import
from collections import defaultdict
from advent_calendar.messenger.formatters.service_channel import AdventCalendarProgressionAchievesFormatter
from holiday_ops.gui.ho_constants import TOY_COLLECTIONS
from holiday_ops.helpers.gift_machine_helper import getCoinToken
from holiday_ops.messenger import HOInvoiceReceivedFormatter
from messenger import g_settings

def _getToys(data):
    return {k:data.get(k, {}) for k in TOY_COLLECTIONS}


class AdventCalendarHOProgressionAchievesFormatter(AdventCalendarProgressionAchievesFormatter):

    @classmethod
    def getFormattedAchieves(cls, data, asBattleFormatter, processCustomizations=True, processTokens=True):
        result = []
        data = dict(data)
        tokenResult = cls._processHOTokens(data)
        if tokenResult:
            result.extend(tokenResult)
        toys = _getToys(data)
        toysStr = HOInvoiceReceivedFormatter.getToysString(toys)
        if toysStr:
            result.append(toysStr)
        superResult = super(AdventCalendarHOProgressionAchievesFormatter, cls).getFormattedAchieves(data, asBattleFormatter, processCustomizations, processTokens)
        if superResult:
            result.extend(superResult)
        return result

    @classmethod
    def _processHOTokens(cls, data):
        result = []
        if 'tokens' not in data:
            return result
        tokens = data.get('tokens', {})
        adventTokens = defaultdict(int)
        unprocessedTokens = {}
        for tokenID, info in tokens.items():
            if tokenID == getCoinToken():
                adventTokens['adventNyTerminalToken'] += info.get('count', 0)
            if tokenID.startswith('ny_gp'):
                adventTokens['adventNYGP'] += info.get('count', 0)
            unprocessedTokens[tokenID] = info

        data['tokens'] = unprocessedTokens
        for template, count in adventTokens.items():
            result.append(g_settings.htmlTemplates.format(template, {'count': count}))

        return result
