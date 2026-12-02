# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/server_events/bonuses.py
from __future__ import absolute_import
import typing
from gui import makeHtmlString
from gui.impl import backport
from gui.impl.gen import R
from gui.server_events.awards_formatters import TEXT_FORMATTERS
from gui.server_events.bonuses import BattleTokensBonus, TokensBonus, SimpleBonus, CurrenciesBonus, tokensFactory
from gui.shared.formatters import text_styles
from helpers import dependency
from holiday_ops.constants import HO_RANDOM_RESOURCE
from holiday_ops.gui.Scaleform.genConsts.TOOLTIPS_CONSTANTS import TOOLTIPS_CONSTANTS as HO_TOOLTIPS
from holiday_ops.gui.ho_constants import parseCelebrityTokenActionType, GuestQuestTokenActionType, GuestsQuestsTokens
from holiday_ops.helpers.gift_machine_helper import getCoinToken
from holiday_ops_common.ho_constants import HOCurrency, CelebrityQuestTokenParts
from shared_utils import first
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from typing import List, Tuple

class HOCoinTokenBonus(BattleTokensBonus):

    def __init__(self, _, value, isCompensation=False, ctx=None):
        super(HOCoinTokenBonus, self).__init__('nyCoinToken', value, isCompensation, ctx)
        self._name = 'battleToken'

    def getUserName(self):
        return backport.text(R.strings.lootboxes.type.nyCoin())

    def getIconBySize(self, size):
        icon = R.images.gui.maps.icons.quests.bonuses.dyn(size).dyn('nyCoin')
        return backport.image(icon()) if icon else None

    def getTooltipData(self):
        return backport.createTooltipData(isWulfTooltip=True, tooltip=HO_TOOLTIPS.HO_COIN_TOKEN)


class CelebrityActionTokensBonus(TokensBonus):
    itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, _, value, isCompensation=False, ctx=None):
        super(TokensBonus, self).__init__('tokens', value, isCompensation, ctx)
        self.__guestName, self.__action, self.__level = parseCelebrityTokenActionType(first(value.keys()))

    def isShowInGUI(self):
        return True

    def getName(self):
        return 'questToken{}'.format(self.__action.capitalize())

    def getGuestName(self):
        return self.__guestName

    def actionType(self):
        return self.__action

    def isAnim(self):
        return self.__action == GuestQuestTokenActionType.ANIM

    def isStory(self):
        return self.__action == GuestQuestTokenActionType.STORY

    def isDecoration(self):
        return self.__action == GuestQuestTokenActionType.DECORATION

    def format(self):
        return ', '.join(self.formattedList())

    def formattedList(self):
        result = []
        result.append('NY Action Token: {}'.format(self.__action))
        return result


def _isHORandomResourceBonus(bonusValue):
    if not isinstance(bonusValue, tuple) or len(bonusValue) != 2:
        return False
    _, options = bonusValue
    if not options or len(options) < 2:
        return False
    hasCurrenciesBonus = False
    for option in options:
        subBonus = option[-1]
        if not isinstance(subBonus, dict):
            return False
        currenciesBonus = subBonus.get('currencies')
        if currenciesBonus:
            if not all((key in HOCurrency.ALL for key in currenciesBonus)):
                return False
            hasCurrenciesBonus = True

    return hasCurrenciesBonus


class HORandomResourceBonus(SimpleBonus):
    _HTML_TEMPLATE = 'ny23RandomResources'

    def __init__(self, value):
        super(HORandomResourceBonus, self).__init__(HO_RANDOM_RESOURCE, self.parseValue(value))

    def getTooltipData(self):
        return backport.createTooltipData(isWulfTooltip=True, tooltip=HO_TOOLTIPS.HO_RANDOM_RESOURCE, specialArgs=(self._value, False))

    def _format(self, styleSubset):
        formattedValue = str(self.getValue())
        text = ''
        if formattedValue is not None:
            text = self._getFormattedMessage(styleSubset, formattedValue)
        return text

    def _getFormattedMessage(self, styleSubset, formattedValue):
        return makeHtmlString('html_templates:lobby/quests/{}'.format(styleSubset), self._HTML_TEMPLATE, {'value': formattedValue})

    @staticmethod
    def parseValue(value):
        _, options = value
        if options:
            for option in options:
                subBonus = option[-1]
                currenciesBonus = subBonus.get('currencies')
                if currenciesBonus:
                    for currencyBonus in currenciesBonus.values():
                        count = currencyBonus.get('count')
                        if count:
                            return count


def groupsBonusFactory(name, value, isCompensation=False, ctx=None):
    result = []
    for bonus in value:
        for bonusName, bonusValue in bonus.items():
            if _isHORandomResourceBonus(bonusValue):
                result.append(HORandomResourceBonus(bonusValue))
            result.append(SimpleBonus(bonusName, bonusValue, isCompensation, ctx))

    return result


class HOToyBonus(SimpleBonus):
    isSplittable = False

    def getIsNew(self):
        return False


class HOCurrenciesBonus(CurrenciesBonus):

    def getTooltipData(self):
        return backport.createTooltipData(isWulfTooltip=True, tooltip=HO_TOOLTIPS.HO_RESOURCE, specialArgs=[self.getCode()]) if self.getCode() in HOCurrency.ALL else backport.createTooltipData(self.getTooltip())

    def getIconLabel(self):
        textStyle = TEXT_FORMATTERS.get(self._code, text_styles.hightlight)
        return textStyle(self.getValue())


def hoCurrenciesFactory(name, value, isCompensation=False, ctx=None):
    result = []
    for currencyCode, currencyValue in value.items():
        result.append(HOCurrenciesBonus(name, (currencyCode, currencyValue.get('count', 0)), isCompensation, ctx))

    return result


def hoTokensFactory(name, value, isCompensation=False, ctx=None):
    result = []
    nonHOTokens = {}
    for tID, tValue in value.items():
        if tID.startswith(GuestsQuestsTokens.ACTION_TOKEN_PREFIX):
            result.append(CelebrityActionTokensBonus(name, {tID: tValue}, isCompensation, ctx))
        if tID == getCoinToken():
            result.append(HOCoinTokenBonus(name, {tID: tValue}, isCompensation, ctx))
        if tID in (CelebrityQuestTokenParts.SEAL_TOKEN, CelebrityQuestTokenParts.FULL_SEAL_TOKEN):
            result.append(BattleTokensBonus(name, {tID: tValue}, isCompensation, ctx))
        nonHOTokens[tID] = tValue

    result.extend(tokensFactory(name, nonHOTokens, isCompensation, ctx))
    return result
