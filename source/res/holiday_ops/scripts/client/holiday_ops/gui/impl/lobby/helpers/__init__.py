# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/helpers/__init__.py
from __future__ import absolute_import

def registerHOBonusPackers():
    from gui.shared.missions.packers.bonus import TokenBonusUIPacker
    from gui.shared.system_factory import registerBonusPackers
    from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import HOCurrenciesBonusUIPacker, HORandomResourceBonusUIPacker, EntitlementBonusUIPacker
    from holiday_ops.constants import HO_RANDOM_RESOURCE
    from holiday_ops.helpers.loot_box_helper import HO_COIN_TOKEN
    registerBonusPackers('currencies', HOCurrenciesBonusUIPacker())
    registerBonusPackers(HO_RANDOM_RESOURCE, HORandomResourceBonusUIPacker())
    registerBonusPackers(HO_COIN_TOKEN, TokenBonusUIPacker())
    registerBonusPackers('entitlements', EntitlementBonusUIPacker())
