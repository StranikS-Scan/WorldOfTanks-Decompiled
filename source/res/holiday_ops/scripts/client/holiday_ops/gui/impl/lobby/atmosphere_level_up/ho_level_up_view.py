# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/atmosphere_level_up/ho_level_up_view.py
from __future__ import absolute_import
import typing
from builtins import str
from future.utils import viewitems
import AnimationSequence
import BigWorld
import WebBrowser
from CurrentVehicle import g_currentVehicle
from frameworks.wulf import ViewSettings, WindowLayer, ViewStatus, WindowStatus
from gui.Scaleform.Waiting import Waiting
from gui.impl.gen.resources import R
from gui.impl.lobby.tooltips.additional_rewards_tooltip import AdditionalRewardsTooltip
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundsManager
from gui.impl.pub import ViewImpl
from gui.impl.pub.lobby_window import LobbyNotificationWindow
from gui.server_events.bonuses import getSplitBonusFunction, VehiclesBonus
from gui.shared import event_dispatcher
from gui.shared.view_helpers.blur_manager import CachedBlur
from helpers import dependency, uniprof, isPlayerAccount
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import ButtonActionType
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.atmosphere_level_up_model import AtmosphereLevelUpModel
from holiday_ops.gui.impl.lobby.action_helper import getButtonAction, ACTION_TO_STATES, getBonusesNames
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import packBonusModelAndTooltipData, getLevelUpBonusPacker, getHOLevelUpBonusSortOrder, getLevelUpHugeBonusPacker
from holiday_ops.gui.impl.lobby.tooltips.ny_gift_machine_token_tooltip import NyGiftMachineTokenTooltip
from holiday_ops.gui.impl.lobby.tooltips.guest_tooltip import GuestTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_marketplace_token_tooltip import NyMarketplaceTokenTooltip
from holiday_ops.helpers.gift_machine_helper import getCoinType
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator, getAdvancedBonusName
from holiday_ops.preview import getVehicleCDForPreview
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common.ho_constants import HOATMReward, CurrentHOConstants
from items.components.crew_books_constants import CREW_BOOK_RARITY
from messenger.proto.events import g_messengerEvents
from shared_utils import findFirst, first
from skeletons.gui.app_loader import IAppLoader
from skeletons.gui.impl import IGuiLoader, INotificationWindowController
from skeletons.gui.shared import IItemsCache
from skeletons.gui.shared.utils import IHangarSpace
if typing.TYPE_CHECKING:
    from frameworks.wulf import Array
    from gui.shared.missions.packers.bonus import BonusUIPacker
    from gui.server_events.bonuses import SimpleBonus
    from gui.Scaleform.lobby_entry import LobbyEntry
    from gui.impl.backport import TooltipData
_FIRST_LVL = 1
_MAX_HUGE_REWARDS = 4
_SHOW_HIDE_CONTAINERS = (WindowLayer.VIEW,)
_HIDE_DURATION = _SHOW_DURATION = 0.3
_HUGE_BONUSES = ('customizations_style_3d',
 'customizations_style',
 'attachment',
 HOATMReward.SACK_OWNER,
 'tmanToken',
 'vehicles',
 CREW_BOOK_RARITY.PERSONAL,
 CREW_BOOK_RARITY.UNIVERSAL)
_HIDDEN_BONUSES = (CurrentHOConstants.TOYS,)

def _customSplitBonuses(bonuses):
    split = []
    for bonus in bonuses:
        splitFunc = getSplitBonusFunction(bonus)
        if bonus.getName() == VehiclesBonus.VEHICLES_BONUS:
            split.extend(bonus.getVehiclesCrewBonuses())
            split.append(bonus)
        if splitFunc:
            split.extend(splitFunc(bonus))
        split.append(bonus)

    return split


