# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/gui/hangar_presets/grinch_hangar_presets_getter.py
from __future__ import absolute_import
from grinch_common.grinch_constants import QUEUE_TYPE, ARENA_BONUS_TYPE
from grinch.gui.Scaleform.daapi.view.lobby.header.helpers.controls_helpers import GrinchLobbyHeaderHelper
from gui.hangar_presets.providers.default_dynamic_gui_provider import DefaultHangarDynamicGuiProvider

class GrinchPresetsGetter(DefaultHangarDynamicGuiProvider):
    __slots__ = ()
    _QUEUE_TYPE = QUEUE_TYPE.GRINCH
    _BONUS_TYPES = (ARENA_BONUS_TYPE.GRINCH,)
    _LOBBY_HEADER_HELPER = GrinchLobbyHeaderHelper
