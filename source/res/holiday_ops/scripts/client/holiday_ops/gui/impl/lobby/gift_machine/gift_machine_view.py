# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gift_machine/gift_machine_view.py
from __future__ import absolute_import
import logging
from contextlib import contextmanager
import typing
from BWUtil import AsyncReturn
from account_helpers.AccountSettings import HolidayOps
from builtins import str, object
from future.utils import viewitems, listvalues
import BigWorld
import CGF
import Event
from CurrentVehicle import g_currentPreviewVehicle
from adisp import adisp_process
from cgf_components.hangar_camera_manager import HangarCameraSystem, CameraMode
from constants import PREBATTLE_TYPE
from frameworks_common.state_machine import BaseStateObserver, visitor
from frameworks.wulf import WindowFlags, WindowLayer
from gui import SystemMessages
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from gui.SystemMessages import SM_TYPE
from gui.impl import backport
from gui.impl.gen import R
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundsManager, HolidayOpsSoundEvents
from gui.impl.pub import WindowImpl
from gui.impl.wrappers.function_helpers import replaceNoneKwargsModel
from gui.prb_control import prbDispatcherProperty, prb_getters
from gui.shared.event_dispatcher import selectVehicleInHangar, hideSquadWindow, showHangar
from helpers import dependency
from holiday_ops.gui.ho_constants import HOObjects, HOWidgetTopMenu, SyncDataKeys, GuestsQuestsTokens, RESOURCES_ORDER
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resource_model import HoResourceModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.gift_machine.ho_gift_machine_view_model import HoGiftMachineViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.gift_machine.ho_gift_machine_view_model import MachineState
from holiday_ops.gui.impl.lobby.gift_machine import getRentDaysLeftByExpiryTime, getVehicleRewardSpecialArg
from holiday_ops.gui.impl.lobby.gift_machine.ho_gift_machine_display_view import HOGiftMachineDisplayView
from holiday_ops.gui.impl.lobby.gift_machine.ny_gift_machine_bonuses_helper import getFormattedGiftBonuses
from holiday_ops.gui.impl.lobby.ho_selectable_logic_presenter import HOSelectableLogicPresenter
from holiday_ops.gui.impl.lobby.scene_rotatable_view import SceneRotatableView
from holiday_ops.gui.impl.lobby.states import HolidayOpsState, getMainMenuName, AssignmentsState, GladeTownState
from holiday_ops.gui.impl.lobby.tooltips.ny_gift_machine_token_tooltip import NyGiftMachineTokenTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_market_lack_the_res_tooltip import NyMarketLackTheResTooltip
from holiday_ops.gui.impl.lobby.tooltips.resource_tooltip import ResourceTooltip
from holiday_ops.gui.shared.event_dispatcher import showGiftMachineTokenPurchaseDialog
from holiday_ops.helpers.gift_machine_helper import getCoinPrice
from holiday_ops.helpers.navigation import HolidayOpsNavigation
from holiday_ops.helpers.holiday_ops_helper import getHolidayOpsSetting, setHolidayOpsSetting
from holiday_ops.processor import ApplyHOCoinProcessor
from holiday_ops.skeletons.game_control import IHolidayOpsController, ICelebrityController, IGiftMachineController, ICelebritySceneController
from holiday_ops_common.ho_constants import HOCurrency
from shared_utils import first
from skeletons.gui.game_control import IWalletController
from skeletons.gui.shared import IItemsCache
from skeletons.gui.shared.utils import IHangarSpace
from wg_async import AsyncScope, AsyncEvent, wg_async, BrokenPromiseError, wg_await
if typing.TYPE_CHECKING:
    from typing import Dict
    from gui.lobby_state_machine.lobby_state_machine import LobbyStateMachine
_logger = logging.getLogger(__name__)

class GiftMachineCamera(object):
    GIFT_MACHINE_CLOSE = 'GiftMachineClose'
    GIFT_MACHINE_VEH_PREVIEW = 'GiftMachineVehiclePreview'


_ACTIVATE_SELECTABLE_LOGIC_STATES = (MachineState.IDLE,
 MachineState.BUYTOKENS,
 MachineState.REWARDPREQUEL,
 MachineState.SPECIALREWARDPREQUEL,
 MachineState.REWARD,
 MachineState.SPECIALREWARD,
 MachineState.RAREREWARDPREQUEL,
 MachineState.RAREREWARD,
 MachineState.ERROR)
