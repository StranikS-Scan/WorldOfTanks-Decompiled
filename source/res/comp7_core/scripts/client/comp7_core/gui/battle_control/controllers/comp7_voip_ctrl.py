# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: comp7_core/scripts/client/comp7_core/gui/battle_control/controllers/comp7_voip_ctrl.py
from __future__ import absolute_import
import logging
import BigWorld
import Keys
import typing
import CommandMapping
import SoundGroups
import VOIP
from account_helpers import AccountSettings
from account_helpers.AccountSettings import COMP7_IS_VOIP_IN_BATTLE_ACTIVATED
from comp7_core.gui.battle_control.interfaces import IComp7VOIPController
from comp7_core.gui.comp7_core_constants import BATTLE_CTRL_ID
from constants import ARENA_PERIOD, IS_CHINA, REQUEST_COOLDOWN, ARENA_BONUS_TYPE
from gui import g_keyEventHandlers
from gui.battle_control import event_dispatcher
from gui.impl import backport
from gui.impl.gen import R
from gui.shared.utils.key_mapping import getKey, getReadableKey
from helpers import dependency
from messenger.proto.events import g_messengerEvents
from messenger.proto.shared_messages import ClientActionMessage
from skeletons.gui.battle_session import IBattleSessionProvider
if typing.TYPE_CHECKING:
    from VOIP.VOIPManager import VOIPManager
_logger = logging.getLogger(__name__)
_VOICE_CHAT_ENTER_SOUND_EVENT = 'comp_7_voicechat_enter'
_VOICE_CHAT_EXIT_SOUND_EVENT = 'comp_7_voicechat_exit'

class Comp7VOIPController(IComp7VOIPController):
    __slots__ = ('__messageShown', '__cooldownCallback', '__isTeamChannelAvailable')
    __sessionProvider = dependency.descriptor(IBattleSessionProvider)

    def __init__(self, isTeamChannelAvailable):
        super(Comp7VOIPController, self).__init__()
        self.__messageShown = False
        self.__cooldownCallback = None
        self.__isTeamChannelAvailable = isTeamChannelAvailable
        return

    def getControllerID(self):
        return BATTLE_CTRL_ID.COMP7_VOIP_CTRL

    @property
    def isVoipSupported(self):
        return not IS_CHINA and self.__VOIPManager.isVoiceSupported()

    @property
    def isVoipEnabled(self):
        return self.__VOIPManager.isEnabled()

    @property
    def isJoined(self):
        return self.__VOIPManager.isCurrentChannelEnabled()

    @property
    def isTeamVoipEnabled(self):
        return self.isVoipSupported and self.isVoipEnabled and self.isTeamChannelAvailable

    @property
    def isTeamChannelAvailable(self):
        return self.__isTeamChannelAvailable

    @property
    def __VOIPManager(self):
        return VOIP.getVOIPManager()

    @property
    def __arenaBonusType(self):
        return self.__sessionProvider.arenaVisitor.getArenaBonusType()

    def startControl(self, *_, **__):
        _logger.debug('[COMP7] Comp7VOIPController started.')
        self.__subscribe()

    def stopControl(self):
        _logger.debug('[COMP7] Comp7VOIPController stopped.')
        self.__unsubscribe()
        self.__messageShown = False
        self.__clearCooldown()

    def arenaLoadCompleted(self):
        self.__tryActivateVOIP()

    def toggleChannelConnection(self, automatic=False):
        if self.__sessionProvider.isReplayPlaying:
            return
        elif self.__cooldownCallback is not None:
            _logger.info('Failed to toggle Comp7 team VOIP channel. Cooldown is in progress.')
            return
        elif not self.isTeamChannelAvailable and self.isVoipSupported:
            if not self.__isSoloPlayer():
                event_dispatcher.toggleVoipChannelEnabled(self.__arenaBonusType)
            return
        elif not self.isTeamVoipEnabled:
            _logger.error('Failed to toggle Comp7 team VOIP channel. Joining is not allowed.')
            return
        else:
            _logger.info('toggleChannelConnection')
            if not automatic and self.__isSoloPlayer():
                AccountSettings.setSettings(COMP7_IS_VOIP_IN_BATTLE_ACTIVATED, not self.__VOIPManager.isCurrentChannelEnabled())
            event_dispatcher.toggleVoipChannelEnabled(ARENA_BONUS_TYPE.COMP7)
            self.__cooldownCallback = BigWorld.callback(REQUEST_COOLDOWN.SET_VIVOX_PRESENCE + 1.0, self.__clearCooldown)
            return

    def __subscribe(self):
        g_keyEventHandlers.add(self.__handleKeyEvent)
        voipMgr = VOIP.getVOIPManager()
        voipMgr.onChannelAvailable += self.__onChannelAvailable

    def __unsubscribe(self):
        g_keyEventHandlers.discard(self.__handleKeyEvent)
        voipMgr = VOIP.getVOIPManager()
        voipMgr.onChannelAvailable -= self.__onChannelAvailable

    def __onChannelAvailable(self, *_, **__):
        self.__tryActivateVOIP()

    def __tryActivateVOIP(self):
        if self.isVoipSupported and self.isTeamChannelAvailable and self.__VOIPManager.isChannelAvailable():
            if self.__isSoloPlayer():
                self.__restoreChannelState()
            self.__tryShowInfoMessage()

    def __restoreChannelState(self):
        wasActivePreviously = AccountSettings.getSettings(COMP7_IS_VOIP_IN_BATTLE_ACTIVATED)
        if wasActivePreviously != self.__VOIPManager.isCurrentChannelEnabled():
            self.toggleChannelConnection(automatic=True)

    def __isSoloPlayer(self):
        return not self.__sessionProvider.getArenaDP().getVehicleInfo().prebattleID

    def __tryShowInfoMessage(self):
        if self.__messageShown or self.__VOIPManager.isCurrentChannelEnabled():
            return
        else:
            arenaPeriod = self.__sessionProvider.shared.arenaPeriod.getPeriod()
            if arenaPeriod <= ARENA_PERIOD.PREBATTLE:
                message = self.__getMessage()
                if message is not None:
                    g_messengerEvents.onCustomMessage(message)
                    self.__messageShown = True
            return

    def __getMessage(self):
        command = CommandMapping.CMD_VOICECHAT_ENABLE
        resStr = R.strings.comp7_ext.battleMessages
        if not self.isVoipEnabled:
            text = backport.text(resStr.withoutVOIP())
        elif getKey(command) == Keys.KEY_NONE:
            text = backport.text(resStr.specifyVOIP())
        else:
            text = backport.text(resStr.enableVOIP(), keyName=getReadableKey(command))
        return ClientActionMessage(text)

    def __handleKeyEvent(self, event):
        canToggleTeamChannel = self.isTeamVoipEnabled
        canTogglePlatoonChannel = self.isVoipSupported and not self.isTeamChannelAvailable
        if not canToggleTeamChannel and not canTogglePlatoonChannel:
            return
        if event.key == getKey(CommandMapping.CMD_VOICECHAT_ENABLE):
            if event.isKeyDown() and not event.isRepeatedEvent():
                if canToggleTeamChannel:
                    soundEvent = _VOICE_CHAT_ENTER_SOUND_EVENT if not self.isJoined else _VOICE_CHAT_EXIT_SOUND_EVENT
                    SoundGroups.g_instance.playSound2D(soundEvent)
                self.toggleChannelConnection()

    def __clearCooldown(self):
        if self.__cooldownCallback is not None:
            BigWorld.cancelCallback(self.__cooldownCallback)
            self.__cooldownCallback = None
        return
