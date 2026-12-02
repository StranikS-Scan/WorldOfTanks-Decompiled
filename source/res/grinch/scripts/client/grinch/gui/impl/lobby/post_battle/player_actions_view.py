# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/gui/impl/lobby/post_battle/player_actions_view.py
from __future__ import absolute_import
import typing
from gui.impl.gui_decorators import args2params
from gui.impl.pub import ViewImpl
from gui.prb_control import prbDispatcherProperty, prbEntityProperty
from gui.prb_control.entities.base.ctx import PrbAction, SendInvitesCtx
from gui.prb_control.entities.listener import IGlobalListener
from gui.shared import event_dispatcher as shared_events, events, g_eventBus
from gui.shared.event_bus import EVENT_BUS_SCOPE
from gui.shared.utils.functions import showSentInviteMessage
from messenger.m_constants import PROTO_TYPE, USER_ACTION_ID
from messenger.proto import proto_getter
from messenger.proto.events import g_messengerEvents
from messenger.storage import MessengerStorageDescriptor, UsersStorage
from skeletons.connection_mgr import IConnectionManager
from skeletons.gui.game_control import IPlatoonController
from helpers import dependency
from grinch.gui.grinch_gui_constants import PREBATTLE_ACTION_NAME
from grinch_common.grinch_constants import PREBATTLE_TYPE
if typing.TYPE_CHECKING:
    from typing import Any, Iterator, Tuple
    from gui.prb_control.dispatcher import _PreBattleDispatcher
    from gui.prb_control.entities.base.entity import BasePrbEntity
    from gui.prb_control.items.unit_items import PlayerUnitInfo
    from messenger.proto.migration.plugin import MigrationPlugin
    from messenger.proto.entities import SharedUserEntity
    from grinch.gui.impl.gen.view_models.views.lobby.post_battle.score_player_model import ScorePlayerModel
_CONTACT_ACTIONS = (USER_ACTION_ID.FRIEND_ADDED,
 USER_ACTION_ID.FRIEND_REMOVED,
 USER_ACTION_ID.IGNORED_ADDED,
 USER_ACTION_ID.IGNORED_REMOVED,
 USER_ACTION_ID.TMP_IGNORED_ADDED,
 USER_ACTION_ID.TMP_IGNORED_REMOVED)

