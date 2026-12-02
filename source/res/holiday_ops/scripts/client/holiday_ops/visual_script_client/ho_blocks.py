# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/visual_script_client/ho_blocks.py
from __future__ import absolute_import
from visual_script import ASPECT
from visual_script.block import Block, Meta
from visual_script.misc import EDITOR_TYPE
from visual_script.slot_types import SLOT_TYPE
from visual_script.dependency import dependencyImporter
CGF, Physics, GenericComponents, navigation, hangar_camera_manager, dependency, game_control, commonConstants, wg_async, ClientUpdateManager, celebrity_quests_helpers, event_dispatcher, events, hoGuiShared, guiShared, guiSharedUtils, InputHandler, settings_constants, guiConstants, CurrentVehicle, camera_blocks, ho_loggers, gameControlSkeletons, wulf, app_loader = dependencyImporter('CGF', 'Physics', 'GenericComponents', 'holiday_ops.helpers.navigation', 'cgf_components.hangar_camera_manager', 'helpers.dependency', 'holiday_ops.skeletons.game_control', 'holiday_ops_common.ho_constants', 'wg_async', 'gui.ClientUpdateManager', 'holiday_ops.helpers.celebrity_quests_helpers', 'holiday_ops.gui.shared.event_dispatcher', 'holiday_ops.gui.shared.events', 'holiday_ops.gui.shared', 'gui.shared', 'skeletons.gui.shared.utils', 'gui.InputHandler', 'account_helpers.settings_core.settings_constants', 'holiday_ops.gui.ho_constants', 'CurrentVehicle', 'visual_script_client.camera_blocks', 'holiday_ops.ui_logging.loggers', 'skeletons.gui.game_control', 'frameworks.wulf', 'skeletons.gui.app_loader')

class NewYearMeta(Meta):

    @classmethod
    def blockColor(cls):
        pass

    @classmethod
    def blockCategory(cls):
        pass

    @classmethod
    def blockIcon(cls):
        pass

    @classmethod
    def blockAspects(cls):
        return [ASPECT.HANGAR]