_ANIMATION_END_STATE_TRANSITION = {MachineState.SPECIALREWARDPREQUEL: MachineState.SPECIALREWARDPREVIEW,
 MachineState.REWARDPREQUEL: MachineState.REWARD,
 MachineState.SKIPSPECIALREWARDPREQUEL: MachineState.SPECIALREWARDPREVIEW,
 MachineState.SKIPREWARDPREQUEL: MachineState.REWARD,
 MachineState.RAREREWARDPREQUEL: MachineState.RAREREWARD,
 MachineState.SKIPRAREREWARDPREQUEL: MachineState.RAREREWARD}
_ANIMATION_SKIP_STATE_TRANSITION = {MachineState.SPECIALREWARDPREQUEL: MachineState.SKIPSPECIALREWARDPREQUEL,
 MachineState.REWARDPREQUEL: MachineState.SKIPREWARDPREQUEL,
 MachineState.RAREREWARDPREQUEL: MachineState.SKIPRAREREWARDPREQUEL}
_CAM_OBJECT_BY_VIEW_STATE = {MachineState.IDLE: HOObjects.GIFT_MACHINE,
 MachineState.REWARD: GiftMachineCamera.GIFT_MACHINE_CLOSE,
 MachineState.REWARDPREQUEL: GiftMachineCamera.GIFT_MACHINE_CLOSE,
 MachineState.SPECIALREWARD: GiftMachineCamera.GIFT_MACHINE_CLOSE,
 MachineState.SPECIALREWARDPREQUEL: GiftMachineCamera.GIFT_MACHINE_CLOSE,
 MachineState.RAREREWARDPREQUEL: GiftMachineCamera.GIFT_MACHINE_CLOSE,
 MachineState.RAREREWARD: GiftMachineCamera.GIFT_MACHINE_CLOSE,
 MachineState.ERROR: GiftMachineCamera.GIFT_MACHINE_CLOSE,
 MachineState.BUYTOKENS: HOObjects.GIFT_MACHINE_SIDE}
_ALLOW_CAM_OBJECTS = listvalues(_CAM_OBJECT_BY_VIEW_STATE) + list(CameraMode.ALL)
_VIEW_STATE_BY_CAM_OBJECT = {v:k for k, v in viewitems(_CAM_OBJECT_BY_VIEW_STATE)}
_TRANSITION_HOLD_TIME = 15
_RARE_ITEMS_REWARDS = [[38649], [39417], [40185]]
_TEXTURE_PATH = 'content/Hangars/hangar_NewYear/Environment/h41_NY27_Terminal/h41_NY27_Terminal_Screen_AM.dds'

def isRareReward(reward):
    if reward:
        bonusName = reward.get('bonusName', '')
        if bonusName == 'equipCoin':
            return True
        if bonusName == 'items' and reward.get('specialArgs') in _RARE_ITEMS_REWARDS:
            return True
    return False


def isRewardVehicle(reward):
    return reward and reward.get('bonusName', '') == 'vehicles'


class _MenuStatesObserver(BaseStateObserver):

    def __init__(self):
        super(_MenuStatesObserver, self).__init__()
        self.onSwitchView = Event.Event()

    def clear(self):
        super(_MenuStatesObserver, self).clear()
        self.onSwitchView.clear()

    def isObservingState(self, state):
        lsm = state.getMachine()
        return visitor.isDescendantOf(state, lsm.getStateByCls(HolidayOpsState))

    def onEnterState(self, state, event):
        lsm = state.getMachine()
        name = getMainMenuName(state.getStateID())
        if state.getParent() == lsm.getStateByCls(HolidayOpsState):
            self.onSwitchView(name)


