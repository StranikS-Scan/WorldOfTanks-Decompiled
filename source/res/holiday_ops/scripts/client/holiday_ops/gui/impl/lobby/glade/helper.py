# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/glade/helper.py
from __future__ import absolute_import
from gui.impl.gen import R
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.glade.ho_glade_view_model import AnimationLevelUpStates
from holiday_ops.gui.impl.lobby.glade.ho_glade_view import HOGladeView
from skeletons.gui.impl import IGuiLoader
_HO_MAIN_VIEW_RES_ID = R.views.holiday_ops.mono.holiday_ops.main()
_NON_ANIMATION_STATES = (AnimationLevelUpStates.IDLE, AnimationLevelUpStates.MAXLEVEL)

def isGladeLevelUpAnimationPlaying():
    uiLoader = dependency.instance(IGuiLoader)
    hoMainView = uiLoader.windowsManager.getViewByLayoutID(_HO_MAIN_VIEW_RES_ID)
    if hoMainView:
        presenter = hoMainView.currentPresenter
        if isinstance(presenter, HOGladeView):
            if presenter.viewModel.getAnimationLevelUpState() not in _NON_ANIMATION_STATES:
                return True
    return False
