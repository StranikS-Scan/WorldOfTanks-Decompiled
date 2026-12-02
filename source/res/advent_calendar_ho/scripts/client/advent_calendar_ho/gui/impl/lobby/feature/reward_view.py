# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/reward_view.py
from __future__ import absolute_import
import typing
from advent_calendar.gui.impl.lobby.feature.reward_view import sortBonuses, RewardView as BaseRewardView
from advent_calendar_ho.gui.impl.lobby.feature.bonus_grouper import RewardsBonusGroups, RewardBonusGrouper
from advent_calendar_ho.gui.impl.lobby.feature.bonus_packers import getRewardBonusPacker
from advent_calendar_ho.gui.impl.lobby.feature.tooltips.advent_calendar_big_lootbox_tooltip import AdventCalendarBigLootBoxTooltip
from frameworks.wulf import WindowFlags, WindowLayer
from gui.impl.gen import R
from gui.impl.pub.lobby_window import LobbyWindow
from gui.shared.event_dispatcher import showLootBoxEntry
from holiday_ops.gui.impl.lobby.tooltips.ny_gift_machine_token_tooltip import NyGiftMachineTokenTooltip
if typing.TYPE_CHECKING:
    from typing import Any, List
    from gui.server_events.bonuses import SimpleBonus
_BONUSES_ORDER = (RewardsBonusGroups.LOOTBOX,
 RewardsBonusGroups.EXPERIMENTAL_EQUIPMENT,
 RewardsBonusGroups.MENTORING_LICENSE,
 RewardsBonusGroups.NY_GP_TOKEN,
 RewardsBonusGroups.NY_TOY,
 RewardsBonusGroups.CREW_MEMBER,
 RewardsBonusGroups.STYLE_2D,
 RewardsBonusGroups.FREEXP,
 RewardsBonusGroups.PREMIUM,
 RewardsBonusGroups.COMPONENTS,
 RewardsBonusGroups.HO_COIN,
 RewardsBonusGroups.CREDITS,
 RewardsBonusGroups.RESERVE_CREDITS,
 RewardsBonusGroups.RESERVE_EXP,
 RewardsBonusGroups.CREW_BONUSES,
 RewardsBonusGroups.BATTLE_BONUS_5X,
 RewardsBonusGroups.RECERTIFICATION_FORM,
 RewardsBonusGroups.DECAL,
 RewardsBonusGroups.RESERVE_COMBINED_EXP)

class RewardView(BaseRewardView):
    _REWARD_RESOURCE = 'coui://advent_calendar_ho/gui/gameface/_dist/production/mono/plugins/lobby/advent_calendar_reward_view_reward/advent_calendar_reward_view_reward.js'
    _REWARD_INFO_RESOURCE = 'coui://advent_calendar_ho/gui/gameface/_dist/production/mono/plugins/lobby/advent_calendar_reward_view_reward_info/advent_calendar_reward_view_reward_info.js'

    def _onLoading(self, dayId, isProgressionReward, bonuses, *args, **kwargs):
        super(RewardView, self)._onLoading(dayId, isProgressionReward, bonuses, *args, **kwargs)
        with self.viewModel.transaction() as vm:
            vm.setRewardPlugin(self._REWARD_RESOURCE)
            vm.setRewardInfoPlugin(self._REWARD_INFO_RESOURCE)

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.advent_calendar_ho.mono.lobby.tooltips.advent_calendar_big_loot_box_tooltip():
            tooltipData = self.getTooltipData(event)
            if tooltipData is None:
                return
            return AdventCalendarBigLootBoxTooltip(None)
        else:
            return NyGiftMachineTokenTooltip() if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip() else super(RewardView, self).createToolTipContent(event, contentID)

    @staticmethod
    def _getSortedBonuses(bonuses):
        return sortBonuses(RewardBonusGrouper(RewardsBonusGroups).group(bonuses), bonusesOrder=_BONUSES_ORDER)

    @staticmethod
    def _getRewardBonusPacker():
        return getRewardBonusPacker()

    def _onOpenBoxes(self):
        super(RewardView, self)._onOpenBoxes()
        showLootBoxEntry()


class RewardWindow(LobbyWindow):

    def __init__(self, dayId, isProgressionReward, data, currency='', parent=None):
        super(RewardWindow, self).__init__(WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN, layer=WindowLayer.FULLSCREEN_WINDOW, content=RewardView(dayId, isProgressionReward, data, currency=currency), parent=parent)