def _splitHugeBonuses(bonuses):
    hugeBonuses = []
    otherBonuses = []
    for bonus in bonuses:
        bonusName = getAdvancedBonusName(bonus)
        if bonusName in _HUGE_BONUSES:
            hugeBonuses.append(bonus)
        otherBonuses.append(bonus)

    if hugeBonuses:
        hugeBonuses.sort(key=getHOLevelUpBonusSortOrder)
        if len(hugeBonuses) > _MAX_HUGE_REWARDS:
            otherBonuses.extend(hugeBonuses[_MAX_HUGE_REWARDS:])
            hugeBonuses = hugeBonuses[:_MAX_HUGE_REWARDS]
    else:
        otherBonuses.sort(key=getHOLevelUpBonusSortOrder)
        delimiter = _MAX_HUGE_REWARDS if len(otherBonuses) >= _MAX_HUGE_REWARDS else len(otherBonuses)
        hugeBonuses.extend(otherBonuses[:delimiter])
        otherBonuses = otherBonuses[delimiter:]
    return (hugeBonuses, otherBonuses)


def _filterBonuses(bonuses):
    return [ bonus for bonus in bonuses if bonus.getName() not in _HIDDEN_BONUSES ]


class HOAtmosphereLevelUpView(ViewImpl):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __itemsCache = dependency.descriptor(IItemsCache)
    __hangarSpace = dependency.descriptor(IHangarSpace)
    __gui = dependency.descriptor(IGuiLoader)
    __notificationMgr = dependency.descriptor(INotificationWindowController)
    __appLoader = dependency.instance(IAppLoader)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.atmosphere_level_up())
        settings.model = AtmosphereLevelUpModel()
        settings.args = args
        settings.kwargs = kwargs
        super(HOAtmosphereLevelUpView, self).__init__(settings)
        self._tooltips = {}
        self.__isFirstLevelUp = False
        self.__rewards = {}
        self.__currentLevel = 0
        self.__completedLevels = []
        self.__callbackId = None
        self.__vehicleBonus = None
        self.__isLockEnabled = False
        return

    @property
    def viewModel(self):
        return super(HOAtmosphereLevelUpView, self).getViewModel()

    def createToolTipContent(self, event, contentID):
        ctID = contentID
        if ctID == R.views.lobby.tooltips.AdditionalRewardsTooltip() and self.viewStatus == ViewStatus.LOADED:
            showCount = int(event.getArgument('showedCount'))
            bonuses = _customSplitBonuses(self.__rewards[self.__currentLevel])
            _, secondaryBonuses = _splitHugeBonuses(bonuses)
            bonuses = sorted(secondaryBonuses, key=getHOLevelUpBonusSortOrder)[showCount:]
            bonusPackers = getLevelUpBonusPacker()
            packedBonuses = []
            for bonus in bonuses:
                if bonus.isShowInGUI():
                    bonusList = bonusPackers.pack(bonus)
                    for item in bonusList:
                        packedBonuses.append(item)

            return AdditionalRewardsTooltip(packedBonuses)
        if ctID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_marketplace_token_tooltip():
            return NyMarketplaceTokenTooltip()
        if ctID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_guest_tooltip():
            guestType = str(event.getArgument('guestType'))
            return GuestTooltip(guestType)
        return NyGiftMachineTokenTooltip() if ctID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip() else super(HOAtmosphereLevelUpView, self).createToolTipContent(event, ctID)

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(HOAtmosphereLevelUpView, self).createToolTip(event)

    def appendRewards(self, *_, **kwargs):
        for level, rewards in viewitems(kwargs.get('levelRewards', {})):
            self.__rewards[level] = rewards
            self.__completedLevels.append(level)

        self.__completedLevels.sort()

    def setIsViewReadyAfterWheelFinish(self):
        if Waiting.isVisible():
            self.__callbackId = BigWorld.callback(0.1, self.setIsViewReadyAfterWheelFinish)
        else:
            self.__callbackId = None
            self.viewModel.setIsViewReady(True)
        return

    def _getEvents(self):
        events = super(HOAtmosphereLevelUpView, self)._getEvents()
        return events + ((self.viewModel.onClose, self.__onClose),
         (self.viewModel.onAction, self.__onAction),
         (self.viewModel.onGoToHangar, self.__onGoToHangar),
         (self.viewModel.onStylePreview, self.__onStylePreview),
         (self.__hoController.onStateChanged, self.__onEventStateChanged))

    def _onLoading(self, *_, **kwargs):
        super(HOAtmosphereLevelUpView, self)._onLoading()
        self.__changeLayersVisibility(True)
        self.__isFirstLevelUp = _FIRST_LVL in self.__rewards
        self.__completedLevels = kwargs.get('completedLevels', [])
        if self.__isFirstLevelUp:
            self.__saveVehicleData()
            self.__itemsCache.onSyncCompleted += self.__onSyncCompleted
            self.__hangarSpace.onSpaceCreate += self.__onSpaceCreated
            self.__checkViewReady()
        else:
            self.viewModel.setIsViewReady(True)
        self.__processNextReward()

    def __changeLayersVisibility(self, isHide):
        lobby = self.__appLoader.getDefLobbyApp()
        if lobby:
            if isHide:
                lobby.containerManager.hideContainers(_SHOW_HIDE_CONTAINERS, time=_HIDE_DURATION)
            else:
                lobby.containerManager.showContainers(_SHOW_HIDE_CONTAINERS, time=_SHOW_DURATION)
        self.__appLoader.getApp().graphicsOptimizationManager.switchOptimizationEnabled(not isHide)

    @uniprof.regionDecorator(label='holiday_ops.level_up_reward.open', scope='enter')
    def _initialize(self, *args, **kwargs):
        super(HOAtmosphereLevelUpView, self)._initialize(*args, **kwargs)
        self.__switchLockers(True)

    @uniprof.regionDecorator(label='holiday_ops.level_up_reward.open', scope='exit')
    def _finalize(self):
        self.__switchLockers(False)
        super(HOAtmosphereLevelUpView, self)._finalize()
        self.__changeLayersVisibility(False)
        self.__removeSyncHandler()
        self.__rewards = None
        if self.__callbackId is not None:
            BigWorld.cancelCallback(self.__callbackId)
        if self.__isFirstLevelUp and self.__itemsCache.items.getAccountDossier().getTotalStats().getBattlesCount() > 0:
            self.__processVehicleChange()
        return

    def __hasRewards(self):
        return bool(set(self.__completedLevels).intersection(set(self.__rewards)))

    def __processNextReward(self):
        if self.__completedLevels:
            self.__currentLevel = self.__completedLevels.pop(0)
            self.__setRewards()

    def __onClose(self):
        if self.__completedLevels:
            self.__processNextReward()
            return
        self.destroyWindow()

    def __onGoToHangar(self):
        if self.__completedLevels:
            self.__processNextReward()
            return
        event_dispatcher.showHangar()
        self.destroyWindow()

    def __onAction(self, args):
        action = args.get('actionType')
        if action is None:
            return
        else:
            actionType = ButtonActionType(action)
            state, _ = ACTION_TO_STATES.get(actionType)
            if state:
                state.goTo(instantly=True)
                self.destroyWindow()
            return

    def __onStylePreview(self, args):
        styleIntCD = int(args.get('intCD'))
        styleItem = self.__itemsCache.items.getItemByCD(styleIntCD)
        if styleItem is None:
            return
        else:
            event_dispatcher.showStylePreview(getVehicleCDForPreview(styleItem), styleItem, styleItem.getDescription(), showBackBtn=False, showCloseBtn=True, backCallback=event_dispatcher.showHangar)
            self.__onClose()
            return

    def __onEventStateChanged(self):
        if not self.__hoController.isEnabled():
            self.destroyWindow()

    def __setRewards(self):
        bonuses = self.__rewards[self.__currentLevel]
        bonuses = _filterBonuses(bonuses)
        bonuses = _customSplitBonuses(bonuses)
        hugeBonuses, otherBonuses = _splitHugeBonuses(bonuses)
        buttonAction = self.__getButtonAction(self.__currentLevel, bonuses)
        with self.getViewModel().transaction() as model:
            self._tooltips.clear()
            self.__fillRewardsList(rewardsList=model.hugeRewards.getItems(), bonuses=hugeBonuses, sortMethod=getHOLevelUpBonusSortOrder, packer=getLevelUpHugeBonusPacker())
            self.__fillRewardsList(rewardsList=model.rewards.getItems(), bonuses=otherBonuses, sortMethod=getHOLevelUpBonusSortOrder, packer=getLevelUpBonusPacker())
            model.setLevel(self.__currentLevel)
            model.setButtonAction(buttonAction)

    def __fillRewardsList(self, rewardsList, bonuses, sortMethod, packer):
        rewardsList.clear()
        bonuses.sort(key=sortMethod)
        packBonusModelAndTooltipData(bonuses, rewardsList, packer, self._tooltips)

    def __getButtonAction(self, level, bonuses):
        action = getButtonAction(level, bonuses)
        if action != ButtonActionType.UNDEFINED:
            return action
        bonusesNames = getBonusesNames(bonuses)
        bonusName, action = getCoinType(), ButtonActionType.TOGIFTMACHINE
        return action if bonusName in bonusesNames else ButtonActionType.UNDEFINED

    def __saveVehicleData(self):
        vehicleBonus = findFirst(lambda bonus: bonus.getName() == 'vehicles', self.__rewards[_FIRST_LVL])
        if vehicleBonus is not None:
            self.__vehicleBonus = vehicleBonus
        return

    def __processVehicleChange(self):
        if not isPlayerAccount():
            return
        else:
            if self.__vehicleBonus is not None:
                vehicle, _ = first(self.__vehicleBonus.getVehicles(), (None, None))
                if vehicle is not None:
                    g_currentVehicle.selectVehicle(vehicle.invID)
            return

    def __removeSyncHandler(self):
        self.__itemsCache.onSyncCompleted -= self.__onSyncCompleted
        self.__hangarSpace.onSpaceCreate -= self.__onSpaceCreated

    def __onSpaceCreated(self):
        self.__checkViewReady()

    def __onSyncCompleted(self, _, diff):
        self.__checkViewReady()

    def __checkViewReady(self):
        if self.__itemsCache.isSynced() and self.__hangarSpace.spaceInited:
            self.__removeSyncHandler()
            self.setIsViewReadyAfterWheelFinish()

    def __switchLockers(self, enable):
        if self.__isLockEnabled == enable:
            return
        self.__isLockEnabled = enable
        if enable:
            g_messengerEvents.onLockPopUpMessages(key=self.__class__.__name__, lockHigh=True)
        else:
            g_messengerEvents.onUnlockPopUpMessages(key=self.__class__.__name__)
        HolidayOpsSoundsManager.setOverlayState(enable)


