# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/Scaleform/daapi/view/lobby/store/browser/states.py
from __future__ import absolute_import
import typing
from frameworks_common.state_machine import StateFlags
from frameworks_common.state_machine.transitions import TransitionType
from gui.impl import backport
from gui.impl.gen import R
from gui.lobby_state_machine.states import SFViewLobbyState, SubScopeSubLayerState, LobbyStateDescription, UntrackedState, LobbyStateFlags
from gui.Scaleform.framework.entities.View import ViewKey
from gui.Scaleform.daapi.settings.views import VIEW_ALIAS

def registerStates(machine):
    machine.addState(ShopState())


def registerTransitions(_):
    pass


@SubScopeSubLayerState.parentOf
class ShopState(SFViewLobbyState):
    STATE_ID = 'shop'
    VIEW_KEY = ViewKey(VIEW_ALIAS.LOBBY_STORE)

    def __init__(self, flags=StateFlags.UNDEFINED):
        super(ShopState, self).__init__(flags=flags)
        self.__cachedParams = {}

    def serializeParams(self):
        view = self.getMachine().getRelatedView(self)
        url = view.getBackUrl()
        if url:
            ctx = self.__cachedParams.get('ctx', {})
            ctx.update(url=url)
        return self.__cachedParams

    def registerTransitions(self):
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import VehiclePreviewState
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import HeroTankPreviewState
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import ConfigurableVehiclePreviewState
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import RentalVehiclePreviewState
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import TradeInVehiclePreviewState
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import MarathonVehiclePreviewState
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import OfferGiftVehiclePreviewState
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import StylePreviewState
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import StyleProgressionPreviewState
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import StyleBuyingPreviewState
        from gui.Scaleform.daapi.view.lobby.vehicle_preview.states import ShowcaseStyleBuyingPreviewState
        from gui.impl.lobby.battle_pass.states import BattlePassState, TankmenBattlePassState
        from gui.impl.lobby.lootbox_system.states import LootBoxMainState
        from gui.impl.lobby.lootbox_system.states import LootBoxInfoState
        from gui.impl.lobby.vehicle_hub.states import OverviewState
        lsm = self.getMachine()
        lsm.addNavigationTransitionFromParent(self)
        self.addNavigationTransition(self, transitionType=TransitionType.EXTERNAL)
        self.addNavigationTransition(lsm.getStateByCls(VehiclePreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(HeroTankPreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(ConfigurableVehiclePreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(RentalVehiclePreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(TradeInVehiclePreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(MarathonVehiclePreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(OfferGiftVehiclePreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(StylePreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(StyleProgressionPreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(StyleBuyingPreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(ShowcaseStyleBuyingPreviewState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(BattlePassState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(TankmenBattlePassState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(LootBoxMainState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(LootBoxInfoState), record=True)
        self.addNavigationTransition(lsm.getStateByCls(OverviewState), record=True)
        myDescendants = set(self.getRecursiveChildrenStates())
        for state in self.getParent().getRecursiveChildrenStates():
            if state in myDescendants or state == self or isinstance(state, UntrackedState):
                continue
            if not state.getChildrenStates() and not state.getFlags() & LobbyStateFlags.HANGAR:
                state.addNavigationTransition(self, record=True)

    def getNavigationDescription(self):
        return LobbyStateDescription(title=backport.text(R.strings.pages.titles.browser.shop()))

    def _onEntered(self, event):
        super(ShopState, self)._onEntered(event)
        self.__cachedParams = event.params
        browser = self.getMachine().getRelatedView(self).getBrowser()
        if browser:
            browser.navigate(event.params['ctx']['url'])

    def _onExited(self):
        super(ShopState, self)._onExited()
        self.__cachedParams = {}

    def _getViewLoadCtx(self, event):
        return {'ctx': event.params.get('ctx', {})}