class PlayerActionsView(ViewImpl, IGlobalListener):
    __slots__ = ()
    __connectionMgr = dependency.descriptor(IConnectionManager)
    __platoonCtrl = dependency.descriptor(IPlatoonController)
    __userStorage = MessengerStorageDescriptor(UsersStorage)

    @proto_getter(PROTO_TYPE.MIGRATION)
    def proto(self):
        return None

    @prbDispatcherProperty
    def prbDispatcher(self):
        return None

    @prbEntityProperty
    def prbEntity(self):
        return None

    @args2params(int)
    def showPlayerServiceRecord(self, databaseID):
        if not self._canActOnPlayer(databaseID):
            return

        def onDossierReceived(dossierDatabaseID, dossierUserName):
            shared_events.showProfileWindow(dossierDatabaseID, dossierUserName)

        shared_events.requestProfile(databaseID, self._getUserName(databaseID), successCallback=onDossierReceived)

    @args2params(int)
    def addFriend(self, databaseID):
        if not self._canActOnPlayer(databaseID):
            return
        self.proto.contacts.addFriend(databaseID, self._getUserName(databaseID))
        self._updatePlayersState()

    @args2params(int)
    def removeFriend(self, databaseID):
        if not self._canActOnPlayer(databaseID):
            return
        self.proto.contacts.removeFriend(databaseID)
        self._updatePlayersState()

    @args2params(int)
    def blockPlayer(self, databaseID):
        if not self._canActOnPlayer(databaseID):
            return
        self.proto.contacts.addIgnored(databaseID, self._getUserName(databaseID))
        self._updatePlayersState()

    @args2params(int)
    def unblockPlayer(self, databaseID):
        if not self._canActOnPlayer(databaseID):
            return
        self.proto.contacts.removeIgnored(databaseID)
        self._updatePlayersState()

    @args2params(int)
    def writeMessage(self, databaseID):
        if not self._canActOnPlayer(databaseID):
            return
        self.proto.contacts.createPrivateChannel(databaseID, self._getUserName(databaseID))

    @args2params(int)
    def inviteToPlatoon(self, databaseID):
        if not self._canActOnPlayer(databaseID):
            return
        elif self._isInGrinchPlatoon():
            prbEntity = self.prbEntity
            if prbEntity is not None and self._canSendPlatoonInvite(prbEntity):
                prbEntity.request(SendInvitesCtx([databaseID], ''))
                showSentInviteMessage(self.__userStorage.getUser(databaseID))
            return
        else:
            action = PrbAction(PREBATTLE_ACTION_NAME.GRINCH_SQUAD, accountsToInvite=(databaseID,))
            g_eventBus.handleEvent(events.PrbActionEvent(action, events.PrbActionEvent.SELECT), EVENT_BUS_SCOPE.LOBBY)
            return

    def isFriend(self, databaseID):
        user = self.__userStorage.getUser(databaseID)
        return user is not None and user.isFriend()

    def isBlocked(self, databaseID):
        user = self.__userStorage.getUser(databaseID)
        return user is not None and user.isIgnored()

    def canInviteToPlatoon(self, databaseID):
        if not self._canActOnPlayer(databaseID):
            return False
        else:
            prbEntity = self.prbEntity
            if self.prbDispatcher is None or prbEntity is None or prbEntity.isInQueue():
                return False
            return self._canSendPlatoonInvite(prbEntity) and databaseID not in prbEntity.getPlayers() if self._isInGrinchPlatoon() else True

    def onUnitPlayerAdded(self, _):
        self._updatePlayersState()

    def onUnitPlayerRemoved(self, _):
        self._updatePlayersState()

    def onUnitPlayersListChanged(self):
        self._updatePlayersState()

    def onUnitMembersListChanged(self):
        self._updatePlayersState()

    def onPrbEntitySwitched(self):
        self._updatePlayersState()

    def _getEvents(self):
        model = self.getViewModel()
        return ((g_messengerEvents.users.onUserActionReceived, self._onUserActionReceived),
         (model.onShowPlayerServiceRecord, self.showPlayerServiceRecord),
         (model.onAddFriend, self.addFriend),
         (model.onRemoveFriend, self.removeFriend),
         (model.onBlockPlayer, self.blockPlayer),
         (model.onUnblockPlayer, self.unblockPlayer),
         (model.onWriteMessage, self.writeMessage),
         (model.onInviteToPlatoon, self.inviteToPlatoon))

    def _onLoading(self, *args, **kwargs):
        super(PlayerActionsView, self)._onLoading(*args, **kwargs)
        self.startGlobalListening()

    def _finalize(self):
        self.stopGlobalListening()
        super(PlayerActionsView, self)._finalize()

    def _iterateTeamsPlayers(self):
        raise NotImplementedError

    def _getUserName(self, databaseID):
        for playerModel, _ in self._iterateTeamsPlayers():
            if playerModel.getDatabaseID() == databaseID:
                return playerModel.getName()

    def _updatePlayersState(self):
        for playerModel, teamPlayers in self._iterateTeamsPlayers():
            databaseID = playerModel.getDatabaseID()
            playerModel.setIsFriend(self.isFriend(databaseID))
            playerModel.setIsBlocked(self.isBlocked(databaseID))
            playerModel.setCanInviteToPlatoon(self.canInviteToPlatoon(databaseID))
            teamPlayers.invalidate()

    def _canActOnPlayer(self, databaseID):
        return bool(databaseID) and databaseID != self.__connectionMgr.databaseID

    def _isInGrinchPlatoon(self):
        return self.__platoonCtrl.isInPlatoon() and self.__platoonCtrl.getPrbEntityType() == PREBATTLE_TYPE.GRINCH

    def _canSendPlatoonInvite(self, prbEntity):
        return prbEntity.getPermissions().canSendInvite() and self.__platoonCtrl.hasFreeSlot()

    def _onUserActionReceived(self, actionID, user, shadowMode):
        if actionID in _CONTACT_ACTIONS:
            self._updatePlayersState()