class NavigateTo(Block, NewYearMeta):
    __friendsService = dependency.descriptor(game_control.IFriendServiceController)

    def __init__(self, *args, **kwargs):
        super(NavigateTo, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._customizationName = self._makeDataInputSlot('customizationName', SLOT_TYPE.STR)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        name = self._customizationName.getValue()
        countOfSacks = celebrity_quests_helpers.getTotalSacksCount()
        isSelfHangar = self.__friendsService.friendHangarSpaId is None
        if name == guiConstants.HOObjects.CHALLENGE:
            if not isSelfHangar:
                name = guiConstants.HOObjects.CELEBRITY
            elif countOfSacks > 0:
                name = guiConstants.HOObjects.SACK_OWNER
        event_dispatcher.showHolidayOpsMainView(objectName=name, doAutoRouting=True)
        self._out.call()
        return


class OnNavigation(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(OnNavigation, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')
        self._customizationName = self._makeDataOutputSlot('customizationName', SLOT_TYPE.STR, None)
        return

    def onStartScript(self):
        navigation.HolidayOpsNavigation.onVSEObjectChanged += self._onObjectStateChanged

    def onFinishScript(self):
        navigation.HolidayOpsNavigation.onVSEObjectChanged -= self._onObjectStateChanged

    def _onObjectStateChanged(self, objectName):
        self._customizationName.setValue(objectName if objectName is not None else '')
        self._out.call()
        return


class GetNavigation(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(GetNavigation, self).__init__(*args, **kwargs)
        self._customizationName = self._makeDataOutputSlot('customizationName', SLOT_TYPE.STR, self._execute)

    def _execute(self):
        objectName = navigation.HolidayOpsNavigation.getCurrentObject()
        self._customizationName.setValue(objectName if objectName is not None else '')
        return


class OnPreviewVehicleOrStyleSelected(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(OnPreviewVehicleOrStyleSelected, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')

    def onStartScript(self):
        CurrentVehicle.g_currentPreviewVehicle.onChanged += self.__onPreviewVehicleSelected

    def onFinishScript(self):
        CurrentVehicle.g_currentPreviewVehicle.onChanged -= self.__onPreviewVehicleSelected

    def __onPreviewVehicleSelected(self):
        self._out.call()


class OnVehicleChanged(Block, NewYearMeta):
    __hangarSpace = dependency.descriptor(guiSharedUtils.IHangarSpace)

    def __init__(self, *args, **kwargs):
        super(OnVehicleChanged, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')

    def onStartScript(self):
        self.__hangarSpace.onVehicleChanged += self.__onVehicleChanged

    def onFinishScript(self):
        self.__hangarSpace.onVehicleChanged -= self.__onVehicleChanged

    def __onVehicleChanged(self):
        self._out.call()


class IsPreviewVehicleOrStyleSelected(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(IsPreviewVehicleOrStyleSelected, self).__init__(*args, **kwargs)
        self._isSelected = self._makeDataOutputSlot('isSelected', SLOT_TYPE.BOOL, self._execute)

    def _execute(self):
        self._isSelected.setValue(CurrentVehicle.g_currentPreviewVehicle.item is not None)
        return


class OnFriendHangarSwitched(Block, NewYearMeta):
    __friendsService = dependency.descriptor(game_control.IFriendServiceController)

    def __init__(self, *args, **kwargs):
        super(OnFriendHangarSwitched, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')

    def onStartScript(self):
        self.__friendsService.onFriendHangarEnter += self._execute
        self.__friendsService.onFriendHangarExit += self._execute

    def onFinishScript(self):
        self.__friendsService.onFriendHangarEnter -= self._execute
        self.__friendsService.onFriendHangarExit -= self._execute

    def _execute(self, *_):
        self._out.call()


class OnGuestTokenReceived(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)
    __celebrityController = dependency.descriptor(game_control.ICelebrityController)
    __friendsService = dependency.descriptor(game_control.IFriendServiceController)

    def __init__(self, *args, **kwargs):
        super(OnGuestTokenReceived, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._initialize)
        self._out = self._makeEventOutputSlot('out')
        self._guestName = self._makeDataOutputSlot('guestName', SLOT_TYPE.STR, None)
        self._actionType = self._makeDataOutputSlot('actionType', SLOT_TYPE.STR, None)
        self._actionLevel = self._makeDataOutputSlot('actionLevel', SLOT_TYPE.INT, None)
        self._isReceived = self._makeDataOutputSlot('isReceived', SLOT_TYPE.BOOL, None)
        self._justBought = self._makeDataOutputSlot('justBought', SLOT_TYPE.BOOL, None)
        self._initialized = False
        return

    def onStartScript(self):
        self.__friendsService.onFriendHangarEnter += self._initialize
        self.__friendsService.onFriendHangarExit += self._initialize
        self.__celebrityController.onCelebActionTokenUpdated += self._handleTokenUpdate

    def onFinishScript(self):
        self.__friendsService.onFriendHangarEnter -= self._initialize
        self.__friendsService.onFriendHangarExit -= self._initialize
        self.__celebrityController.onCelebActionTokenUpdated -= self._handleTokenUpdate

    def _initialize(self, *_):
        self._initialized = False
        tokens = self.__celebrityController.getAllTokens()
        for token in tokens:
            self._exec(token)

        self._initialized = True

    def _handleTokenUpdate(self, token):
        self.__hoController.setHangToyEffectEnabled(True)
        self._exec(token)

    def _exec(self, token):
        guestName, actionType, level = guiConstants.parseCelebrityTokenActionType(token)
        self._guestName.setValue(guestName)
        self._actionType.setValue(actionType)
        self._actionLevel.setValue(level)
        self._isReceived.setValue(self.__hoController.isTokenReceived(token))
        self._justBought.setValue(self._initialized)
        self._out.call()


class OnResourcesUpdate(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(OnResourcesUpdate, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._initialize)
        self._out = self._makeEventOutputSlot('out')
        self._state = self._makeDataOutputSlot('state', SLOT_TYPE.STR, None)
        return

    def onStartScript(self):
        self.__hoController.resourceCollecting.onResources3DStateUpdate += self._handleUpdate

    def onFinishScript(self):
        self.__hoController.resourceCollecting.onResources3DStateUpdate -= self._handleUpdate

    def _initialize(self, *_):
        self._state.setValue(self.__hoController.resourceCollecting.getInitial3DState())
        self._out.call()

    def _handleUpdate(self, state):
        self._state.setValue(state)
        self._out.call()


class ShowCelebrityStory(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(ShowCelebrityStory, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._level = self._makeDataInputSlot('storyLevel', SLOT_TYPE.INT)
        self._justReceived = self._makeDataInputSlot('justReceived', SLOT_TYPE.BOOL)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        event_dispatcher.showCelebrityStories(self._level.getValue(), self._justReceived.getValue())
        self._out.call()


class OnCelebQuestReroll(Block, NewYearMeta):
    __celebrityController = dependency.descriptor(game_control.ICelebrityController)

    def __init__(self, *args, **kwargs):
        super(OnCelebQuestReroll, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')

    def onStartScript(self):
        self.__celebrityController.onCelebRerollTokenReceived.append(self._execute)

    def onFinishScript(self):
        self.__celebrityController.onCelebRerollTokenReceived.remove(self._execute)

    def _execute(self):
        self._out.call()


class IsGuestQuestsCompletedFully(Block, NewYearMeta):
    __celebrityController = dependency.descriptor(game_control.ICelebrityController)

    def __init__(self, *args, **kwargs):
        super(IsGuestQuestsCompletedFully, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._guestName = self._makeDataInputSlot('guestName', SLOT_TYPE.STR)
        self._questsCompleted = self._makeDataOutputSlot('completed', SLOT_TYPE.BOOL, None)
        self._out = self._makeEventOutputSlot('out')
        return

    def _execute(self):
        guestName = self._guestName.getValue()
        if guestName in guiConstants.GuestsQuestsTokens.GUESTS_ALL:
            completed = self.__celebrityController.isGuestQuestsCompletedFully([guestName])
            self._questsCompleted.setValue(completed)
            self._out.call()


class IsChallengeMainQuestsCompleted(Block, NewYearMeta):
    __celebritySceneController = dependency.descriptor(game_control.ICelebritySceneController)

    def __init__(self, *args, **kwargs):
        super(IsChallengeMainQuestsCompleted, self).__init__(*args, **kwargs)
        self._questsCompleted = self._makeDataOutputSlot('completed', SLOT_TYPE.BOOL, self._execute)

    def _execute(self):
        self._questsCompleted.setValue(self.__celebritySceneController.isCelebrityQuestsCompleted)


class IsChallengeUpdated(Block, NewYearMeta):
    __celebritySceneController = dependency.descriptor(game_control.ICelebritySceneController)

    def __init__(self, *args, **kwargs):
        super(IsChallengeUpdated, self).__init__(*args, **kwargs)
        self._updated = self._makeDataOutputSlot('updated', SLOT_TYPE.BOOL, self._execute)

    def _execute(self):
        self._updated.setValue(self.__celebritySceneController.hasNewCompletedQuests)


class OnChallengeUpdated(Block, NewYearMeta):
    __celebritySceneController = dependency.descriptor(game_control.ICelebritySceneController)

    def __init__(self, *args, **kwargs):
        super(OnChallengeUpdated, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')

    def onStartScript(self):
        self.__celebritySceneController.onQuestsUpdated += self._onQuestsUpdated

    def onFinishScript(self):
        self.__celebritySceneController.onQuestsUpdated -= self._onQuestsUpdated

    def _onQuestsUpdated(self, *args):
        if self.__celebritySceneController.hasNewCompletedQuests:
            self._out.call()


class OnGuestDoAction(Block, NewYearMeta):
    __celebrityController = dependency.descriptor(game_control.ICelebrityController)

    def __init__(self, *args, **kwargs):
        super(OnGuestDoAction, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')
        self._guestName = self._makeDataOutputSlot('guestName', SLOT_TYPE.STR, None)
        self._actionType = self._makeDataOutputSlot('actionType', SLOT_TYPE.STR, None)
        self._actionLevel = self._makeDataOutputSlot('actionLevel', SLOT_TYPE.INT, None)
        return

    def onStartScript(self):
        self.__celebrityController.onDoActionByCelebActionToken += self._exec

    def onFinishScript(self):
        self.__celebrityController.onDoActionByCelebActionToken -= self._exec

    def _exec(self, guestName, actionType, level):
        self._guestName.setValue(guestName)
        self._actionType.setValue(actionType)
        self._actionLevel.setValue(level)
        self._out.call()


class ShowPreviewUI(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(ShowPreviewUI, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._justReceived = self._makeDataInputSlot('justReceived', SLOT_TYPE.BOOL)
        self._previewType = self._makeDataInputSlot('previewType', SLOT_TYPE.STR)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        event_dispatcher.showCelebrityAnimationWindow(self._justReceived.getValue(), self._previewType.getValue())
        self._out.call()


class HidePreviewUI(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(HidePreviewUI, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        guiShared.g_eventBus.handleEvent(hoGuiShared.events.CelebrityAnimationEvent(eventType=hoGuiShared.events.CelebrityAnimationEvent.CLOSE_ANIMATION_VIEW), scope=guiShared.EVENT_BUS_SCOPE.DEFAULT)
        self._out.call()


class OnExitPreview(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(OnExitPreview, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')
        self._previewType = self._makeDataOutputSlot('previewType', SLOT_TYPE.STR, None)
        return

    def onStartScript(self):
        guiShared.g_eventBus.addListener(hoGuiShared.events.CelebrityAnimationEvent.ANIMATION_VIEW_CLOSED, self._execute, scope=guiShared.EVENT_BUS_SCOPE.DEFAULT)

    def onFinishScript(self):
        guiShared.g_eventBus.removeListener(hoGuiShared.events.CelebrityAnimationEvent.ANIMATION_VIEW_CLOSED, self._execute, scope=guiShared.EVENT_BUS_SCOPE.DEFAULT)

    def _execute(self, event):
        self._previewType.setValue(event.ctx['previewType'])
        self._out.call()


class OnCloseCelebrityStories(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(OnCloseCelebrityStories, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')

    def onStartScript(self):
        guiShared.g_eventBus.addListener(hoGuiShared.events.CelebrityStoriesEvent.STORIES_VIEW_CLOSED, self._execute, scope=guiShared.EVENT_BUS_SCOPE.DEFAULT)

    def onFinishScript(self):
        guiShared.g_eventBus.removeListener(hoGuiShared.events.CelebrityStoriesEvent.STORIES_VIEW_CLOSED, self._execute, scope=guiShared.EVENT_BUS_SCOPE.DEFAULT)

    def _execute(self, _):
        self._out.call()


class FadeIn(Block, NewYearMeta):
    __fadeManager = dependency.descriptor(gameControlSkeletons.IFadingController)

    def __init__(self, *args, **kwargs):
        super(FadeIn, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._out = self._makeEventOutputSlot('out')

    @wg_async.wg_async
    def _execute(self):
        yield self.__fadeManager.show(wulf.WindowLayer.MARKER)
        self._out.call()


class FadeOut(Block, NewYearMeta):
    __fadeManager = dependency.descriptor(gameControlSkeletons.IFadingController)

    def __init__(self, *args, **kwargs):
        super(FadeOut, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._out = self._makeEventOutputSlot('out')

    @wg_async.wg_async
    def _execute(self):
        yield self.__fadeManager.hide(wulf.WindowLayer.MARKER)
        self._out.call()


class GetCurrentObject(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(GetCurrentObject, self).__init__(*args, **kwargs)
        self._objectName = self._makeDataOutputSlot('objectName', SLOT_TYPE.STR, self._execute)

    def _execute(self):
        objectName = navigation.HolidayOpsNavigation.getCurrentObject()
        self._objectName.setValue(objectName if objectName is not None else '')
        return


class OnCustomizationObjectLevelUp(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(OnCustomizationObjectLevelUp, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')
        self._objectName = self._makeDataOutputSlot('objectName', SLOT_TYPE.STR, None)
        return

    def onStartScript(self):
        self.__hoController.onCustomizationObjectLevelUp += self._execute

    def onFinishScript(self):
        self.__hoController.onCustomizationObjectLevelUp -= self._execute

    def _execute(self):
        objectName = navigation.HolidayOpsNavigation.getCurrentObject()
        self._objectName.setValue(objectName if objectName is not None else '')
        self._out.call()
        return


class OnDogTokenReceived(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)
    __friendsService = dependency.descriptor(game_control.IFriendServiceController)

    def __init__(self, *args, **kwargs):
        super(OnDogTokenReceived, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._exec)
        self._out = self._makeEventOutputSlot('out')
        self._isReceived = self._makeDataOutputSlot('isReceived', SLOT_TYPE.BOOL, None)
        return

    def onStartScript(self):
        ClientUpdateManager.g_clientUpdateManager.addCallbacks({'tokens': self.__onTokensUpdate})
        self.__friendsService.onFriendHangarEnter += self._exec
        self.__friendsService.onFriendHangarExit += self._exec

    def onFinishScript(self):
        ClientUpdateManager.g_clientUpdateManager.removeObjectCallbacks(self)
        self.__friendsService.onFriendHangarEnter -= self._exec
        self.__friendsService.onFriendHangarExit -= self._exec

    def _exec(self, *_):
        isReceived = self.__hoController.isSackOwnerTokenReceived()
        self._isReceived.setValue(isReceived)
        self._out.call()

    def __onTokensUpdate(self, tokens):
        if guiConstants.GuestsQuestsTokens.TOKEN_SACK_OWNER in tokens and not self.__friendsService.isInFriendHangar:
            self._exec()


class GetDogTokenReceived(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(GetDogTokenReceived, self).__init__(*args, **kwargs)
        self._isReceived = self._makeDataOutputSlot('isReceived', SLOT_TYPE.BOOL, self._exec)

    def _exec(self, *_):
        isReceived = self.__hoController.isSackOwnerTokenReceived()
        self._isReceived.setValue(isReceived)


class OnSackOwnerTokenReceived(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)
    __friendsService = dependency.descriptor(game_control.IFriendServiceController)

    def __init__(self, *args, **kwargs):
        super(OnSackOwnerTokenReceived, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._exec)
        self._out = self._makeEventOutputSlot('out')
        self._isReceived = self._makeDataOutputSlot('isReceived', SLOT_TYPE.BOOL, None)
        return

    def onStartScript(self):
        ClientUpdateManager.g_clientUpdateManager.addCallbacks({'tokens': self.__onTokensUpdate})
        self.__friendsService.onFriendHangarEnter += self._exec
        self.__friendsService.onFriendHangarExit += self._exec

    def onFinishScript(self):
        ClientUpdateManager.g_clientUpdateManager.removeObjectCallbacks(self)
        self.__friendsService.onFriendHangarEnter -= self._exec
        self.__friendsService.onFriendHangarExit -= self._exec

    def _exec(self, *_):
        isReceived = self.__hoController.isSackOwnerTokenReceived()
        self._isReceived.setValue(isReceived)
        self._out.call()

    def __onTokensUpdate(self, tokens):
        if guiConstants.GuestsQuestsTokens.TOKEN_SACK_OWNER in tokens and not self.__friendsService.isInFriendHangar:
            self._exec()


class GetSackOwnerTokenReceived(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(GetSackOwnerTokenReceived, self).__init__(*args, **kwargs)
        self._isReceived = self._makeDataOutputSlot('isReceived', SLOT_TYPE.BOOL, self._exec)

    def _exec(self, *_):
        isReceived = self.__hoController.isSackOwnerTokenReceived()
        self._isReceived.setValue(isReceived)


_MEGA_DECORATION_TOKEN_BY_CAMERANAME = {guiConstants.MegaDecorationsObjects.FIR: commonConstants.HOFriendServiceDataTokens.HANGAR_DECORATION_FIR,
 guiConstants.MegaDecorationsObjects.FAIR: commonConstants.HOFriendServiceDataTokens.HANGAR_DECORATION_FAIR,
 guiConstants.MegaDecorationsObjects.INSTALLATION: commonConstants.HOFriendServiceDataTokens.HANGAR_DECORATION_INSTALLATION}

class OnMegaTokenReceived(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)
    __friendsService = dependency.descriptor(game_control.IFriendServiceController)
    __hangarSpace = dependency.descriptor(guiSharedUtils.IHangarSpace)

    def __init__(self, *args, **kwargs):
        super(OnMegaTokenReceived, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._init)
        self._out = self._makeEventOutputSlot('out')
        self._name = self._makeDataOutputSlot('name', SLOT_TYPE.STR, None)
        self._isReceived = self._makeDataOutputSlot('isReceived', SLOT_TYPE.BOOL, None)
        self._isInitialize = self._makeDataOutputSlot('isInitialize', SLOT_TYPE.BOOL, None)
        return

    def onStartScript(self):
        ClientUpdateManager.g_clientUpdateManager.addCallbacks({'tokens': self.__onTokensUpdate})
        self.__friendsService.onFriendHangarEnter += self._init
        self.__friendsService.onFriendHangarExit += self._init
        guiShared.g_eventBus.addListener(hoGuiShared.events.GladeVisibilityEvent.GLADE_FINALIZE, self.__finalizeGlade, guiShared.EVENT_BUS_SCOPE.LOBBY)

    def onFinishScript(self):
        ClientUpdateManager.g_clientUpdateManager.removeObjectCallbacks(self)
        self.__friendsService.onFriendHangarEnter -= self._init
        self.__friendsService.onFriendHangarExit -= self._init

    def _init(self, *_):
        self._isInitialize.setValue(True)
        for decoration in commonConstants.HOFriendServiceDataTokens.HANGAR_DECORATIONS:
            self.__execForToken(decoration)

        cameraManager = CGF.getSystem(self.__hangarSpace.spaceID, hangar_camera_manager.HangarCameraSystem)
        if cameraManager:
            cameraManager.onCameraSwitched += self._onCameraSwitched
        self._isInitialize.setValue(False)

    def _onCameraSwitched(self, cameraName):
        if cameraName in _MEGA_DECORATION_TOKEN_BY_CAMERANAME:
            thingName = _MEGA_DECORATION_TOKEN_BY_CAMERANAME[cameraName]
            self._isReceived.setValue(True)
            self._name.setValue(thingName.split(':')[-1])
            self._out.call()

    def __finalizeGlade(self, _):
        for decoration in commonConstants.HOFriendServiceDataTokens.HANGAR_DECORATIONS:
            self.__execForToken(decoration)

    def __onTokensUpdate(self, tokens):
        for megaToken in commonConstants.HOFriendServiceDataTokens.HANGAR_DECORATIONS:
            if megaToken in tokens and not self.__friendsService.isInFriendHangar:
                self.__hoController.setHangToyEffectEnabled(True)

    def __execForToken(self, token):
        isReceived = self.__hoController.isTokenReceived(token)
        self._isReceived.setValue(isReceived)
        self._name.setValue(token.split(':')[-1])
        self._out.call()


class GiftMachineButtonPress(Block, NewYearMeta):
    __giftMachineCtrl = dependency.descriptor(game_control.IGiftMachineController)

    def __init__(self, *args, **kwargs):
        super(GiftMachineButtonPress, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        self.__giftMachineCtrl.onRedButtonPress()
        self._out.call()


class OnGiftMachineRedButtonPressStateChange(Block, NewYearMeta):
    __giftMachineCtrl = dependency.descriptor(game_control.IGiftMachineController)

    def __init__(self, *args, **kwargs):
        super(OnGiftMachineRedButtonPressStateChange, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._exec)
        self._out = self._makeEventOutputSlot('out')
        self._canRedButtonPress = self._makeDataOutputSlot('canRedButtonPress', SLOT_TYPE.BOOL, None)
        return

    def onStartScript(self):
        self.__giftMachineCtrl.onRedButtonStateChanged += self.__onRedButtonStateChanged

    def onFinishScript(self):
        self.__giftMachineCtrl.onRedButtonStateChanged -= self.__onRedButtonStateChanged

    def _exec(self):
        self._canRedButtonPress.setValue(self.__giftMachineCtrl.canRedButtonPress)
        self._out.call()

    def __onRedButtonStateChanged(self):
        self._exec()


class NyCoinsCount(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(NyCoinsCount, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._exec)
        self._out = self._makeEventOutputSlot('out')
        self._coinsCount = self._makeDataOutputSlot('coinsCount', SLOT_TYPE.INT, None)
        return

    def _exec(self):
        self._coinsCount.setValue(self.__hoController.currencies.getCoinsCount())
        self._out.call()


class OnNyCoinsCountChange(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(OnNyCoinsCountChange, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._exec)
        self._out = self._makeEventOutputSlot('out')
        self._coinsCount = self._makeDataOutputSlot('coinsCount', SLOT_TYPE.INT, None)
        return

    def onStartScript(self):
        self.__hoController.currencies.onHOCoinsUpdate += self.__onHOCoinsUpdate

    def onFinishScript(self):
        self.__hoController.currencies.onHOCoinsUpdate -= self.__onHOCoinsUpdate

    def _exec(self):
        self._coinsCount.setValue(self.__hoController.currencies.getCoinsCount())
        self._out.call()

    def __onHOCoinsUpdate(self):
        self._exec()


class OnRewardAnimationChange(Block, NewYearMeta):
    __giftMachineCtrl = dependency.descriptor(game_control.IGiftMachineController)

    def __init__(self, *args, **kwargs):
        super(OnRewardAnimationChange, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._exec)
        self._out = self._makeEventOutputSlot('out')
        self._canSkipAnim = self._makeDataOutputSlot('played', SLOT_TYPE.BOOL, None)
        return

    def onStartScript(self):
        self.__giftMachineCtrl.onSkipAnimStateChanged += self.__onSkipAnimStateChanged

    def onFinishScript(self):
        self.__giftMachineCtrl.onSkipAnimStateChanged -= self.__onSkipAnimStateChanged

    def _exec(self):
        self._canSkipAnim.setValue(self.__giftMachineCtrl.canSkipAnim)
        self._out.call()

    def __onSkipAnimStateChanged(self):
        self._exec()


class SendObjectHoverEvent(Block, NewYearMeta):
    HOVER_IN = 'hoverIn'
    HOVER_OUT = 'hoverOut'

    def __init__(self, *args, **kwargs):
        super(SendObjectHoverEvent, self).__init__(*args, **kwargs)
        self._customizationName = self._makeDataInputSlot('customizationName', SLOT_TYPE.STR)
        self._eventName = eventName = self._makeDataInputSlot('eventName', SLOT_TYPE.STR, EDITOR_TYPE.ENUM_SELECTOR)
        eventName.setEditorData([self.HOVER_IN, self.HOVER_OUT])
        self._in = self._makeEventInputSlot('in', self._execute)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        guiShared.g_eventBus.handleEvent(hoGuiShared.events.ObjectHoverEvent(eventType=self._eventName.getValue(), ctx={'customizationObjectName': self._customizationName.getValue()}), scope=guiShared.EVENT_BUS_SCOPE.DEFAULT)
        self._out.call()


class OnBoughtToy(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(OnBoughtToy, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')

    def onStartScript(self):
        self.__hoController.onBoughtToy += self._execute

    def onFinishScript(self):
        self.__hoController.onBoughtToy -= self._execute

    def _execute(self):
        self._out.call()


class OnHangToy(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(OnHangToy, self).__init__(*args, **kwargs)
        self._slotID = self._makeDataOutputSlot('slotID', SLOT_TYPE.INT, None)
        self._toyID = self._makeDataOutputSlot('toyID', SLOT_TYPE.INT, None)
        self._out = self._makeEventOutputSlot('out')
        return

    def onStartScript(self):
        self.__hoController.onUpdateSlots += self._executeList
        guiShared.g_eventBus.addListener(hoGuiShared.events.SackOwnerEvent.START_PURCHASE, self.unsubscribeUpdateSlots, guiShared.EVENT_BUS_SCOPE.LOBBY)
        guiShared.g_eventBus.addListener(hoGuiShared.events.SackOwnerEvent.END_PURCHASE, self.subscribeUpdateSlots, guiShared.EVENT_BUS_SCOPE.LOBBY)

    def onFinishScript(self):
        self.__hoController.onUpdateSlots -= self._executeList
        guiShared.g_eventBus.removeListener(hoGuiShared.events.SackOwnerEvent.START_PURCHASE, self.unsubscribeUpdateSlots, guiShared.EVENT_BUS_SCOPE.LOBBY)
        guiShared.g_eventBus.removeListener(hoGuiShared.events.SackOwnerEvent.END_PURCHASE, self.subscribeUpdateSlots, guiShared.EVENT_BUS_SCOPE.LOBBY)

    def unsubscribeUpdateSlots(self, _):
        self.__hoController.onUpdateSlots -= self._executeList

    def subscribeUpdateSlots(self, _):
        self.__hoController.onUpdateSlots += self._executeList

    def _executeList(self, slotsInfoList):
        for slotId, toyId in slotsInfoList:
            self._execute(slotId, toyId)

    def _execute(self, slotID, toyID):
        self._slotID.setValue(slotID)
        self._toyID.setValue(toyID)
        self._out.call()


class GetSlotInfo(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(GetSlotInfo, self).__init__(*args, **kwargs)
        self._slotID = self._makeDataInputSlot('slotID', SLOT_TYPE.INT)
        self._hasInstalledToy = self._makeDataOutputSlot('hasInstalledToy', SLOT_TYPE.BOOL, self._execute)

    def _execute(self):
        toyID = self.__hoController.getInstalledToyInSlot(self._slotID.getValue())
        self._hasInstalledToy.setValue(toyID != commonConstants.INVALID_TOY_ID)


class IsTokenReceived(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(IsTokenReceived, self).__init__(*args, **kwargs)
        self._token = self._makeDataInputSlot('token', SLOT_TYPE.STR)
        self._isReceived = self._makeDataOutputSlot('isReceived', SLOT_TYPE.BOOL, self._execute)

    def _execute(self):
        self._isReceived.setValue(self.__hoController.isTokenReceived(self._token.getValue()))


class IsFriendHangar(Block, NewYearMeta):
    __friendsService = dependency.descriptor(game_control.IFriendServiceController)

    def __init__(self, *args, **kwargs):
        super(IsFriendHangar, self).__init__(*args, **kwargs)
        self._isFriendHangar = self._makeDataOutputSlot('isFriendHangar', SLOT_TYPE.BOOL, self._execute)

    def _execute(self):
        self._isFriendHangar.setValue(self.__friendsService.isInFriendHangar)


class CreateCollider(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(CreateCollider, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._gameObject = self._makeDataInputSlot('gameObject', SLOT_TYPE.GAME_OBJECT)
        self._resource = self._makeDataInputSlot('resource', SLOT_TYPE.STR)

    def _execute(self):
        if self._gameObject.hasValue() and not self._gameObject.getValue().findRead(Physics.CollidersComponent):
            go = self._gameObject.getValue()
            colliders = [Physics.MeshColliderDesc(self._resource.getValue(), 'default')]
            q = CGF.CommandQueue(go.spaceID)
            q.createComponent(go, Physics.CollidersComponent, colliders)


class GetAnimatorState(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(GetAnimatorState, self).__init__(*args, **kwargs)
        self._gameObject = self._makeDataInputSlot('gameObject', SLOT_TYPE.GAME_OBJECT)
        self._layer = self._makeDataInputSlot('layer', SLOT_TYPE.INT)
        self._state = self._makeDataOutputSlot('state', SLOT_TYPE.STR, self._execute)

    def _execute(self):
        if self._gameObject.hasValue():
            animatorComponent = self._gameObject.getValue().findRead(GenericComponents.AnimatorComponent)
            if animatorComponent:
                self._state.setValue(animatorComponent.getStateNodeName(self._layer.getValue()))


class SwitchEnvironmentState(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(SwitchEnvironmentState, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._out = self._makeEventOutputSlot('out')
        self.__uiLogger = ho_loggers.HOTowerLogger()

    def _execute(self):
        self.__uiLogger.logClick(self.__hoController.getEnvironmentState())
        self.__hoController.switchEnvironmentState()
        self._out.call()


class OnEnvironmentStateUpdated(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(OnEnvironmentStateUpdated, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')

    def onStartScript(self):
        self.__hoController.onEnvironmentStateUpdated += self._execute

    def onFinishScript(self):
        self.__hoController.onEnvironmentStateUpdated -= self._execute

    def _execute(self):
        self._out.call()


class GetEnvironmentState(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(GetEnvironmentState, self).__init__(*args, **kwargs)
        self._state = self._makeDataOutputSlot('state', SLOT_TYPE.STR, self._execute)

    def _execute(self):
        self._state.setValue(self.__hoController.getEnvironmentState())


class NYSwitchCamera(NewYearMeta, camera_blocks.SwitchCamera):

    def _execute(self):
        if navigation.HolidayOpsNavigation.getCurrentObject():
            super(NYSwitchCamera, self)._execute()
        else:
            self._out.call()


class HandleKeyEvent(Block, NewYearMeta):

    def __init__(self, *args, **kwargs):
        super(HandleKeyEvent, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')
        self._key = self._makeDataOutputSlot('key', SLOT_TYPE.INT, None)
        return

    def onStartScript(self):
        InputHandler.g_instance.onKeyDown += self._handleKeyEvent

    def onFinishScript(self):
        InputHandler.g_instance.onKeyDown -= self._handleKeyEvent

    def _handleKeyEvent(self, event):
        if event.isKeyDown():
            self._key.setValue(event.key)
            self._out.call()


class ShowSimpleTooltip(Block, NewYearMeta):
    __appLoader = dependency.descriptor(app_loader.IAppLoader)

    def __init__(self, *args, **kwargs):
        super(ShowSimpleTooltip, self).__init__(*args, **kwargs)
        self._show = self._makeEventInputSlot('show', self._onShowSimpleTooltip)
        self._hide = self._makeEventInputSlot('hide', self._onHideSimpleTooltip)
        self._tooltipHeader = self._makeDataInputSlot('header', SLOT_TYPE.STR)
        self._tooltipBody = self._makeDataInputSlot('body', SLOT_TYPE.STR)

    def _onShowSimpleTooltip(self):
        from gui.shared.utils.functions import makeTooltip
        from gui.impl import backport
        from gui.impl.gen import R
        path = R.strings.holiday_ops.sceneTooltip
        self.__appLoader.getApp().getToolTipMgr().onCreateComplexTooltip(makeTooltip(header=backport.text(path.dyn(self._tooltipHeader.getValue())()), body=backport.text(path.dyn(self._tooltipBody.getValue())())), 'INFO')

    def _onHideSimpleTooltip(self):
        self.__appLoader.getApp().getToolTipMgr().as_hideS()


class OnEventStateUpdate(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(OnEventStateUpdate, self).__init__(*args, **kwargs)
        self._out = self._makeEventOutputSlot('out')

    def onStartScript(self):
        self.__hoController.onStateChanged += self._exec

    def onFinishScript(self):
        self.__hoController.onStateChanged -= self._exec

    def _exec(self):
        self._out.call()


class IsEventSuspended(Block, NewYearMeta):
    __hoController = dependency.descriptor(game_control.IHolidayOpsController)

    def __init__(self, *args, **kwargs):
        super(IsEventSuspended, self).__init__(*args, **kwargs)
        self._isSuspended = self._makeDataOutputSlot('isSuspended', SLOT_TYPE.BOOL, self._execute)

    def _execute(self):
        self._isSuspended.setValue(self.__hoController.isSuspended())
