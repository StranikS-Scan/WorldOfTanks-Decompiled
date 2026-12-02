# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/messenger/proto/xmpp/messages/provider.py
from constants import NOVICE_RESTRICTIONS_BAN_TYPE
from helpers import dependency
from messenger.m_constants import PROTO_TYPE
from messenger.proto.events import g_messengerEvents
from messenger.proto.xmpp import find_criteria
from messenger.proto.xmpp.errors import createChatBanError
from messenger.proto.xmpp.extensions import chat as chat_ext
from messenger.proto.xmpp.find_criteria import XMPPChannelByJIDFindCriteria, XMPPChannelByNameFindCriteria
from messenger.proto.xmpp.gloox_wrapper import ClientHolder
from messenger.storage import storage_getter
from skeletons.gui.game_control import IReferralProgramController

class ChatProvider(ClientHolder):
    __slots__ = ()

    @storage_getter('channels')
    def channelsStorage(self):
        return None

    @storage_getter('users')
    def usersStorage(self):
        return None

    @storage_getter('playerCtx')
    def playerCtx(self):
        return None

    def clear(self):
        pass

    def release(self, **kwargs):
        pass

    def suspend(self):
        pass

    def restore(self, jid, state):
        return False

    def getChannelByJID(self, jid):
        return self.channelsStorage.getChannelByCriteria(XMPPChannelByJIDFindCriteria(jid))

    def getChannelByName(self, jid):
        return self.channelsStorage.getChannelByCriteria(XMPPChannelByNameFindCriteria(jid))

    def hasChannel(self, jid):
        return self.getChannelByJID(jid) is not None

    def setUserAction(self, actionID, contact):
        pass

    def sendMessage(self, jid, body, filters):
        _, exists = self._searchChannel(jid)
        if exists is None:
            return
        else:
            dbID = jid.getDatabaseID()
            if not self.__canSend(dbID, exists):
                error = createChatBanError(self.playerCtx.getBanInfo())
                if error:
                    g_messengerEvents.onErrorReceived(error)
                return
            self._repeatMessage(exists, body, filters)
            self.client().sendMessage(chat_ext.ChatMessageHolder(exists.getMessageType(), jid, msgBody=body))
            return

    def addMessage(self, jid, message):
        _, exists = self._searchChannel(jid)
        if exists is None:
            return
        else:
            if message.body:
                g_messengerEvents.channels.onMessageReceived(message, exists)
            return

    def handlePresence(self, jid, resource):
        return False

    def handleIQ(self, iqID, iqType, pyGlooxTag):
        return False

    def _searchChannel(self, jid, name=''):
        raise NotImplementedError

    def _repeatMessage(self, channel, body, filters):
        pass

    def _addChannel(self, channel, byAction=False, isJoined=True):
        result = self.channelsStorage.addChannel(channel)
        if result:
            g_messengerEvents.channels.onChannelInited(channel)
        if byAction:
            g_messengerEvents.channels.onPlayerEnterChannelByAction(channel)
        channel.setJoined(isJoined)
        channel.setStored(True)
        return result

    def _removeChannel(self, channel):
        result = self.channelsStorage.removeChannel(channel, clear=False)
        if result:
            g_messengerEvents.channels.onChannelDestroyed(channel)
            channel.clear()
        return result

    def _getChannelsIterator(self, msgType):
        channels = self.channelsStorage.getChannelsByCriteria(find_criteria.XMPPChannelFindCriteria(msgType))
        for channel in channels:
            yield channel

    def __canSend(self, dbID, exists):
        banInfo = self.playerCtx.getBanInfo()
        if not banInfo:
            return True
        banItem = banInfo.getFirstActiveItem(game=banInfo.getCurrentGame(), components=exists.getBanComponent())
        if banItem is None:
            return True
        elif dbID == 0:
            return banItem.banType == NOVICE_RESTRICTIONS_BAN_TYPE
        elif banItem.banType != NOVICE_RESTRICTIONS_BAN_TYPE:
            return False
        rfCtrl = dependency.instance(IReferralProgramController)
        recruiterDbId = rfCtrl.getRecruiterDbId()
        if recruiterDbId and recruiterDbId == dbID:
            return True
        elif rfCtrl.isRecruit(dbID):
            return True
        user = self.usersStorage.getUser(dbID, PROTO_TYPE.XMPP)
        if user is None:
            return False
        else:
            return True if user.isConfirmedFriend() else False
