# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/observers.py
from __future__ import absolute_import
import typing
import Event
from frameworks_common.state_machine import BaseStateObserver, visitor
from holiday_ops.gui.impl.lobby.states import HolidayOpsState, getMainMenuName
if typing.TYPE_CHECKING:
    from typing import Union
    from gui.lobby_state_machine.lobby_state_machine import LobbyStateMachine
    from frameworks_common.state_machine import StateEvent
    from holiday_ops.gui.impl.lobby.states import BaseState

class HolidayOpsObjectStateObserver(BaseStateObserver):

    def __init__(self):
        super(HolidayOpsObjectStateObserver, self).__init__()
        self.__eventManager = Event.EventManager()
        self.onObjectStateChanged = Event.Event(self.__eventManager)

    def clear(self):
        super(HolidayOpsObjectStateObserver, self).clear()
        if self.__eventManager is not None:
            self.__eventManager.clear()
            self.__eventManager = None
        return

    def isObservingState(self, state):
        lsm = state.getMachine()
        return visitor.isDescendantOf(state, lsm.getStateByCls(HolidayOpsState)) or state.getStateID() == HolidayOpsState.STATE_ID

    def onEnterState(self, state, event=None):
        if state.getStateID() == HolidayOpsState.STATE_ID:
            return
        self.onObjectStateChanged(state.getObject())

    def onExitState(self, state, event=None):
        if state.getStateID() == HolidayOpsState.STATE_ID:
            self.onObjectStateChanged(None)
        return


class HolidayOpsObserver(BaseStateObserver):

    def __init__(self):
        super(HolidayOpsObserver, self).__init__()
        self.__eventManager = Event.EventManager()
        self.onNavigationChanged = Event.Event(self.__eventManager)
        self.onExitView = Event.Event(self.__eventManager)

    def clear(self):
        super(HolidayOpsObserver, self).clear()
        if self.__eventManager is not None:
            self.__eventManager.clear()
            self.__eventManager = None
        return

    def isObservingState(self, state):
        lsm = state.getMachine()
        return state.getParent() == lsm.getStateByCls(HolidayOpsState)

    def onEnterState(self, state, event):
        menuName = getMainMenuName(state.getStateID())
        self.onNavigationChanged(menuName)

    def onExitState(self, state, event):
        exitMenuName = getMainMenuName(state.getStateID())
        self.onExitView(exitMenuName)
