# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/bonus_packers.py
from __future__ import absolute_import
from typing import TYPE_CHECKING, List
from advent_calendar.gui.impl.lobby.feature.bonus_packers import getRewardBonusMapping, LootBoxPacker as BaseLootBoxPacker
from constants import LOOTBOX_TOKEN_PREFIX
from gui.impl import backport
from gui.impl.backport import createTooltipData
from gui.impl.gen import R
from gui.impl.gen.view_models.common.missions.bonuses.icon_bonus_model import IconBonusModel
from gui.server_events.awards_formatters import BATTLE_BONUS_X5_TOKEN
from gui.server_events.formatters import parseComplexToken
from gui.shared.missions.packers.bonus import BonusUIPacker, TokenBonusUIPacker as BaseTokenBonusUIPacker
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.lootboxes.ho_toy_icon_bonus_model import HoToyIconBonusModel
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import HOToyBonusUIPacker as BaseHOToyBonusUIPacker
from holiday_ops.toy_info import CurrentToyInfo
from holiday_ops_common.ho_constants import CurrentHOConstants
if TYPE_CHECKING:
    from gui.server_events.bonuses import TokensBonus, LootBoxTokensBonus

def getRewardBonusPacker():
    mapping = getRewardBonusMapping()
    mapping.update({'battleToken': TokenBonusUIPacker(),
     CurrentHOConstants.TOYS: HOToyBonusUIPacker(),
     'lootBox': LootBoxPacker()})
    return BonusUIPacker(mapping)


class HOToyBonusUIPacker(BaseHOToyBonusUIPacker):

    @classmethod
    def _packSingleBonus(cls, bonus, toyId, count, newCount):
        toyInfo = CurrentToyInfo(toyId)
        model = HoToyIconBonusModel()
        model.setName(bonus.getName())
        model.setValue(str(count))
        model.setLabel(backport.text(toyInfo.getName()))
        return model


class TokenBonusUIPacker(BaseTokenBonusUIPacker):
    _NY_GP_TOKEN = 'ny_gp'
    _HO_COIN_TOKEN = 'hoCoin'

    @classmethod
    def _packToken(cls, bonusPacker, bonus, *args):
        model = IconBonusModel()
        cls._packCommon(bonus, model)
        return bonusPacker(model, bonus, *args)

    @classmethod
    def _getTokenBonusType(cls, tokenID, complexToken):
        if tokenID.startswith(cls._NY_GP_TOKEN):
            return cls._NY_GP_TOKEN
        return cls._HO_COIN_TOKEN if tokenID.startswith(LOOTBOX_TOKEN_PREFIX) else super(TokenBonusUIPacker, cls)._getTokenBonusType(tokenID, complexToken)

    @classmethod
    def _getContentId(cls, bonus):
        bonusTokens = bonus.getTokens()
        result = []
        for tokenID, _ in bonusTokens.items():
            complexToken = parseComplexToken(tokenID)
            tokenType = cls._getTokenBonusType(tokenID, complexToken)
            tooltipID = cls.__getTooltipId(tokenType)
            if tooltipID:
                result.append(tooltipID)
            result.extend(super(TokenBonusUIPacker, cls)._getContentId(bonus))

        return result

    @classmethod
    def __getTooltipId(cls, tokenType):
        return str(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip()) if tokenType == cls._HO_COIN_TOKEN else None

    @classmethod
    def _getTokenBonusPackers(cls):
        tokenBonusPackers = super(TokenBonusUIPacker, cls)._getTokenBonusPackers()
        tokenBonusPackers.update({BATTLE_BONUS_X5_TOKEN: cls.__packBattleBonusX5Token,
         cls._NY_GP_TOKEN: cls.__packNYGPToken,
         cls._HO_COIN_TOKEN: cls.__packHOCoinToken})
        return tokenBonusPackers

    @classmethod
    def _getTooltipsPackers(cls):
        mapping = super(TokenBonusUIPacker, cls)._getTooltipsPackers()
        mapping.update({cls._NY_GP_TOKEN: createTooltipData,
         cls._HO_COIN_TOKEN: createTooltipData})
        return mapping

    @classmethod
    def __packBattleBonusX5Token(cls, model, bonus, *args):
        model.setName(BATTLE_BONUS_X5_TOKEN)
        model.setValue(str(bonus.getCount()))
        model.setLabel(backport.text(R.strings.tooltips.quests.bonuses.token.battle_bonus_x5.header()))
        return model

    @classmethod
    def __packNYGPToken(cls, model, bonus, *_):
        model.setName(cls._NY_GP_TOKEN)
        model.setValue(str(bonus.getCount()))
        model.setLabel(backport.text(R.strings.advent_calendar_ho.bonusName.ny_gp()))
        return model

    @classmethod
    def __packHOCoinToken(cls, model, bonus, *_):
        model.setValue(str(bonus.getCount()))
        model.setIcon(cls._HO_COIN_TOKEN)
        model.setLabel(str(backport.text(R.strings.lootboxes.type.dyn(cls._HO_COIN_TOKEN)())))
        return model


class LootBoxPacker(BaseLootBoxPacker):

    @classmethod
    def _getContentId(cls, bonus):
        return [R.views.advent_calendar_ho.mono.lobby.tooltips.advent_calendar_big_loot_box_tooltip()]
