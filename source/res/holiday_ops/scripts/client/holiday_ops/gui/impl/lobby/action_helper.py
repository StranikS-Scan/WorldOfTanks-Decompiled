# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/action_helper.py
from __future__ import absolute_import
import typing
from future.utils import viewitems
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import ButtonActionType
from holiday_ops.gui.impl.lobby.states import GladeTownState, SackOwnerState, MarketplaceState, GiftMachineState, RewardsState
from holiday_ops.helpers.holiday_ops_helper import getAdvancedBonusName
from holiday_ops_common.ho_constants import HOATMReward
if typing.TYPE_CHECKING:
    from gui.server_events.bonuses import SimpleBonus
_FIRST_LVL = 1
ACTION_TO_STATES = {ButtonActionType.TOEVENT: (GladeTownState, True),
 ButtonActionType.TOSACKOWNER: (SackOwnerState, True),
 ButtonActionType.TOMARKERTPLACE: (MarketplaceState, True),
 ButtonActionType.TOGIFTMACHINE: (GiftMachineState, True),
 ButtonActionType.TOREWARDS: (RewardsState, False)}
BONUS_NAME_TO_BUTTON_ACTION = {HOATMReward.SACK_OWNER: ButtonActionType.TOSACKOWNER,
 HOATMReward.MARKETPLACE: ButtonActionType.TOMARKERTPLACE}

def getBonusesNames(bonuses):
    names = []
    for bonus in bonuses:
        bonusName = getAdvancedBonusName(bonus)
        names.append(bonusName)

    return names


def getButtonAction(level, bonuses):
    if level == _FIRST_LVL:
        return ButtonActionType.TOEVENT
    bonusesNames = getBonusesNames(bonuses)
    for bonusName, action in viewitems(BONUS_NAME_TO_BUTTON_ACTION):
        if bonusName in bonusesNames:
            return action

    return ButtonActionType.UNDEFINED
