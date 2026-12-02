# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/messenger/proto/bw_chat2/VOIPChatController.py
import BigWorld
import BattleReplay
import VOIP
import CommandMapping
from VOIP.voip_constants import VOIP_SUPPORTED_API
from constants import ARENA_BONUS_TYPE_IDS, ARENA_BONUS_TYPE
from debug_utils import LOG_WARNING
from adisp import adisp_async, adisp_process
from gui import GUI_SETTINGS
from gui.impl import backport
from gui.impl.gen import R
from gui.shared import g_eventBus, EVENT_BUS_SCOPE
from gui.shared.events import GameEvent
from gui.shared.utils.key_mapping import getReadableKey
from helpers import dependency
from messenger.proto.events import g_messengerEvents
from messenger.proto.interfaces import IVOIPChatController
from account_helpers.settings_core.settings_constants import SOUND
from messenger.proto.shared_messages import ACTION_MESSAGE_TYPE, ClientActionMessage
from skeletons.account_helpers.settings_core import ISettingsCore
MEDIA_ENGINE_DELAY = 2.8
MICROPHONE_CHECK_INTERVAL = 0.1

class VOIPChatController(IVOIPChatController):
    __slots__ = ('__callbacks', '__captureDevicesCallbacks', '__microphoneCheckTimer')
    settingsCore = dependency.descriptor(ISettingsCore)

    def __init__(self):
        self.__callbacks = []
        self.__captureDevicesCallbacks = []
        self.__warningShown = False
        self.__buttonPressed = False
        self.__microphoneCheckTimer = None
        self.__isMediaEngineReady = False
        self.__mediaEngineWarningTimer = None
        return

    @staticmethod
    def noiseCancellationDelay():
        return MEDIA_ENGINE_DELAY

    def start(self):
        self.__subscribeToVoipCallbacks()
        self.__initialize()

    def stop(self):
        self.__stopMicrophoneCheck()
        self.__unsubscribeFromVoipCallbacks()
        self.__callbacks = []
        self.__captureDevicesCallbacks = []

    def isReady(self):
        return VOIP.getVOIPManager().isInitialized()

    def isPlayerSpeaking(self, accountDBID):
        return bool(VOIP.getVOIPManager().isParticipantTalking(accountDBID)) if self.isVOIPEnabled() else False

    def isVOIPEnabled(self):
        return GUI_SETTINGS.voiceChat

    def isVivox(self):
        return VOIP.getVOIPManager().getAPI() == VOIP_SUPPORTED_API.VIVOX

    def isYY(self):
        return VOIP.getVOIPManager().getAPI() == VOIP_SUPPORTED_API.YY

    def isWebRTC(self):
        return VOIP.getVOIPManager().getAPI() == VOIP_SUPPORTED_API.WebRTC

    def invalidateInitialization(self):
        if self.isVOIPEnabled() and not BattleReplay.isPlaying() and not self.isReady():
            g_messengerEvents.voip.onVoiceChatInitFailed()

    def setMicrophoneMute(self, isMuted, force=False):
        voipMgr = VOIP.getVOIPManager()
        if force or voipMgr.getCurrentChannel() and not voipMgr.isInTesting():
            voipMgr.setMicMute(muted=isMuted)
            if not self.__warningShown and not self.__isMediaEngineReady and not isMuted:
                self.__warningShown = True
                self.__showInitMessage()

    def invalidateMicrophoneMute(self):
        voipMgr = VOIP.getVOIPManager()
        keyCode = CommandMapping.g_instance.get('CMD_VOICECHAT_MUTE')
        if not BigWorld.isKeyDown(keyCode) and not voipMgr.isMicMuted:
            self.setMicrophoneMute(isMuted=True, force=True)

    def __startMicrophoneCheck(self):
        self.__stopMicrophoneCheck()
        self.__microphoneCheckTimer = BigWorld.callback(MICROPHONE_CHECK_INTERVAL, self.__checkMicrophone)

    def __stopMicrophoneCheck(self):
        if self.__microphoneCheckTimer is not None:
            BigWorld.cancelCallback(self.__microphoneCheckTimer)
            self.__microphoneCheckTimer = None
        return

    def __checkMicrophone(self):
        self.__microphoneCheckTimer = None
        self.invalidateMicrophoneMute()
        self.__microphoneCheckTimer = BigWorld.callback(MICROPHONE_CHECK_INTERVAL, self.__checkMicrophone)
        return

    @adisp_async
    def requestCaptureDevices(self, firstTime=False, callback=None):
        voipMgr = VOIP.getVOIPManager()
        if not self.isReady():
            LOG_WARNING('RequestCaptureDevices. Voip has not been initialized')
            callback([])
            return
        options = self.settingsCore.options

        def resetCapturedDevice(devices, firstTime=firstTime):
            if firstTime:
                option = options.getSetting(SOUND.CAPTURE_DEVICES)
                option.apply(option.get(), firstTime)
            callback(devices)

        self.__captureDevicesCallbacks.append(resetCapturedDevice)
        voipMgr.requestCaptureDevices()

    def isCurrentChannelEnabled(self):
        return VOIP.getVOIPManager().isCurrentChannelEnabled()

    def enableCurrentChannel(self, isEnableChannel):
        VOIP.getVOIPManager().enableCurrentChannel(isEnableChannel)

    def __subscribeToVoipCallbacks(self):
        voipMgr = VOIP.getVOIPManager()
        voipMgr.onInitialized += self.__initResponse
        voipMgr.onFailedToConnect += self.__failedResponse
        voipMgr.onCaptureDevicesUpdated += self.__captureDevicesResponse
        voipMgr.onPlayerSpeaking += self.__onPlayerSpeaking
        voipMgr.onJoinedChannel += self.__onJoinedChannel
        voipMgr.onLeftChannel += self.__onLeftChannel
        g_eventBus.addListener(GameEvent.TOGGLE_VOIP_CHANNEL_ENABLED, self.__onToggleChannelEnabled, scope=EVENT_BUS_SCOPE.BATTLE)

    def __unsubscribeFromVoipCallbacks(self):
        voipMgr = VOIP.getVOIPManager()
        voipMgr.onInitialized -= self.__initResponse
        voipMgr.onFailedToConnect -= self.__failedResponse
        voipMgr.onCaptureDevicesUpdated -= self.__captureDevicesResponse
        voipMgr.onPlayerSpeaking -= self.__onPlayerSpeaking
        voipMgr.onJoinedChannel -= self.__onJoinedChannel
        voipMgr.onLeftChannel -= self.__onLeftChannel
        g_eventBus.removeListener(GameEvent.TOGGLE_VOIP_CHANNEL_ENABLED, self.__onToggleChannelEnabled, scope=EVENT_BUS_SCOPE.BATTLE)

    @adisp_process
    def __initialize(self):
        serverSettings = getattr(BigWorld.player(), 'serverSettings', {})
        voipSettings = serverSettings.get('voipSettings', {})
        if not voipSettings or 'profile' not in voipSettings:
            LOG_WARNING('Initialize. Voice chat not supported')
            return
        yield self.__initializeSettings(serverSettings['voipSettings'])

    @adisp_async
    def __initializeSettings(self, voipSettings, callback):
        activeProfile = voipSettings['profile']
        if self.isReady() and activeProfile == VOIP.getVOIPManager().getAPI():
            self.__applyUserSettings()
            callback(True)
            return
        if activeProfile == '':
            VOIP.getVOIPManager().destroy()
            LOG_WARNING('Initialize. Voice chat not supported')
            return
        self.__callbacks.append(callback)
        VOIP.getVOIPManager().initialize(voipSettings)
        self.__applyUserSettings()

    def __applyUserSettings(self):
        options = self.settingsCore.options
        vOIPSetting = options.getSetting('enableVoIP')
        vOIPSetting.initFromPref()
        channelSettings = options.getSetting(SOUND.VOIP_ENABLE_CHANNEL)
        channelSettings.initFromPref()

    def __initResponse(self, _):
        if self.isVOIPEnabled() and self.isReady():
            g_messengerEvents.voip.onVoiceChatInitSucceeded()
        while self.__callbacks:
            self.__callbacks.pop(0)(self.isReady())

    def __failedResponse(self):
        self.invalidateInitialization()

    def __captureDevicesResponse(self):
        devices = VOIP.getVOIPManager().getCaptureDevices()
        while self.__captureDevicesCallbacks:
            self.__captureDevicesCallbacks.pop(0)(devices)

    def __onPlayerSpeaking(self, accountDBID, isSpeak):
        if self.isVOIPEnabled():
            g_messengerEvents.voip.onPlayerSpeaking(accountDBID, bool(isSpeak))

    def __onJoinedChannel(self, channel, isTestChannel, isRejoin):
        self.__stopMicrophoneCheck()
        if self.isVOIPEnabled():
            self.__isMediaEngineReady = False
            self.__warningShown = False

            def setMediaEngineReady():
                if self.__mediaEngineWarningTimer is None:
                    return
                else:
                    self.__mediaEngineWarningTimer = None
                    self.__isMediaEngineReady = True
                    if self.__warningShown:
                        self.__showVoipReadyMessage()
                    return

            self.__mediaEngineWarningTimer = BigWorld.callback(MEDIA_ENGINE_DELAY, setMediaEngineReady)
            keyCode = CommandMapping.g_instance.get('CMD_VOICECHAT_MUTE')
            if BigWorld.isKeyDown(keyCode):
                VOIP.getVOIPManager().setMicMute(False)
            if not isTestChannel:
                self.__startMicrophoneCheck()
            g_messengerEvents.voip.onChannelEntered(channel, isTestChannel, isRejoin)

    def __onLeftChannel(self, channel, wasTestChannel):
        self.__stopMicrophoneCheck()
        if self.isVOIPEnabled():
            self.__mediaEngineWarningTimer = None
            g_messengerEvents.voip.onChannelLeft(channel, wasTestChannel)
        return

    def __onToggleChannelEnabled(self, event):
        voipMgr = VOIP.getVOIPManager()
        isEnabled = not voipMgr.isCurrentChannelEnabled()
        voipMgr.enableCurrentChannel(isEnabled)
        self.__showMessage(isEnabled, event.ctx.get('arenaBonusType'))

    @classmethod
    def __showMessage(cls, enable, arenaBonusType):
        if arenaBonusType == ARENA_BONUS_TYPE.COMP7:
            cls.__showComp7Message(enable)
            return
        if arenaBonusType == ARENA_BONUS_TYPE.RANKED:
            cls.__showRankedMessage(enable)
            return
        if enable:
            msg = backport.text(R.strings.messenger.client.dynSquad.enableVOIP())
        else:
            customResource = R.strings.messenger.client.dyn(ARENA_BONUS_TYPE_IDS.get(arenaBonusType))
            if customResource.isValid():
                messageRId = customResource.disableVOIP()
            else:
                messageRId = R.strings.messenger.client.dynSquad.disableVOIP()
            msg = backport.text(messageRId, keyName=getReadableKey(CommandMapping.CMD_VOICECHAT_ENABLE))
        g_messengerEvents.onWarningReceived(ClientActionMessage(msg=msg, type_=ACTION_MESSAGE_TYPE.ERROR))

    @staticmethod
    def __showInitMessage():
        msg = backport.text(R.strings.messenger.voip.initInProgress())
        g_messengerEvents.onWarningReceived(ClientActionMessage(msg=msg, type_=ACTION_MESSAGE_TYPE.ERROR))

    @staticmethod
    def __showVoipReadyMessage():
        msg = backport.text(R.strings.messenger.voip.ready())
        g_messengerEvents.onRankedVOIPNotificationReceived(ClientActionMessage(msg=msg, type_=ACTION_MESSAGE_TYPE.PLAYER))

    @staticmethod
    def __showComp7Message(enable):
        if enable:
            msg = backport.text(R.strings.messenger.client.dynSquad.enableVOIP())
        else:
            msg = backport.text(R.strings.messenger.client.COMP7.disableVOIP(), keyName=getReadableKey(CommandMapping.CMD_VOICECHAT_ENABLE))
        g_messengerEvents.onComp7VOIPNotificationReceived(ClientActionMessage(msg=msg, type_=ACTION_MESSAGE_TYPE.PLAYER if enable else ACTION_MESSAGE_TYPE.WARNING))

    @staticmethod
    def __showRankedMessage(enable):
        if enable:
            msg = backport.text(R.strings.messenger.client.dynSquad.enableVOIP())
        else:
            msg = backport.text(R.strings.messenger.client.COMP7.disableVOIP(), keyName=getReadableKey(CommandMapping.CMD_VOICECHAT_ENABLE))
        g_messengerEvents.onRankedVOIPNotificationReceived(ClientActionMessage(msg=msg, type_=ACTION_MESSAGE_TYPE.PLAYER if enable else ACTION_MESSAGE_TYPE.WARNING))
