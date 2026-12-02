# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/gui/Scaleform/daapi/view/battle/ingame_menu.py
from __future__ import absolute_import
from BWUtil import AsyncReturn
from grinch.gui.grinch_gui_constants import VIEW_ALIAS
from gui.battle_control.battle_session import BattleExitResult
from gui.Scaleform.daapi.view.battle.shared.ingame_menu import IngameMenu
from gui.Scaleform.daapi.view.battle.shared.premature_leave import _DIMMER_ALPHA, _PREMATURE_LEAVE_DIALOG_ID
from gui.Scaleform.framework.managers.loaders import SFViewLoadParams
from gui.impl.gen import R
from gui.impl.pub.dialog_window import DialogButtons
from gui.shared import g_eventBus, EVENT_BUS_SCOPE
from gui.shared.events import LoadViewEvent
from helpers import dependency
from skeletons.gui.battle_session import IBattleSessionProvider
from wg_async import wg_await, wg_async

@wg_async
def _showLeaverAliveWindow(parent):
    from gui.impl.dialogs import dialogs
    from gui.impl.dialogs.gf_builders import ConfirmCancelDialogBuilder
    from gui.impl.lobby.dialogs.full_screen_dialog_view import FullScreenDialogWindowWrapper
    quitBattleLeaverR = R.strings.ingame_gui.grinchBattle.quit.leaver
    builder = ConfirmCancelDialogBuilder(uniqueID=_PREMATURE_LEAVE_DIALOG_ID)
    builder.setDimmerAlpha(_DIMMER_ALPHA)
    builder.setTitle(quitBattleLeaverR.title())
    builder.setConfirmButtonLabel(quitBattleLeaverR.submit())
    builder.setCancelButtonLabel(quitBattleLeaverR.cancel())
    builder.setFocusedButtonID(DialogButtons.CANCEL)
    builder.setDescription(quitBattleLeaverR.descriptionAlive())
    builder.setIcon(R.images.grinch.gui.maps.icons.battle.deserterLeaveBattle())
    dialog = FullScreenDialogWindowWrapper(builder.buildView(), parent=parent, doBlur=False)
    result = yield wg_await(dialogs.show(dialog))
    raise AsyncReturn(result.result == DialogButtons.SUBMIT)


class GrinchIngameMenu(IngameMenu):
    sessionProvider = dependency.descriptor(IBattleSessionProvider)

    def settingsClick(self):
        g_eventBus.handleEvent(LoadViewEvent(SFViewLoadParams(VIEW_ALIAS.GRINCH_SETTINGS_WINDOW)), scope=EVENT_BUS_SCOPE.BATTLE)

    def _showLeaverAliveWindow(self, isPlayerIGR):
        return _showLeaverAliveWindow(self.getParentWindow())

    def _getExitResult(self):
        if self.sessionProvider.isReplayPlaying:
            return BattleExitResult(False, None)
        else:
            arenaDP = self.sessionProvider.getArenaDP()
            vInfo = arenaDP.getVehicleInfo()
            return BattleExitResult(True, vInfo.player)
