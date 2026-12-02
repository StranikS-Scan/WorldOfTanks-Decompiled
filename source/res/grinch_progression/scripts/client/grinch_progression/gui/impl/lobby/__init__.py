# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/gui/impl/lobby/__init__.py
from __future__ import absolute_import
from frameworks.wulf import WindowLayer
from grinch_progression.gui.impl.lobby.views.game_board import GameBoardWindow
from grinch_progression.gui.impl.lobby.views.info_view import GameBoardInfoWindow
from gui.app_loader import settings as app_settings
from gui.Scaleform.daapi.settings.views import VIEW_ALIAS
from gui.Scaleform.framework import ScopeTemplates
from gui.Scaleform.framework import ViewSettings
from gui.Scaleform.framework.package_layout import PackageBusinessHandler
from gui.shared import EVENT_BUS_SCOPE

def getStateMachineRegistrators():
    from grinch_progression.gui.impl.lobby.states import registerStates, registerTransitions
    return (registerStates, registerTransitions)


def getViewSettings():
    return (ViewSettings(VIEW_ALIAS.HOLIDAY_OPS_GAMEBOARD, GameBoardWindow, '', WindowLayer.SUB_VIEW, VIEW_ALIAS.HOLIDAY_OPS_GAMEBOARD, ScopeTemplates.LOBBY_SUB_SCOPE), ViewSettings(VIEW_ALIAS.HOLIDAY_OPS_GAMEBOARD_INFO, GameBoardInfoWindow, '', WindowLayer.SUB_VIEW, VIEW_ALIAS.HOLIDAY_OPS_GAMEBOARD_INFO, ScopeTemplates.LOBBY_SUB_SCOPE))


def getBusinessHandlers():
    return tuple([GrinchProgressionLobbyBusinessHandler()])


class GrinchProgressionLobbyBusinessHandler(PackageBusinessHandler):

    def __init__(self):
        listeners = ((VIEW_ALIAS.HOLIDAY_OPS_GAMEBOARD, self.loadViewByCtxEvent), (VIEW_ALIAS.HOLIDAY_OPS_GAMEBOARD_INFO, self.loadViewByCtxEvent))
        super(GrinchProgressionLobbyBusinessHandler, self).__init__(listeners, app_settings.APP_NAME_SPACE.SF_LOBBY, EVENT_BUS_SCOPE.LOBBY)


def getContextMenuHandlers():
    pass


def registerGrinchProgressionAwardFormatters():
    from gui.Scaleform.daapi.view.lobby.missions.missions_helper import getCardAwardsFormatter, getDetailedCardAwardsFormatter, getMissionAwardsFormatter
    from grinch_progression.gui.server_events.awards_formatters import GrinchTokenFormatter
    formatter = GrinchTokenFormatter()
    formatters = {'tokens': formatter,
     'battleToken': formatter}
    getCardAwardsFormatter().addFormatter(formatters)
    getDetailedCardAwardsFormatter().addFormatter(formatters)
    getMissionAwardsFormatter().addFormatter(formatters)


def registerGrinchProgressionBonusPackers():
    from gui.shared.system_factory import registerBonusPackers
    from grinch_progression.gui.server_events.mission_progress_bonus_packer import GrinchTokenBonusUIPacker
    registerBonusPackers('battleToken', GrinchTokenBonusUIPacker())
