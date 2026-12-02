# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/battle_results/economics/financial_report_packers.py
from __future__ import absolute_import
from arena_bonus_type_caps import ARENA_BONUS_TYPE_CAPS as _CAPS
from holiday_ops_common.ho_constants import CURRENCY_RECORDS
from gui.battle_results.presenters.packers.economics.currency_packers import CurrencyRecord
from gui.battle_results.presenters.packers.economics.value_extractors import getBaseAccountValue, getPremiumAccountValue
from gui.battle_results.settings import CurrenciesConstants
from gui.impl.gen import R
from gui.impl.gen.view_models.views.lobby.battle_results.currency_records_item_model import CurrencyRecordsItemModel
_STR_PATH = R.strings.battle_results.details.calculations
HOLIDAY_OPS_CREDITS = CurrencyRecord(recordNames=(CURRENCY_RECORDS.CREDITS, CURRENCY_RECORDS.CREDITS_FACTOR), subtractRecords=(), baseAccountValueExtractor=getBaseAccountValue, premiumAccountValueExtractor=getPremiumAccountValue, detailsValuesExtractors=(), capsToBeChecked={_CAPS.HOLIDAY_OPS_BONUSES}, paramName=CurrencyRecordsItemModel.HOLIDAY_OPS_CREDITS, label=_STR_PATH.holidayOps, modifiers=(), showZeroValue=False, currencyType=CurrenciesConstants.CREDITS)
HOLIDAY_OPS_FREE_XP = CurrencyRecord(recordNames=(CURRENCY_RECORDS.FREE_XP, CURRENCY_RECORDS.FREE_XP_FACTOR), subtractRecords=(), baseAccountValueExtractor=getBaseAccountValue, premiumAccountValueExtractor=getPremiumAccountValue, detailsValuesExtractors=(), capsToBeChecked={_CAPS.HOLIDAY_OPS_BONUSES}, paramName=CurrencyRecordsItemModel.HOLIDAY_OPS_FREE_XP, label=_STR_PATH.holidayOps, modifiers=(), showZeroValue=False, currencyType=CurrenciesConstants.FREE_XP)
HOLIDAY_OPS_XP = CurrencyRecord(recordNames=(CURRENCY_RECORDS.XP, CURRENCY_RECORDS.XP_FACTOR), subtractRecords=(), baseAccountValueExtractor=getBaseAccountValue, premiumAccountValueExtractor=getPremiumAccountValue, detailsValuesExtractors=(), capsToBeChecked={_CAPS.HOLIDAY_OPS_BONUSES}, paramName=CurrencyRecordsItemModel.HOLIDAY_OPS_XP, label=_STR_PATH.holidayOps, modifiers=(), showZeroValue=False, currencyType=CurrenciesConstants.XP_COST)

def registerFinancialPackers():
    from gui.shared.system_factory import registerCreditsStatisticsPacker, registerEarnedXpDetailsPacker, registerFreeXpDetailsPacker
    registerCreditsStatisticsPacker((HOLIDAY_OPS_CREDITS,))
    registerEarnedXpDetailsPacker((HOLIDAY_OPS_XP,))
    registerFreeXpDetailsPacker((HOLIDAY_OPS_FREE_XP,))
