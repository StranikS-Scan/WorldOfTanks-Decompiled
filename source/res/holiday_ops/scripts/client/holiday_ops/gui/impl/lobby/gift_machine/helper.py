# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gift_machine/helper.py
from __future__ import absolute_import
from gui.impl.gen import R
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.gift_machine.ho_gift_machine_view_model import MachineState
from holiday_ops.gui.impl.lobby.gift_machine.gift_machine_view import GiftMachineView
from helpers import dependency
from skeletons.gui.impl import IGuiLoader
_HO_MAIN_VIEW_RES_ID = R.views.holiday_ops.mono.holiday_ops.main()
_NON_ANIMATION_STATES = (MachineState.IDLE,
 MachineState.REWARD,
 MachineState.RAREREWARD,
 MachineState.SPECIALREWARD,
 MachineState.ERROR,
 MachineState.SPECIALREWARDPREVIEW,
 MachineState.BUYTOKENS)

def isGiftMachineAnimationPlaying():
    uiLoader = dependency.instance(IGuiLoader)
    hoMainView = uiLoader.windowsManager.getViewByLayoutID(_HO_MAIN_VIEW_RES_ID)
    if hoMainView:
        presenter = hoMainView.currentPresenter
        if isinstance(presenter, GiftMachineView):
            if presenter.viewModel.getMachineState() not in _NON_ANIMATION_STATES:
                return True
    return False
