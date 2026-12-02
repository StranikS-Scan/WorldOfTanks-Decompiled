# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/gui/impl/lobby/platoon/grinch_platoon_members_view.py
from __future__ import absolute_import
from enum import Enum
from gui.impl import backport
from gui.impl.gen import R
from gui.impl.lobby.platoon.view.platoon_members_view import SquadMembersView
from gui.impl.lobby.platoon.view.subview.platoon_chat_subview import ChatSubview
from helpers import i18n
from gui.Scaleform.daapi.view.lobby.cyberSport import PLAYER_GUI_STATUS
from gui.impl.gen.view_models.views.lobby.platoon.slot_model import SlotModel

class _PrebattleTypes(Enum):
    GRINCH = 'grinch'


class GrinchMembersView(SquadMembersView):
    _prebattleType = _PrebattleTypes.GRINCH
    _layoutID = R.views.grinch.lobby.platoon.MembersWindow()

    def _onLoading(self):
        super(GrinchMembersView, self)._onLoading()
        self.viewModel.setShouldShowFindPlayersButton(False)

    def _addSubviews(self):
        self._addSubviewToLayout(ChatSubview())

    def _onFindPlayers(self):
        pass

    def _getTitle(self):
        title = ''.join((i18n.makeString(backport.text(R.strings.platoon.squad())), i18n.makeString(backport.text(R.strings.platoon.members.header.grinch()))))
        return title

    def _getWindowInfoTooltipHeaderAndBody(self):
        tooltipHeader = backport.text(R.strings.platoon.grinch.members.header.tooltip.header())
        tooltipBody = backport.text(R.strings.platoon.grinch.members.header.tooltip.body())
        return (tooltipHeader, tooltipBody)

    def _setPlayerData(self, accID, isWTREnabled, slotData, playerData, slotModel):
        super(GrinchMembersView, self)._setPlayerData(accID, isWTREnabled, slotData, playerData, slotModel)
        isCurrentUser = slotModel.player.getIsCurrentUser()
        playerStatus = slotData.get('playerStatus', PLAYER_GUI_STATUS.NORMAL)
        if isCurrentUser and playerStatus != PLAYER_GUI_STATUS.READY:
            slotModel.setInfoText(backport.text(R.strings.platoon.grinch.members.card.selectVehicle()))
