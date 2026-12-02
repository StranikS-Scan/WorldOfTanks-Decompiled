# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/lobby/seniority_awards/seniority_awards_vehicles_view.py
from __future__ import absolute_import
import logging
import typing
import BigWorld
from BWUtil import AsyncReturn
from constants import ROLE_TYPE
from frameworks.wulf import ViewSettings, WindowLayer
from gui.Scaleform.Waiting import Waiting
from gui.Scaleform.daapi.view.lobby.store.browser.shop_helpers import getPlayerSeniorityAwardsUrl
from gui.Scaleform.genConsts.TOOLTIPS_CONSTANTS import TOOLTIPS_CONSTANTS
from gui.game_control.seniority_awards_controller import VehicleSelectionState, VehiclesForSelectionState, SELECT_REWARD_TIMEOUT
from gui.impl import backport
from gui.impl.auxiliary.rewards_helper import getRewardTooltipContent, getSeniorityAwardsVehicles
from gui.impl.backport import createTooltipData
from gui.impl.gen import R
from gui.impl.gen.view_models.views.lobby.seniority_awards.enums import ShopOnOpenState
from gui.impl.gen.view_models.views.lobby.seniority_awards.seniority_awards_tooltip_constants import SeniorityAwardsTooltipConstants
from gui.impl.gen.view_models.views.lobby.seniority_awards.seniority_awards_vehicle_model import SeniorityAwardsVehicleModel
from gui.impl.gen.view_models.views.lobby.seniority_awards.seniority_awards_vehicles_view_model import SeniorityAwardsVehiclesViewModel, ViewState
from gui.impl.lobby.common.vehicle_model_helpers import fillVehicleModel
from gui.impl.lobby.common.view_wrappers import createBackportTooltipDecorator
from gui.impl.lobby.platoon.platoon_helpers import removeNationFromTechName
from gui.impl.lobby.seniority_awards.seniority_awards_helper import getVehicleCD, showVehicleSelectionTimeoutError, showVehicleSelectionMultipleTokensError, getRewardCategoryForUI, isWelcomeScreenNeeded, markWelcomeScreenShown
from gui.impl.lobby.seniority_awards.seniority_awards_sounds import SENIORITY_REWARD_SOUND_SPACE
from gui.impl.lobby.seniority_awards.tooltip.seniority_awards_tooltip import SeniorityAwardsTooltip
from gui.impl.lobby.tooltips.vehicle_role_descr_view import VehicleRolesTooltipView
from gui.impl.pub import ViewImpl
from gui.impl.pub.lobby_window import LobbyNotificationWindow
from gui.shared import event_dispatcher
from gui.shared.event_dispatcher import showShop
from gui.shared.gui_items.Vehicle import Vehicle
from gui.shared.system_factory import collectSeniorityVehicleViewClass
from helpers import dependency
from skeletons.gui.game_control import ISeniorityAwardsController
from skeletons.gui.lobby_context import ILobbyContext
from skeletons.gui.server_events import IEventsCache
from skeletons.gui.shared import IItemsCache
from uilogging.seniority_awards.loggers import VehicleSelectionErrorNotificationsLogger
from wg_async import wg_async, wg_await, BrokenPromiseError, AsyncScope, AsyncEvent, TimeoutError
_logger = logging.getLogger(__name__)
_SENIORITY_VEHICLES_ORDER = ('germany:G205_Jagdpanzer_7_Pfanne',
 'uk:GB156_Black_Prince_II',
 'uk:GB146_Gabler_s_Destroyer',
 'germany:G170_PzKpfwIV_Ausf_F2',
 'ussr:R197_KV_1S_MZ',
 'germany:G158_VK2801_105_SPXXI',
 'usa:A134_M24E2_SuperChaffee',
 'usa:A130_Super_Hellcat',
 'ussr:R160_T_50_2')

@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def _vehiclesSortOrder(vehicleCD, itemsCache=None):
    vehicle = itemsCache.items.getItemByCD(vehicleCD)
    return _SENIORITY_VEHICLES_ORDER.index(vehicle.name) if vehicle and vehicle.name in _SENIORITY_VEHICLES_ORDER else len(_SENIORITY_VEHICLES_ORDER)


def _sortVehiclesDict(vehDictItem):
    return _vehiclesSortOrder(vehDictItem[1].intCD)


