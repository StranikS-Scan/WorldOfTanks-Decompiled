# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/lobby/user_missions/tooltips/seniority_awards_banner_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings, ViewFlags
from gui.impl.gen import R
from gui.impl.gen.view_models.views.lobby.seniority_awards.umg_banner_tooltip_model import UmgBannerTooltipModel
from gui.impl.pub import ViewImpl
from helpers import dependency
from skeletons.gui.game_control import ISeniorityAwardsController

class SeniorityAwardsBannerTooltip(ViewImpl):
    __seniorityCtrl = dependency.descriptor(ISeniorityAwardsController)

    def __init__(self, *_, **__):
        settings = ViewSettings(self._getView())
        settings.flags = ViewFlags.VIEW
        settings.model = self._getModel()
        super(SeniorityAwardsBannerTooltip, self).__init__(settings)

    def _getModel(self):
        return UmgBannerTooltipModel()

    def _getView(self):
        return R.views.mono.seniority_awards.tooltips.umg_tooltip()

    @property
    def viewModel(self):
        return super(SeniorityAwardsBannerTooltip, self).getViewModel()

    def _getEvents(self):
        return ((self.__seniorityCtrl.onEntryPointUpdated, self._update),)

    def _onLoading(self, *args, **kwargs):
        super(SeniorityAwardsBannerTooltip, self)._onLoading(*args, **kwargs)
        self._update()

    def _update(self, *_):
        with self.viewModel.transaction() as tx:
            tx.setIsActive(self.__seniorityCtrl.isEntryPointActive)
