# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/notifications_utils.py
from __future__ import absolute_import
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from gui.impl.lobby.hangar.states import HangarState
from gui.prb_control.settings import FUNCTIONAL_FLAG
from gui.shared.event_dispatcher import showStylePreview, hideVehiclePreview, showHangar
from holiday_ops.gui.impl.lobby.states import HolidayOpsState
from holiday_ops.helpers.ho_navigation_helper import switchHolidayOpsView
from holiday_ops.preview import getVehicleCDForPreview

def createNavigationAction(objectName, executeBeforeSwitch=None):

    def switchTo():
        switchHolidayOpsView(objectName, instantly=True, executeBeforeSwitch=executeBeforeSwitch)

    return switchTo


def createStylePreviewAction(style):

    def showPreview():
        hideVehiclePreview(back=False)
        showStylePreview(getVehicleCDForPreview(style), style, descr=style.getDescription(), backCallback=showHangar)

    return showPreview


def isAcceptableState(prbEntity):
    lsm = getLobbyStateMachine()
    inHangar = lsm.getStateByCls(HangarState).isEntered()
    inHolidayOps = lsm.getStateByCls(HolidayOpsState).isEntered()
    isRandomPrbActive = bool(prbEntity.getModeFlags() & FUNCTIONAL_FLAG.RANDOM)
    return (inHangar or inHolidayOps) and isRandomPrbActive
