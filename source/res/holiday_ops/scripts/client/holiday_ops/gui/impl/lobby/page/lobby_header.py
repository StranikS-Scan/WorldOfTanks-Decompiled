# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/page/lobby_header.py
from __future__ import absolute_import
import typing
from Event import Event
from constants import QUEUE_TYPE
from frameworks_common.state_machine import BaseStateObserver, visitor
from frameworks.wulf import WindowLayer
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from gui.impl.gen import R
from gui.impl.lobby.common.presenters.currnet_vehicles_filter_component import CurrentVehicleFilterComponent
from gui.impl.lobby.common.presenters.vehicles_info_presenter import VehiclesInfoPresenter
from gui.impl.lobby.page.fight_start import FightStartPresenter
from gui.impl.lobby.page.header_state_presenter import HeaderStatePresenter
from gui.impl.lobby.page.navigation_presenter import NavigationPresenter
from gui.impl.lobby.page.prebattle_presenter import PrebattlePresenter
from gui.impl.lobby.page.prem_shop_presenter import PremShopPresenter
from gui.impl.lobby.page.reserves_entry_point_presenter import ReservesEntryPointPresenter
from gui.impl.lobby.page.user_account_presenter import UserAccountPresenter
from gui.impl.lobby.page.wallet_presenter import WalletPresenter, GoldProvider, CreditsProvider, CrystalProvider, FreeXpProvider
from gui.impl.pub.view_component import ViewComponent
from gui.prb_control.entities.listener import IGlobalListener
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.lobby_header_model import LobbyHeaderModel
from holiday_ops.gui.impl.lobby.presenters.ho_balance_presenter import HOBalancePresenter
from holiday_ops.gui.impl.lobby.presenters.ho_economic_bonus_presenter import HOEconomicBonusPresenter
from holiday_ops.gui.impl.lobby.states import HolidayOpsState
from holiday_ops.skeletons.game_control import IHolidayOpsController
if typing.TYPE_CHECKING:
    from gui.lobby_state_machine.lobby_state_machine import LobbyStateMachine
    from frameworks_common.state_machine import StateEvent, State

@dependency.replace_none_kwargs(hoController=IHolidayOpsController)
def isHOLobbyHeaderEnabled(hoController=None):
    return True


class _HolidayOpsObserver(BaseStateObserver):

    def __init__(self):
        super(_HolidayOpsObserver, self).__init__()
        self.onNavigationChanged = Event()

    def clear(self):
        super(_HolidayOpsObserver, self).clear()
        self.onNavigationChanged.clear()

    def isObservingState(self, state):
        lsm = state.getMachine()
        return visitor.isDescendantOf(state, lsm.getStateByCls(HolidayOpsState))

    def onStateChanged(self, state, stateEntered, event=None):
        self.onNavigationChanged(stateEntered)
        super(_HolidayOpsObserver, self).onStateChanged(state, stateEntered, event)


class LobbyHeader(ViewComponent[LobbyHeaderModel], IGlobalListener):
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self):
        self._currentVehicleFilter = CurrentVehicleFilterComponent()
        super(LobbyHeader, self).__init__(R.views.holiday_ops.mono.holiday_ops.hangar.header(), LobbyHeaderModel)
        self.__holidayOpsObserver = _HolidayOpsObserver()
        self.__isMainViewOpened = False

    @property
    def viewModel(self):
        return super(LobbyHeader, self).getViewModel()

    @property
    def isEventEnabled(self):
        return self.__hoController.isEnabled()

    @property
    def isBonusPanelEnabled(self):
        return self.isEventEnabled and self.prbEntity.getQueueType() in [QUEUE_TYPE.RANDOMS, QUEUE_TYPE.WINBACK, QUEUE_TYPE.RANDOM_NP2]

    @property
    def isBalancePanelEnabled(self):
        return self.isEventEnabled and self.__isMainViewOpened

    def setOldStyleViewFlag(self, value):
        self.viewModel.setOldStyle(value)

    def onPrbEntitySwitched(self):
        super(LobbyHeader, self).onPrbEntitySwitched()
        self.__onHOStateChanged()

    def _onLoading(self, *args, **kwargs):
        self._currentVehicleFilter.initialize()
        lsm = getLobbyStateMachine()
        lsm.connect(self.__holidayOpsObserver)
        self.viewModel.setIsHOPanelVisible(self.isBalancePanelEnabled)
        self.startGlobalListening()
        super(LobbyHeader, self)._onLoading(*args, **kwargs)

    def _finalize(self):
        super(LobbyHeader, self)._finalize()
        self.stopGlobalListening()
        self._currentVehicleFilter.destroy()
        self._currentVehicleFilter = None
        lsm = getLobbyStateMachine()
        lsm.disconnect(self.__holidayOpsObserver)
        self.__holidayOpsObserver = None
        return

    def _onLoaded(self, *args, **kwargs):
        self.viewModel.setIsHOPanelVisible(self.isBalancePanelEnabled)
        self.viewModel.setIsHOEventEnabled(self.isBonusPanelEnabled)
        super(LobbyHeader, self)._onLoaded()

    def _getEvents(self):
        return ((self.__hoController.onStateChanged, self.__onHOStateChanged), (self.__holidayOpsObserver.onNavigationChanged, self.__onHONavigationChanged))

    def _getChildComponents(self):
        header = R.aliases.lobby_header.default
        holidayOps = R.aliases.holiday_ops.default
        return {header.FightStart(): FightStartPresenter,
         header.NavigationBar(): NavigationPresenter,
         header.Prebattle(): PrebattlePresenter,
         header.Wallet(): lambda : WalletPresenter((CrystalProvider(),
                           GoldProvider(),
                           CreditsProvider(),
                           FreeXpProvider())),
         header.UserAccount(): UserAccountPresenter,
         header.HeaderState(): HeaderStatePresenter,
         header.ReservesEntryPoint(): ReservesEntryPointPresenter,
         header.PremShop(): PremShopPresenter,
         header.CurrentVehicle(): lambda : VehiclesInfoPresenter(self._currentVehicleFilter),
         holidayOps.BalancePanel(): HOBalancePresenter,
         holidayOps.EconomicBonusPanel(): HOEconomicBonusPresenter}

    def _getPopOverLayer(self):
        return WindowLayer.VIEW

    def __onHOStateChanged(self):
        with self.viewModel.transaction() as model:
            model.setIsHOPanelVisible(self.isBalancePanelEnabled)
            model.setIsHOEventEnabled(self.isBonusPanelEnabled)

    def __onHONavigationChanged(self, isStateEntered):
        self.__isMainViewOpened = isStateEntered
        self.viewModel.setIsHOPanelVisible(self.isBalancePanelEnabled)
