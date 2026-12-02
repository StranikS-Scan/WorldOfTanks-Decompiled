# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/lobby/seniority_awards/seniority_awards_bonuses_packers.py
from __future__ import absolute_import
from gui.game_control.seniority_awards_controller import WDR_CURRENCY
from gui.impl import backport
from gui.impl.backport import createTooltipData
from gui.impl.gen import R
from gui.impl.gen.view_models.common.missions.bonuses.icon_bonus_model import IconBonusModel
from gui.impl.gen.view_models.common.missions.bonuses.token_bonus_model import TokenBonusModel
from gui.impl.gen.view_models.views.lobby.battle_pass.reward_item_model import RewardItemModel
from gui.server_events.awards_formatters import BATTLE_BONUS_X5_TOKEN
from gui.server_events.bonuses import TokensBonus
from gui.shared.gui_items import GUI_ITEM_TYPE
from gui.shared.missions.packers.bonus import TokenBonusUIPacker, getDefaultBonusPackersMap, BonusUIPacker, CustomizationBonusUIPacker, CurrenciesBonusUIPacker
from gui.shared.utils.functions import makeTooltip

class _SeniorityAwardsTokenBonusUIPacker(TokenBonusUIPacker):

    @classmethod
    def _packToken(cls, bonusPacker, bonus, *args):
        if bonus.getName() == BATTLE_BONUS_X5_TOKEN:
            model = IconBonusModel()
        else:
            model = TokenBonusModel()
        cls._packCommon(bonus, model)
        return bonusPacker(model, bonus, *args)

    @classmethod
    def _getTokenBonusPackers(cls):
        tokenBonusPackers = super(_SeniorityAwardsTokenBonusUIPacker, cls)._getTokenBonusPackers()
        tokenBonusPackers.update({BATTLE_BONUS_X5_TOKEN: cls.__packBattleBonusX5Token})
        return tokenBonusPackers

    @classmethod
    def __packBattleBonusX5Token(cls, model, bonus, *args):
        model.setName(BATTLE_BONUS_X5_TOKEN)
        model.setValue(str(bonus.getCount()))
        model.setLabel(backport.text(R.strings.tooltips.quests.bonuses.token.battle_bonus_x5.header()))
        return model


class _SeniorityAwardsCustomizationBonusUIPacker(CustomizationBonusUIPacker):

    @classmethod
    def _packSingleBonus(cls, bonus, item, label):
        model = super(_SeniorityAwardsCustomizationBonusUIPacker, cls)._packSingleBonus(bonus, item, label)
        customization = bonus.getC11nItem(item)
        model.setLabel(customization.userName)
        if customization.itemTypeID == GUI_ITEM_TYPE.STYLE:
            model.setIcon('style_{}'.format(customization.id))
        return model


class _SeniorityAwardsCurrenciesBonusUIPacker(CurrenciesBonusUIPacker):

    @classmethod
    def _getToolTip(cls, bonus):
        if bonus.getCode() != WDR_CURRENCY:
            return super(_SeniorityAwardsCurrenciesBonusUIPacker, cls)._getToolTip(bonus)
        specialItem = R.strings.seniority_awards.specialItem
        header = backport.text(specialItem.header()).format(count=bonus.getValue())
        body = backport.text(specialItem.body())
        return [createTooltipData(makeTooltip(header, body))]


def getSeniorityAwardsBonusPacker():
    mapping = getDefaultBonusPackersMap()
    mapping.update({'currencies': _SeniorityAwardsCurrenciesBonusUIPacker(),
     'customizations': _SeniorityAwardsCustomizationBonusUIPacker(),
     'tokens': _SeniorityAwardsTokenBonusUIPacker()})
    return BonusUIPacker(mapping)
