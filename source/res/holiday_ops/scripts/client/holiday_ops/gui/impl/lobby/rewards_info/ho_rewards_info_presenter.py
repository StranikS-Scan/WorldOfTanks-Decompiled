# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/rewards_info/ho_rewards_info_presenter.py
from __future__ import absolute_import
import typing
from frameworks.wulf.view.submodel_presenter import SubModelPresenter
from gui.impl import backport
from gui.impl.gen import R
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.rewards_info.ho_levels_rewards_model import HoLevelsRewardsModel
from holiday_ops.gui.impl.lobby.rewards_info.level_reward_presenter import LevelRewardPresenter
from holiday_ops.helpers.ho_level_helper import getLevelIndexes
from holiday_ops.skeletons.game_control import IHolidayOpsController
if typing.TYPE_CHECKING:
    from typing import List

class HORewardsInfoPresenter(SubModelPresenter):
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, viewModel, parentView):
        super(HORewardsInfoPresenter, self).__init__(viewModel, parentView)
        self.__levels = []

    @property
    def viewModel(self):
        return self.getViewModel()

    def createToolTip(self, event):
        if event.contentID == R.views.common.tooltip_window.backport_tooltip_content.BackportTooltipContent():
            toolTipData = None
            tooltipId = event.getArgument('tooltipId')
            idx = event.getArgument('idx')
            if idx is not None:
                toolTipData = self.__levels[int(idx)].createToolTipData(tooltipId)
            if not toolTipData:
                return
            window = backport.BackportTooltipWindow(toolTipData, self.parentView.getParentWindow(), event)
            window.load()
            return window
        else:
            return super(HORewardsInfoPresenter, self).createToolTip(event)

    def createToolTipContent(self, event, contentID):
        toolTipContent = None
        idx = event.getArgument('idx')
        if idx is not None:
            toolTipContent = self.__levels[int(idx)].createToolTipContent(event, contentID)
        return toolTipContent

    def initialize(self, *args, **kwargs):
        super(HORewardsInfoPresenter, self).initialize(*args, **kwargs)
        self.__createData()

    def finalize(self):
        while self.__levels:
            self.__levels.pop().clear()

        super(HORewardsInfoPresenter, self).finalize()

    def _getEvents(self):
        return ((self.__hoController.onDataUpdated, self.__onDataUpdated), (self.__hoController.onLevelsUpdated, self.__onLevelsUpdated))

    def __onDataUpdated(self, *_):
        self.__updateData()

    def __createData(self):
        for index, level in enumerate(getLevelIndexes()):
            self.__levels.append(LevelRewardPresenter(index, level))

        with self.viewModel.transaction() as tx:
            renderers = tx.rewardRenderers.getItems()
            renderers.clear()
            for levelPresenter in self.__levels:
                renderer = levelPresenter.getRenderer()
                renderers.addViewModel(renderer)

            renderers.invalidate()

    def __onLevelsUpdated(self):
        while self.__levels:
            self.__levels.pop().clear()

        self.__createData()

    def __updateData(self):
        with self.viewModel.transaction() as tx:
            renderers = tx.rewardRenderers.getItems()
            for idx, renderer in enumerate(renderers):
                self.__levels[idx].updateRenderer(renderer)
