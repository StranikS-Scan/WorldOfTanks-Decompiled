# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/calendar_view.py
from __future__ import absolute_import
import typing
from frameworks.wulf import WindowFlags, WindowLayer
from advent_calendar.gui.impl.gen.view_models.views.lobby.main_view_model import TooltipConstants
from advent_calendar.gui.impl.lobby.feature.calendar_view import CalendarView as BaseCalendarView
from advent_calendar.gui.impl.lobby.feature.tooltips.advent_calendar_simple_tooltip_view import createAdventCalendarSimpleTooltip
from advent_calendar_ho.gui.impl.lobby.feature.currency_provider import HOCurrencyProvider
from advent_calendar_ho.gui.impl.lobby.feature.progression_reward_packers import getProgressionBonusPacker
from advent_calendar_ho.gui.impl.lobby.feature.resources_balance_view import ResourceBalancePanel
from advent_calendar_ho.gui.impl.lobby.feature.tooltips.advent_calendar_big_lootbox_tooltip import AdventCalendarBigLootBoxTooltip
from gui.impl import backport
from gui.impl.gen import R
from gui.impl.pub.lobby_window import LobbyWindow
if typing.TYPE_CHECKING:
    from typing import Callable, Dict
    from gui.impl.pub.view_component import ViewComponent

class CalendarView(BaseCalendarView):
    _BALANCE_PANEL_RESOURCE = 'coui://holiday_ops/gui/gameface/_dist/production/mono/plugins/holiday_ops/balance_panel/balance_panel.js'

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.advent_calendar_ho.mono.lobby.tooltips.advent_calendar_big_loot_box_tooltip():
            tooltipData = self.getTooltipData(event)
            if tooltipData is None:
                return
            return AdventCalendarBigLootBoxTooltip(*tooltipData.specialArgs)
        else:
            tooltipId = event.getArgument('tooltipId', '')
            if tooltipId == TooltipConstants.NOT_ENOUGH.value:
                header = backport.text(R.strings.advent_calendar_ho.mainView.tooltip.notEnoughResources.title())
                body = backport.text(R.strings.advent_calendar_ho.mainView.tooltip.notEnoughResources.description())
                return createAdventCalendarSimpleTooltip(header, body)
            return super(CalendarView, self).createToolTipContent(event, contentID)

    @staticmethod
    def _getProgressionBonusPacker():
        return getProgressionBonusPacker()

    @staticmethod
    def _getPostActivePhaseSubTitle():
        return backport.text(R.strings.advent_calendar_ho.mainView.postActivePhase.subTitle())

    def _onLoading(self, *args, **kwargs):
        super(CalendarView, self)._onLoading(*args, **kwargs)
        self.viewModel.setBalancePluginPath(self._BALANCE_PANEL_RESOURCE)

    def _getChildComponents(self):
        holidayOps = R.aliases.holiday_ops.default
        return {holidayOps.BalancePanel(): lambda : ResourceBalancePanel(self._onClose, self.__isConvertPopoverAvailable)}

    def __isConvertPopoverAvailable(self):
        return not self.viewModel.getDoorOpenBlocked()


class CalendarWindow(LobbyWindow):

    def __init__(self, parent=None):
        super(CalendarWindow, self).__init__(WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN, layer=WindowLayer.FULLSCREEN_WINDOW, content=CalendarView(HOCurrencyProvider()), parent=parent)