class GiftMachineCameraHelper(object):
    __hangarSpace = dependency.descriptor(IHangarSpace)

    def __init__(self):
        super(GiftMachineCameraHelper, self).__init__()
        self.__scope = AsyncScope()
        self.__event = AsyncEvent(scope=self.__scope)
        self.__cameraManager = None
        self.__inited = False
        return

    @contextmanager
    def start(self):
        self.__initialize()
        yield self
        self.__finalize()

    def destroy(self):
        self.__finalize()
        if self.__isVehicleSwitched():
            self.__selectPreviewVehicle()

    def forceRelease(self):
        self._releaseAsync(False)

    def getCurrentCamObjectName(self):
        if self.__cameraManager is None:
            self.__cameraManager = CGF.getSystem(self.__hangarSpace.spaceID, HangarCameraSystem)
        return self.__cameraManager.getCurrentCameraName() if self.__cameraManager is not None else None

    @wg_async
    def wait(self, state, reward):
        self.__applyState(state, reward)
        try:
            yield wg_await(self.__event.wait())
        except BrokenPromiseError:
            _logger.debug('%s has been destroyed without user decision', self)

        raise AsyncReturn(self.__result)

    def _releaseAsync(self, result):
        self.__result = result
        self.__event.set()

    def __initialize(self):
        self.__cameraManager = CGF.getSystem(self.__hangarSpace.spaceID, HangarCameraSystem)
        self.__cameraManager.onCameraSwitched += self.__onCameraSwitched
        self.__hangarSpace.onVehicleChanged += self.__onVehicleChanged
        self.__hangarSpace.onSpaceDestroy += self.__onSpaceDestroy
        self.__event.clear()
        self.__inited = True

    def __finalize(self):
        if not self.__inited:
            return
        else:
            if self.__cameraManager:
                self.__cameraManager.onCameraSwitched -= self.__onCameraSwitched
                self.__cameraManager = None
            self.__hangarSpace.onVehicleChanged -= self.__onVehicleChanged
            self.__hangarSpace.onSpaceDestroy -= self.__onSpaceDestroy
            self.__inited = False
            return

    def __onSpaceDestroy(self, inited):
        if inited:
            self.__finalize()

    def __applyState(self, state, reward):
        if state == MachineState.SPECIALREWARDPREVIEW:
            vehIntCD = getVehicleRewardSpecialArg(reward, 0)
            if vehIntCD:
                self.__selectPreviewVehicle(vehIntCD)
            else:
                self._releaseAsync(False)
        else:
            self.__switchCamByState(state)

    def __switchCamByState(self, state):
        if HolidayOpsNavigation.getNavigationState().isCloseMainViewInProcess:
            return
        if HolidayOpsNavigation.getCurrentObject() not in (HOObjects.GIFT_MACHINE, HOObjects.GIFT_MACHINE_SIDE):
            return
        if state == MachineState.SPECIALREWARDPREVIEW:
            self.__cameraManager.switchToTank(False)
            return
        camObj = _CAM_OBJECT_BY_VIEW_STATE.get(state)
        if camObj:
            self.__cameraManager.switchByCameraName(camObj, False)
        else:
            self._releaseAsync(True)

    def __onCameraSwitched(self, camName):
        if camName not in _ALLOW_CAM_OBJECTS:
            return
        self.__processAfterCamSwitched(camName)

    def __processAfterCamSwitched(self, camName):
        if self.__isVehicleSwitched() and camName not in CameraMode.ALL:
            self.__selectPreviewVehicle()
        self._releaseAsync(True)

    @staticmethod
    def __selectPreviewVehicle(vehIntCD=None):
        g_currentPreviewVehicle.selectVehicle(vehIntCD, None, None, showWaitingBg=False)
        return

    @staticmethod
    def __isVehicleSwitched():
        return bool(g_currentPreviewVehicle.item)

    def __onVehicleChanged(self):
        if self.__isVehicleSwitched():
            self.__switchCamByState(MachineState.SPECIALREWARDPREVIEW)
        else:
            self._releaseAsync(True)


