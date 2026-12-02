# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/messenger/formatters/chat_message.py
from __future__ import absolute_import
from past.builtins import unicode
from helpers import dependency
from messenger import g_settings
from messenger.ext.player_helpers import isCurrentPlayer
from messenger.formatters import TimeFormatter, escapeSmileys
from messenger.m_constants import USER_GUI_TYPE
from messenger.storage import MessengerStorageDescriptor, UsersStorage
from skeletons.gui.battle_session import IBattleSessionProvider
from skeletons.gui.lobby_context import ILobbyContext

class _BattleMessageBuilder(object):
    sessionProvider = dependency.descriptor(IBattleSessionProvider)

    def __init__(self):
        super(_BattleMessageBuilder, self).__init__()
        self._ctx = {'playerColor': '',
         'playerName': '',
         'messageColor': '',
         'messageText': ''}

    def setColors(self, avatarSessionID):
        getter = g_settings.getColorScheme
        self._ctx['playerColor'] = getter('battle/player').getHexStr('unknown')
        self._ctx['messageColor'] = getter('battle/message').getHexStr('unknown')
        return self

    def setName(self, avatarSessionID, pName=None, suffix='', vehID=None):
        name = self.sessionProvider.getCtx().getPlayerFullName(avatarSessionID=avatarSessionID, pName=pName, vID=vehID)
        name = name + suffix
        if isinstance(name, bytes):
            name = unicode(name, 'utf-8')
        self._ctx['playerName'] = escapeSmileys(name)
        return self

    def setText(self, text):
        self._ctx['messageText'] = text
        return self

    def build(self):
        return g_settings.battle.messageFormat % self._ctx


class TeamMessageBuilder(_BattleMessageBuilder):

    def setColors(self, avatarSessionID):
        pColorScheme = g_settings.getColorScheme('battle/player')
        pColor = pColorScheme.getHexStr('teammate')
        ctx = self.sessionProvider.getCtx()
        if isCurrentPlayer(avatarSessionID):
            pColor = pColorScheme.getHexStr('himself')
        elif ctx.isTeamKiller(avatarSessionID=avatarSessionID):
            pColor = pColorScheme.getHexStr('teamkiller')
        elif ctx.isSquadMan(avatarSessionID=avatarSessionID):
            pColor = pColorScheme.getHexStr('squadman')
        elif ctx.isEnemy(avatarSessionID=avatarSessionID):
            pColor = pColorScheme.getHexStr('enemy')
        self._ctx['playerColor'] = pColor
        self._ctx['messageColor'] = g_settings.getColorScheme('battle/message').getHexStr('team')
        return self


class CommonMessageBuilder(_BattleMessageBuilder):

    def setColors(self, avatarSessionID):
        pColorScheme = g_settings.getColorScheme('battle/player')
        pColor = pColorScheme.getHexStr('unknown')
        if isCurrentPlayer(avatarSessionID):
            pColor = pColorScheme.getHexStr('himself')
        else:
            ctx = self.sessionProvider.getCtx()
            if ctx.isAlly(avatarSessionID=avatarSessionID):
                if ctx.isTeamKiller(avatarSessionID=avatarSessionID):
                    pColor = pColorScheme.getHexStr('teamkiller')
                elif ctx.isSquadMan(avatarSessionID=avatarSessionID):
                    pColor = pColorScheme.getHexStr('squadman')
                else:
                    pColor = pColorScheme.getHexStr('teammate')
            elif ctx.isEnemy(avatarSessionID=avatarSessionID):
                pColor = pColorScheme.getHexStr('enemy')
        self._ctx['playerColor'] = pColor
        self._ctx['messageColor'] = g_settings.getColorScheme('battle/message').getHexStr('common')
        return self


class SquadMessageBuilder(_BattleMessageBuilder):

    def setColors(self, avatarSessionID):
        pColorScheme = g_settings.getColorScheme('battle/player')
        pColor = pColorScheme.getHexStr('squadman')
        if isCurrentPlayer(avatarSessionID):
            pColor = pColorScheme.getHexStr('himself')
        elif self.sessionProvider.getCtx().isTeamKiller(avatarSessionID=avatarSessionID):
            pColor = pColorScheme.getHexStr('teamkiller')
        self._ctx['playerColor'] = pColor
        self._ctx['messageColor'] = g_settings.getColorScheme('battle/message').getHexStr('squad')
        return self


class LobbyMessageBuilder(object):
    lobbyContext = dependency.descriptor(ILobbyContext)
    usersStorage = MessengerStorageDescriptor(UsersStorage)

    def __init__(self):
        super(LobbyMessageBuilder, self).__init__()
        self.__templateKey = ''
        self.__guiType = USER_GUI_TYPE.OTHER
        self.__name = ''
        self.__time = 0.0
        self.__text = ''

    def setTime(self, time_):
        self.__time = TimeFormatter.getMessageTimeFormat(time_)
        return self

    def getGroup(self):
        return self.__templateKey

    def setGroup(self, group):
        self.__templateKey = group
        return self

    def getGuiType(self):
        return self.__guiType

    def setGuiType(self, dbID):
        self.__guiType = self.__templateKey = self.usersStorage.getUserGuiType(dbID)
        return self

    def setName(self, dbID, nickName, clanAbbrev=None):
        self.__name = self.lobbyContext.getPlayerFullName(nickName, pDBID=dbID, clanAbbrev=clanAbbrev)
        return self

    def setText(self, text):
        self.__text = text
        return self

    def build(self):
        return g_settings.lobby.getMessageFormat(self.__templateKey).format(self.__name, self.__time, self.__text)