class HOLevelUpWindow(LobbyNotificationWindow):
    __slots__ = ('__worldOn', '__blur')

    def __init__(self, *args, **kwargs):
        super(HOLevelUpWindow, self).__init__(content=HOAtmosphereLevelUpView(*args, **kwargs), layer=WindowLayer.OVERLAY)
        self.__worldOn = False
        self.onStatusChanged += self.__onStatusChanged
        self.__blur = None
        return

    @staticmethod
    def isParamsEqual(*args, **kwargs):
        return True

    def _initialize(self):
        super(HOLevelUpWindow, self)._initialize()
        self.__blur = CachedBlur(enabled=True, ownLayer=self.layer - 1)

    def _finalize(self):
        self.onStatusChanged -= self.__onStatusChanged
        if self.__worldOn and dependency.instance(IHangarSpace).spaceInited:
            AnimationSequence.setEnableAnimationSequenceUpdate(True)
            WebBrowser.pauseExternalCache(False)
        if self.__blur is not None:
            self.__blur.fini()
        super(HOLevelUpWindow, self)._finalize()
        return

    def __onStatusChanged(self, newState):
        if newState == WindowStatus.LOADED:
            self.__worldOn = dependency.instance(IHangarSpace).spaceInited and BigWorld.worldDrawEnabled()
            if self.__worldOn:
                AnimationSequence.setEnableAnimationSequenceUpdate(False)
                WebBrowser.pauseExternalCache(True)