class SeniorityRewardVehiclesView(ViewImpl):
    _COMMON_SOUND_SPACE = SENIORITY_REWARD_SOUND_SPACE
    __itemsCache = dependency.descriptor(IItemsCache)
    __lobbyContext = dependency.descriptor(ILobbyContext)
    __seniorityAwardsCtrl = dependency.descriptor(ISeniorityAwardsController)
    __eventsCache = dependency.descriptor(IEventsCache)

    def __init__(self, contentResId, *args, **kwargs):
        settings = ViewSettings(layoutID=contentResId, model=SeniorityAwardsVehiclesViewModel(), args=args, kwargs=kwargs)
        super(SeniorityRewardVehiclesView, self).__init__(settings)
        self.__vehicles = []
        self.__selectedVehicleId = ''
        self.__state = None
        self._isInitialFlow = False
        self.__scope = AsyncScope()
        self.__vehicleSelectionQuestCompletedEvent = AsyncEvent(scope=self.__scope)
        self.__vehicleSelectionQuestId = ''
        return

    @property
    def viewModel(self):
        return self.getViewModel()

    @createBackportTooltipDecorator()
    def createToolTip(self, event):
        return super(SeniorityRewardVehiclesView, self).createToolTip(event)

    def getTooltipData(self, event):
        return self.__getBackportTooltipData(event)

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.lobby.ranked.tooltips.RankedBattlesRolesTooltipView():
            vehicleCD = getVehicleCD(event.getArgument('vehicleCD'))
            if vehicleCD:
                return VehicleRolesTooltipView(vehicleCD)
            _logger.warning('Parameter vehicleCD is missing')
        return SeniorityAwardsTooltip(str(self.viewModel.getCategory()), self.viewModel.getMaxCategory(), self.__seniorityAwardsCtrl.yearsInGame) if contentID == R.views.mono.seniority_awards.tooltips.seniority_tooltip() else getRewardTooltipContent(event, self.__getBackportTooltipData(event))

    @staticmethod
    def __getBackportTooltipData(event):
        tooltipId = event.getArgument('tooltipId')
        if tooltipId is None:
            return
        else:
            vehicleCD = getVehicleCD(event.getArgument('vehicleCD'))
            if vehicleCD is None:
                return
            return createTooltipData(isSpecial=True, specialAlias=TOOLTIPS_CONSTANTS.SENIORITY_AWARD_VEHICLE, specialArgs=(vehicleCD,
             100,
             None,
             None,
             None,
             None,
             None,
             False,
             True,
             True,
             False)) if tooltipId == SeniorityAwardsTooltipConstants.TOOLTIP_VEHICLE_REWARD else None

    def _onLoading(self, vehicles, category=None, isInitialFlow=False, *args, **kwargs):
        self._isInitialFlow = isInitialFlow
        super(SeniorityRewardVehiclesView, self)._onLoading(*args, **kwargs)
        if not self.__seniorityAwardsCtrl.isVehicleSelectionAvailable and not vehicles:
            _logger.error('Wrong data to show view')
            return
        else:
            showWelcomeScreen = isWelcomeScreenNeeded()
            with self.viewModel.transaction() as vm:
                if category is None:
                    category = getRewardCategoryForUI()
                vm.setCategory(category.lower())
                vm.setMaxCategory(self.__seniorityAwardsCtrl.maxCategory)
                vm.setYears(self.__seniorityAwardsCtrl.yearsInGame)
                vm.setIsInitialFlow(self._getIsInitialFlow())
                vm.setIsOtgRewardsAvailable(self._getIsOtgRewardsAvailable())
                vm.setShowWelcomeScreen(showWelcomeScreen)
                if self.__seniorityAwardsCtrl.isVehicleSelectionAvailable:
                    self.__state = ViewState.SELECTION
                    self.__setAvailableVehicles(vm)
                    vm.setAvailableRewardsCount(self.__seniorityAwardsCtrl.getVehiclesForSelectionCount)
                else:
                    self.__state = ViewState.VIEW_REWARD
                    self.__updateVehicles(vehicles)
                    self.__setRewards(vm)
                    self.__setCurrency(vm)
                vm.setViewState(self.__state)
            if showWelcomeScreen:
                markWelcomeScreenShown()
            return

    def _getIsInitialFlow(self):
        return self._isInitialFlow

    def _getIsOtgRewardsAvailable(self):
        return False

    def _getEvents(self):
        return ((self.viewModel.onMoreRewards, self.__handleOnMoreRewards),
         (self.viewModel.onGoToHangar, self.__handleShowHangar),
         (self.viewModel.onClose, self.__handleOnClose),
         (self.viewModel.onSelectVehicleReward, self.__handleOnSelectVehicleReward),
         (self.viewModel.onShopBtnClick, self.__onShopBtnClick),
         (self.__seniorityAwardsCtrl.onUpdated, self.__onSettingsChange),
         (self.__seniorityAwardsCtrl.onVehicleSelectionChanged, self.__onVehicleSelectionChanged),
         (self.__seniorityAwardsCtrl.onQuestsReceived, self.__onQuestsReceived))

    def _finalize(self):
        self.__vehicles = []
        self.__selectedVehicleId = ''
        self.__vehicleSelectionQuestCompletedEvent.clear()
        self.__scope.destroy()
        super(SeniorityRewardVehiclesView, self)._finalize()

    def __setAvailableVehicles(self, viewModel):
        vehiclesList = viewModel.getVehicles()
        vehiclesList.clear()
        availableVehicles = sorted(self.__seniorityAwardsCtrl.getAvailableVehicleSelectionRewards().items(), key=_sortVehiclesDict)
        for vehicleId, vehicle in availableVehicles:
            vehicleModel = SeniorityAwardsVehicleModel()
            fillVehicleModel(vehicleModel, vehicle)
            if vehicle.role == ROLE_TYPE.NOT_DEFINED:
                vehicleModel.setRoleKey('')
            vehName = removeNationFromTechName(vehicle.name)
            vehicleModel.setDescription(backport.text(R.strings.seniority_awards.vehicle.dyn(vehName)()))
            vehicleModel.setVehicleId(vehicleId)
            vehiclesList.addViewModel(vehicleModel)

        vehiclesList.invalidate()

    def __setRewards(self, viewModel):
        vehiclesList = viewModel.getVehicles()
        vehiclesList.clear()
        for vehicleCD in self.__vehicles:
            vehicleItem = self.__itemsCache.items.getItemByCD(vehicleCD)
            vehicleModel = SeniorityAwardsVehicleModel()
            fillVehicleModel(vehicleModel, vehicleItem)
            vehiclesList.addViewModel(vehicleModel)

        vehiclesList.invalidate()

    def __updateVehicles(self, vehicles):
        self.__vehicles = getSeniorityAwardsVehicles(vehicles, sortKey=_vehiclesSortOrder)

    def __handleOnMoreRewards(self):
        if self.__state in (ViewState.VIEW_REWARD, ViewState.VIEW_REWARD_AFTER_SELECTION):
            self.destroyWindow()
        else:
            _logger.error('MoreRewardsBtnClick was called with invalid state - %s', self.__state)

    def __handleShowHangar(self):
        if self.__state == ViewState.VIEW_REWARD_AFTER_SELECTION:
            if self.__vehicles:
                event_dispatcher.selectVehicleInHangar(self.__vehicles[0])
            else:
                _logger.error("Can't find vehicle to show")
            self.destroyWindow()
        else:
            _logger.error('ShowHangar was called with invalid state - %s', self.__state)

    def __handleOnClose(self):
        self.destroyWindow()

    @wg_async
    def __handleOnSelectVehicleReward(self, event):
        if self.__state == ViewState.SELECTION:
            self.__selectedVehicleId = event.get('selectedId', '')
            if not self.__selectedVehicleId:
                _logger.error("Invalid selected vehicleId: '%s'", self.__selectedVehicleId)
                self.destroyWindow()
                return
            self.__showWaiting()
            result = yield wg_await(self.__selectVehicleReward(self.__selectedVehicleId))
            if result == VehicleSelectionState.RECEIVED:
                self.__state = ViewState.VIEW_REWARD_AFTER_SELECTION
                vehicle = self.__seniorityAwardsCtrl.getVehicleSelectionQuestReward(self.__selectedVehicleId)
                if vehicle:
                    self.__vehicles = [vehicle.intCD]
                    self.__updateModelAfterSelection()
                else:
                    self.destroyWindow()
                    _logger.error('Cannot find recieved reward vehicle')
            elif result == VehicleSelectionState.SELECTION_FAILED:
                showVehicleSelectionTimeoutError()
                VehicleSelectionErrorNotificationsLogger().handleTimeoutError()
                self.destroyWindow()
            elif result == VehicleSelectionState.HAS_CLIENT_TOKENS:
                showVehicleSelectionMultipleTokensError()
                VehicleSelectionErrorNotificationsLogger().handleMultipleTokensError()
                self.destroyWindow()
            self.__hideWaiting()
        else:
            _logger.error("SelectVehicleRewardBtnClick was called with invalid state: '%s'", self.__state)

    @wg_async
    def __selectVehicleReward(self, vehicleRewardId):
        if self.__seniorityAwardsCtrl.isVehicleSelectionAvailable:
            self.__vehicleSelectionQuestId = vehicleRewardId
            token = self.__seniorityAwardsCtrl.claimVehicleRewardTokenPattern.format(id=vehicleRewardId)
            BigWorld.player().requestSingleToken(token)
            try:
                try:
                    yield wg_await(self.__vehicleSelectionQuestCompletedEvent.wait(), timeout=SELECT_REWARD_TIMEOUT)
                    result = VehicleSelectionState.RECEIVED
                except TimeoutError:
                    result = VehicleSelectionState.SELECTION_FAILED
                except BrokenPromiseError:
                    _logger.debug('%s has been destroyed before %s completed', self, self.__seniorityAwardsCtrl.vehicleSelectionQuestPattern.format(id=self.__vehicleSelectionQuestId))
                    result = VehicleSelectionState.SELECTION_FAILED

            finally:
                self.__vehicleSelectionQuestId = ''

        else:
            result = VehicleSelectionState.HAS_CLIENT_TOKENS
        raise AsyncReturn(result)

    @staticmethod
    def __showWaiting():
        Waiting.show('selectSeniorityAwards')

    @staticmethod
    def __hideWaiting():
        Waiting.hide('selectSeniorityAwards')

    def __updateModelAfterSelection(self):
        with self.getViewModel().transaction() as vm:
            self.__setCurrency(vm)
            self.__setRewards(vm)
            vm.setViewState(self.__state)

    def __setCurrency(self, viewModel):
        currencyCount = self.__seniorityAwardsCtrl.getSACoin()
        if currencyCount:
            viewModel.setSpecialCurrencyCount(currencyCount)
        viewModel.setShopOnOpenState(self.__getShopOnOpenState())

    def __getShopOnOpenState(self):
        if self.__needBlockShopTransition:
            return ShopOnOpenState.NOT_AVAILABLE
        return ShopOnOpenState.DISABLED if not self.__seniorityAwardsCtrl.isAvailable else ShopOnOpenState.AVAILABLE

    @property
    def __needBlockShopTransition(self):
        return not self.__seniorityAwardsCtrl.getSACoin()

    def __onShopBtnClick(self):
        if self.viewModel.getShopOnOpenState() == ShopOnOpenState.AVAILABLE:
            showShop(getPlayerSeniorityAwardsUrl())

    def __onSettingsChange(self):
        if self.__state == ViewState.SELECTION and (not self.__seniorityAwardsCtrl.isAvailable or not self.__seniorityAwardsCtrl.isVehicleSelectionAvailable):
            self.destroyWindow()
        with self.getViewModel().transaction() as vm:
            vm.setShopOnOpenState(self.__getShopOnOpenState())

    def __onVehicleSelectionChanged(self, state):
        if state == VehiclesForSelectionState.STATE_CHANGED:
            self.__onSettingsChange()
            return
        if state == VehiclesForSelectionState.VEHICLES_CHANGED:
            self.__onVehicleForSelectionChanged()
            return
        _logger.error('Vehicle selection state is undefined %s', state)

    def __onVehicleForSelectionChanged(self):
        if self.__state == ViewState.SELECTION:
            with self.viewModel.transaction() as vm:
                self.__setAvailableVehicles(vm)
                vm.setAvailableRewardsCount(self.__seniorityAwardsCtrl.getVehiclesForSelectionCount)

    def __onQuestsReceived(self, *_, **__):
        if self.__vehicleSelectionQuestId and not self.__vehicleSelectionQuestCompletedEvent.is_set() and self.__seniorityAwardsCtrl.isVehicleSelectionQuestCompleted(self.__vehicleSelectionQuestId):
            self.__vehicleSelectionQuestCompletedEvent.set()


class SeniorityRewardVehiclesWindow(LobbyNotificationWindow):

    def __init__(self, viewID=None, vehicles=None, category=None, isInitialFlow=False):
        viewCls = collectSeniorityVehicleViewClass() or SeniorityRewardVehiclesView
        super(SeniorityRewardVehiclesWindow, self).__init__(content=viewCls(viewID, vehicles=vehicles, category=category, isInitialFlow=isInitialFlow), layer=WindowLayer.TOP_WINDOW)
