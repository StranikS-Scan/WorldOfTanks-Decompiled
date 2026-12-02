# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/__init__.py
from __future__ import absolute_import
from frameworks.wulf import WindowLayer
from gui.Scaleform.framework import ScopeTemplates, ViewSettings
from gui.Scaleform.framework.package_layout import PackageBusinessHandler
from gui.app_loader import settings as app_settings
from gui.shared.event_bus import EVENT_BUS_SCOPE
from holiday_ops.gui.ho_constants import VIEW_ALIAS

def getStateMachineRegistrators():
    from holiday_ops.gui.impl.lobby.states import registerStates, registerTransitions
    return (registerStates, registerTransitions)


def registerHolidayOpsUtilWebAPI():
    from gui.Scaleform.daapi.view.lobby.store.browser.web_handlers import _SHOP_HANDLERS
    from holiday_ops.web.ui.holiday_ops_ui import HolidayOpsUtilWebApi
    from web.web_client_api.ui import UtilWebApi
    _SHOP_HANDLERS.remove(UtilWebApi)
    _SHOP_HANDLERS.append(HolidayOpsUtilWebApi)


def registerHOLobby():
    from gui.shared.system_factory import registerDynamicLobbyHeaderTypes
    from holiday_ops.gui.impl.lobby.page.lobby_header import LobbyHeader, isHOLobbyHeaderEnabled
    registerDynamicLobbyHeaderTypes(isHOLobbyHeaderEnabled, LobbyHeader)


def getViewSettings():
    from holiday_ops.gui.impl.lobby.lootbox_system.info_page import InfoPageWindow
    from holiday_ops.gui.impl.lobby.lootbox_system.main_view import MainWindow
    return (ViewSettings(VIEW_ALIAS.HO_LOOT_BOXES_INFO_VIEW, InfoPageWindow, '', WindowLayer.TOP_WINDOW, VIEW_ALIAS.HO_LOOT_BOXES_INFO_VIEW, ScopeTemplates.LOBBY_SUB_SCOPE), ViewSettings(VIEW_ALIAS.HO_LOOT_BOXES_MAIN_VIEW, MainWindow, '', WindowLayer.TOP_WINDOW, VIEW_ALIAS.HO_LOOT_BOXES_MAIN_VIEW, ScopeTemplates.LOBBY_SUB_SCOPE))


def getBusinessHandlers():
    return (_HOLootBoxBusinessHandler(),)


class _HOLootBoxBusinessHandler(PackageBusinessHandler):

    def __init__(self):
        listeners = ((VIEW_ALIAS.HO_LOOT_BOXES_INFO_VIEW, self.loadViewByCtxEvent), (VIEW_ALIAS.HO_LOOT_BOXES_MAIN_VIEW, self.loadViewByCtxEvent))
        super(_HOLootBoxBusinessHandler, self).__init__(listeners, app_settings.APP_NAME_SPACE.SF_LOBBY, EVENT_BUS_SCOPE.LOBBY)


def getContextMenuHandlers():
    pass