class GiftMachineView(SceneRotatableView, HOSelectableLogicPresenter):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __giftMachineCtrl = dependency.descriptor(IGiftMachineController)
    __celebrityController = dependency.descriptor(ICelebrityController)
    __celebritySceneController = dependency.descriptor(ICelebritySceneController)
    __wallet = dependency.descriptor(IWalletController)
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, model, parent, *args, **kwargs):
        super(GiftMachineView, self).__init__(model, parentView=parent)
        self.__cameraHelper = None
        self.__displayView = None
        self.__storedReward = None
        self.__isCameraHelperActive = False
        self.__redButtonPressCallbackID = None
        self.__returnToIdleCallbackID = None
        self.__onCoinsUpdateCallbackID = None
        self.__buttonPressCount = 0
        self.__isButtonBlocked = False
        self.__stateObserver = _MenuStatesObserver()
        self.__menuName = None
        return

    @property
    def viewModel(self):
        return self.getViewModel()

    @prbDispatcherProperty
    def prbDispatcher(self):
        pass

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip():
            return NyGiftMachineTokenTooltip()
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_market_lack_the_res_tooltip():
            return NyMarketLackTheResTooltip(str(event.getArgument('resourceType')), int(event.getArgument('price')))
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_tooltip():
            resourceType = event.getArgument('type')
            return ResourceTooltip(resourceType)
        return super(GiftMachineView, self).createToolTipContent(event, contentID)

    def initialize(self, *args, **kwargs):
        super(GiftMachineView, self).initialize(*args, **kwargs)
        self.isMoveSpaceEnable(False)
        self.__onSwitchActive(False)
        self.__cameraHelper = GiftMachineCameraHelper()
        lsm = getLobbyStateMachine()
        lsm.connect(self.__stateObserver)
        self.__createDisplayView()
        coinPrice = getCoinPrice()
        with self.viewModel.transaction() as model:
            tokenPrice = model.getTokenPrice()
            if tokenPrice:
                tokenPrice.clear()
            for currency in HOCurrency.ALL:
                resourceModel = HoResourceModel()
                resourceModel.setType(currency)
                resourceModel.setValue(coinPrice)
                tokenPrice.addViewModel(resourceModel)

            tokenPrice.invalidate()
            self.__onHOCoinsUpdate(model=model)
            self.__updateResources(model=model)
            self.__updateWalletStatus(model=model)
            self.__updateConditions(model=model)
            self.__setStartState(model=model)
            model.setIsInSquad(self.__isInSquad())

    def finalize(self):
        lsm = getLobbyStateMachine()
        lsm.disconnect(self.__stateObserver)
        self.__onRewardAnimationEnd()
        self.__clearRedButtonCallback()
        self.__clearReturnToIdleCallback()
        self.__clearOnCoinsUpdateCallback()
        if self.__displayView:
            self.__displayView.viewModel.onRewardAnimationEnd -= self.__onRewardAnimationEnd
            self.__displayView.destroyWindow()
            self.__displayView = None
        if self.__cameraHelper:
            self.__cameraHelper.destroy()
            self.__cameraHelper = None
        self.__storedReward = None
        self.__buttonPressCount = 0
        self.__menuName = None
        self.__giftMachineCtrl.updateGiftMachineBusyStatus(False)
        super(GiftMachineView, self).finalize()
        return

    def _getEvents(self):
        events = super(GiftMachineView, self)._getEvents()
        unitMgr = prb_getters.getClientUnitMgr()
        if unitMgr:
            events += ((unitMgr.onUnitJoined, self.__onUnitStatusUpdated), (unitMgr.onUnitLeft, self.__onUnitStatusUpdated))
        return events + ((self.viewModel.onGoToBuyTokens, self.__onGoToBuyTokens),
         (self.viewModel.onGoToIdle, self.__onGoToIdle),
         (self.viewModel.onBuyTokens, self.__onBuyTokens),
         (self.viewModel.onSkipAnimation, self.__onSkipAnimation),
         (self.viewModel.onBackFromVehiclePreview, self.__onBackFromVehiclePreview),
         (self.viewModel.onGoToHangar, self.__onGoToHangar),
         (self.viewModel.onGoToChallengeGuest, self.__onGoToChallengeGuest),
         (self.viewModel.onGoToVillage, self.__onGoToVillage),
         (self.viewModel.onHintClose, self.__onHintClose),
         (self.__hoController.onDataUpdated, self.__onNyDataUpdate),
         (self.__hoController.currencies.onBalanceUpdated, self.__onBalanceUpdated),
         (self.__hoController.currencies.onHOCoinsUpdate, self.__onHOCoinsUpdate),
         (self.__giftMachineCtrl.onRedButtonPress, self.__onRedButtonPress),
         (self.__giftMachineCtrl.onGoToBuyTokens, self.__onGoToBuyTokens),
         (self.__celebrityController.onCelebCompletedTokensUpdated, self.__onCompletedTokensChanged),
         (self.__celebritySceneController.onQuestsUpdated, self.__onChallengeQuestsUpdated),
         (self.__wallet.onWalletStatusChanged, self.__onWalletStatusChanged),
         (self.__stateObserver.onSwitchView, self.__onUpdateView),
         (self.__giftMachineCtrl.onLootListInfoWindowStateChanged, self.__onBlockButtonStateChanged))

    def __onUnitStatusUpdated(self, *_):
        self.viewModel.setIsInSquad(self.__isInSquad())

    def __onUpdateView(self, menuName):
        self.__menuName = menuName
        if menuName != HOWidgetTopMenu.GIFT_MACHINE:
            return
        currentObject = HolidayOpsNavigation.getCurrentObject()
        if currentObject == HOObjects.GIFT_MACHINE:
            newState = _VIEW_STATE_BY_CAM_OBJECT.get(currentObject, HOObjects.GIFT_MACHINE)
            self.__changeState(newState)

    def __onNyDataUpdate(self, diff, _):
        if SyncDataKeys.LEVEL in diff:
            self.__onCompletedTokensChanged()

    def __onCompletedTokensChanged(self):
        self.__updateConditions()

    def __onChallengeQuestsUpdated(self):
        self.__updateConditions()

    @replaceNoneKwargsModel
    def __updateConditions(self, model=None):
        model.setIsMaxAtmosphereLevel(self.__hoController.isMaxAtmosphereLevel())
        model.setIsGuestQuestsCompleted(self.__celebrityController.isGuestQuestsCompletedFully((GuestsQuestsTokens.GUEST_A,)))

    @replaceNoneKwargsModel
    def __updateResources(self, model=None):
        resources = model.getResources()
        resources.clear()
        for resource in RESOURCES_ORDER:
            amount = self.__hoController.currencies.getResourceBalance(resource.value)
            resourceModel = HoResourceModel()
            resourceModel.setType(resource.value)
            resourceModel.setValue(amount)
            resources.addViewModel(resourceModel)

        resources.invalidate()

    def __onBalanceUpdated(self):
        self.__updateResources()

    @replaceNoneKwargsModel
    def __onHOCoinsUpdate(self, model=None):
        self.__onCoinsUpdateCallbackID = None
        count = self.__hoController.currencies.getCoinsCount()
        model.setTokenCount(count)
        if self.__isCameraHelperActive or self.__displayView is None:
            return
        else:
            self.__displayView.updateTokens(count)
            return

    @replaceNoneKwargsModel
    def __preUpdateState(self, state, model=None):
        model.setMachineState(state)

    @replaceNoneKwargsModel
    def __updateState(self, state, model=None):
        if self.__displayView is None:
            return
        else:
            self.__displayView.updateState(state)
            model.setMachineState(state)
            if getHolidayOpsSetting(HolidayOps.HO_GIFT_MACHINE_HINT_VISIBLE) and self.__buttonPressCount > 1:
                self.viewModel.setIsNeededShowHint(True)
            isInVehiclePreview = state == MachineState.SPECIALREWARDPREVIEW
            self.isMoveSpaceEnable(isInVehiclePreview)
            self._updateSelectVehicleEntity(isInVehiclePreview)
            self.__giftMachineCtrl.setMachineState(state)
            if state == MachineState.BUYTOKENS and self.__giftMachineCtrl.isBuyingCoinsAvailable:
                setHolidayOpsSetting(HolidayOps.HO_GIFT_MACHINE_BUY_TOKEN_VISITED, True)
            if state in _ACTIVATE_SELECTABLE_LOGIC_STATES:
                self._activateSelectableLogic()
            HolidayOpsSoundsManager.setGiftMachineState(state is MachineState.BUYTOKENS)
            return

    def __onRedButtonPress(self):
        if self.__isButtonBlocked:
            return
        elif self.__redButtonPressCallbackID is not None:
            return
        else:
            self.viewModel.setIsWaitRequest(True)
            self.__redButtonPressCallbackID = BigWorld.callback(0.2, self.__redButtonPress)
            return

    def __onBlockButtonStateChanged(self, state):
        self.__isButtonBlocked = state

    def __clearRedButtonCallback(self):
        if self.__redButtonPressCallbackID is not None:
            BigWorld.cancelCallback(self.__redButtonPressCallbackID)
            self.__redButtonPressCallbackID = None
        return

    def __clearReturnToIdleCallback(self):
        if self.__returnToIdleCallbackID is not None:
            BigWorld.cancelCallback(self.__returnToIdleCallbackID)
            self.__returnToIdleCallbackID = None
        return

    def __clearOnCoinsUpdateCallback(self):
        if self.__onCoinsUpdateCallbackID is not None:
            BigWorld.cancelCallback(self.__onCoinsUpdateCallbackID)
            self.__onCoinsUpdateCallbackID = None
        return

    def __redButtonPress(self):
        self.__clearRedButtonCallback()
        self.__clearReturnToIdleCallback()
        if self.__menuName != HOWidgetTopMenu.GIFT_MACHINE:
            return
        if self.__giftMachineCtrl.canApplyCoin:
            self.__tryApplyCoin()
            if getHolidayOpsSetting(HolidayOps.HO_GIFT_MACHINE_HINT_VISIBLE):
                self.__buttonPressCount += 1
        elif self.__giftMachineCtrl.canRedButtonPress:
            self.__skipAnim()
        self.viewModel.setIsWaitRequest(False)

    def __returnToIdle(self):
        self.__clearReturnToIdleCallback()
        if HolidayOpsNavigation.getNavigationState().isCloseMainViewInProcess:
            return
        self.__onGoToIdle()

    def __skipAnim(self):
        toState = _ANIMATION_SKIP_STATE_TRANSITION.get(self.__giftMachineCtrl.machineState)
        if toState:
            self.__changeState(toState)

    def __updateRequestState(self, isInRequest):
        self.viewModel.setIsInRequest(isInRequest)
        self.__giftMachineCtrl.setInRequestState(isInRequest)

    @adisp_process
    def __tryApplyCoin(self):
        coins = self.__hoController.currencies.getCoins()
        self.__updateRequestState(True)
        result = yield ApplyHOCoinProcessor(coins).request()
        self.__updateRequestState(False)
        if result:
            if result.userMsg:
                SystemMessages.pushI18nMessage(result.userMsg, type=result.sysMsgType)
            rewards = None
            if result.success:
                rewardsList = result.auxData.get('bonus')
                if rewardsList:
                    rewards = rewardsList[0]
                else:
                    SystemMessages.pushMessage(backport.text(R.strings.system_messages.holidayOps.coin23.apply.server_error()), type=SM_TYPE.Error)
                    return
            self.__onCoinApplied(result.success, rewards)
            HolidayOpsSoundsManager.setGiftMachineAnimState(True)
        return

    def __onCoinApplied(self, success, rewards):
        hideSquadWindow()
        reward = None
        state = MachineState.ERROR
        if success and rewards:
            bonuses = getFormattedGiftBonuses(rewards)
            if bonuses:
                reward = first(bonuses)
                if isRewardVehicle(reward):
                    state = MachineState.SPECIALREWARDPREQUEL
                elif isRareReward(reward):
                    state = MachineState.RAREREWARDPREQUEL
                else:
                    state = MachineState.REWARDPREQUEL
        self.__changeState(state, reward)
        return

    @wg_async
    def __changeState(self, state, reward=None):
        if self.__giftMachineCtrl.isGiftMachineBusy:
            return
        self.__clearReturnToIdleCallback()
        self.__onSwitchActive(True)
        self.__preUpdateState(state)
        with self.__cameraHelper.start() as cameraHelper:
            self.__isCameraHelperActive = True
            result = yield wg_await(cameraHelper.wait(state, reward))
        self.__isCameraHelperActive = False
        if result is False:
            state = MachineState.ERROR
        self.__fillRewardModel(state, reward)
        self.__updateState(state)
        self.__onCoinsUpdateCallbackID = BigWorld.callback(0.1, self.__onHOCoinsUpdate)
        self.__onSwitchActive(False)

    def __onSwitchActive(self, isInSwitching):
        self.__giftMachineCtrl.updateGiftMachineBusyStatus(isInSwitching)
        self.viewModel.setIsCameraSwitching(isInSwitching)
        if isInSwitching:
            self._deactivateSelectableLogic()
            self.isMoveSpaceEnable(False)

    def __onGoToBuyTokens(self):
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.GIFT_MACHINE_SWITCH)
        self.__changeState(MachineState.BUYTOKENS)
        self.__buttonPressCount = 0
        self.viewModel.setIsNeededShowHint(False)

    def __onGoToIdle(self):
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.GIFT_MACHINE_SWITCH)
        self.__changeState(MachineState.IDLE)
        self.__buttonPressCount = 0
        self.viewModel.setIsNeededShowHint(False)

    def __onBackFromVehiclePreview(self):
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.GIFT_MACHINE_DEFAULT_TRANSITION)
        self.__changeState(MachineState.SPECIALREWARD)

    def __isInSquad(self):
        return self.prbDispatcher.getFunctionalState().isInUnit(PREBATTLE_TYPE.SQUAD) if self.prbDispatcher is not None else False

    def __onGoToHangar(self, args):
        if not self.__isInSquad():
            vehIntCD = int(args.get('vehIntCD', 0))
            veh = self.__itemsCache.items.getItemByCD(vehIntCD)
            if not veh.isInInventory:
                return
            selectVehicleInHangar(vehIntCD, loadHangar=False)
        showHangar()

    def __onRewardAnimationEnd(self):
        toState = _ANIMATION_END_STATE_TRANSITION.get(self.__giftMachineCtrl.machineState)
        if toState and self.__storedReward:
            self.__changeState(toState, self.__storedReward)
            self.__storedReward = None
            self.__returnToIdleCallbackID = BigWorld.callback(_TRANSITION_HOLD_TIME, self.__returnToIdle)
        HolidayOpsSoundsManager.setGiftMachineAnimState(False)
        return

    def __fillRewardModel(self, state, reward):
        if reward is None:
            return
        else:
            if state in (MachineState.REWARDPREQUEL, MachineState.SPECIALREWARDPREQUEL, MachineState.RAREREWARDPREQUEL):
                isVehicleReward = isRewardVehicle(reward)
                if self.__displayView:
                    self.__displayView.fillReward(isVehicleReward, reward)
                if isVehicleReward:
                    self.__fillVehiclePreview(reward)
                self.__storedReward = reward
            return

    def __fillVehiclePreview(self, reward):
        vehIntCD = getVehicleRewardSpecialArg(reward, 0)
        vehicle = self.__itemsCache.items.getItemByCD(vehIntCD)
        with self.viewModel.transaction() as model:
            rewardModel = model.vehiclePreview
            rewardModel.setRentDays(getRentDaysLeftByExpiryTime(getVehicleRewardSpecialArg(reward, 2, 0)))
            rewardModel.setRentBattles(getVehicleRewardSpecialArg(reward, 3, 0))
            rewardModel.setVehIntCD(vehIntCD)
            vehicleInfo = rewardModel.vehicleInfo
            vehicleInfo.setVehicleName(vehicle.userName)
            vehicleInfo.setVehicleType(vehicle.type)
            vehicleInfo.setVehicleLvl(vehicle.level)
            vehicleInfo.setIsElite(vehicle.isElite)

    @staticmethod
    def __onBuyTokens(args):
        resource = str(args.get('resource', HOCurrency.CRYSTAL))
        amount = int(args.get('amount', 0))
        if amount > 0 and resource in HOCurrency.ALL:
            showGiftMachineTokenPurchaseDialog(resource, amount)

    def __onSkipAnimation(self):
        HolidayOpsSoundsManager.playEvent(HolidayOpsSoundEvents.GIFT_MACHINE_DEFAULT_TRANSITION)
        self.__onRedButtonPress()

    def __onGoToChallengeGuest(self):
        AssignmentsState.goTo(instantly=True)

    def __onGoToVillage(self):
        GladeTownState.goTo(instantly=True)

    def __onHintClose(self):
        setHolidayOpsSetting(HolidayOps.HO_GIFT_MACHINE_HINT_VISIBLE, False)
        self.viewModel.setIsNeededShowHint(False)

    def __createDisplayView(self):
        if self.__displayView is None:
            self.__displayView = HOGiftMachineDisplayView()
            window = WindowImpl(WindowFlags.SURFACE, content=self.__displayView, layer=WindowLayer.VIEW, name=_TEXTURE_PATH)
            window.load()
            self.__onHOCoinsUpdate()
            self.__displayView.viewModel.onRewardAnimationEnd += self.__onRewardAnimationEnd
        return

    def __setStartState(self, model=None):
        curObj = HolidayOpsNavigation.getCurrentObject()
        if curObj == HOObjects.GIFT_MACHINE_SIDE:
            self.__updateState(MachineState.BUYTOKENS, model=model)
        else:
            self.__changeState(MachineState.IDLE)

    def __onWalletStatusChanged(self, *_):
        self.__updateWalletStatus()

    @replaceNoneKwargsModel
    def __updateWalletStatus(self, model=None):
        model.setIsWalletAvailable(self.__wallet.isAvailable)
