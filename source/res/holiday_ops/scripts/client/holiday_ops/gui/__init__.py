# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/__init__.py
from __future__ import absolute_import

def registerHolidayOpsTextFormatters():
    from gui.server_events.awards_formatters import TEXT_FORMATTERS
    from holiday_ops.gui.shared.formatters import text_styles
    TEXT_FORMATTERS['ny_amber'] = text_styles.nyAmber
    TEXT_FORMATTERS['ny_iron'] = text_styles.nyIron
    TEXT_FORMATTERS['ny_crystal'] = text_styles.nyCrystal
    TEXT_FORMATTERS['ny_emerald'] = text_styles.nyEmerald


def registerHolidayOpsBonuses():
    from constants import EVENT_TYPE
    from gui.server_events.bonuses import _BONUSES, SimpleBonus
    from holiday_ops_common.ho_constants import CurrentHOConstants
    from holiday_ops.gui.server_events.bonuses import groupsBonusFactory, hoCurrenciesFactory, hoTokensFactory, HOToyBonus
    _BONUSES['tokens'].update({'default': hoTokensFactory,
     EVENT_TYPE.BATTLE_QUEST: hoTokensFactory,
     EVENT_TYPE.TOKEN_QUEST: hoTokensFactory,
     EVENT_TYPE.PERSONAL_QUEST: hoTokensFactory,
     EVENT_TYPE.ELEN_QUEST: hoTokensFactory})
    _BONUSES['groups'] = groupsBonusFactory
    _BONUSES[CurrentHOConstants.TOYS] = HOToyBonus
    _BONUSES['randomHOBooklet'] = SimpleBonus
    _BONUSES['randomHOGuide'] = SimpleBonus
    _BONUSES['randomHOInstruction'] = SimpleBonus
    _BONUSES['randomHOToy'] = SimpleBonus
    _BONUSES['randomHOCrewInstruction'] = SimpleBonus
    _BONUSES['currencies'] = hoCurrenciesFactory
