# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/lootbox_system/main_view.py
from __future__ import absolute_import
from frameworks.wulf import WindowFlags
from gui.impl.lobby.lootbox_system.base.main_view import MainViewPresenters as BaseMainViewPresenters, MainView as BaseMainView
from gui.impl.pub import WindowImpl

class MainViewPresenters(BaseMainViewPresenters):

    def _loadHome(self):
        from holiday_ops.gui.impl.lobby.lootbox_system.submodels.home import Home
        return Home(self._mainView.viewModel.home, self._mainView)

    def _loadSingleBoxRewards(self):
        from holiday_ops.gui.impl.lobby.lootbox_system.submodels.single_box_rewards import SingleBoxRewards
        return SingleBoxRewards(self._mainView.viewModel.singleBoxRewards, self._mainView)

    def _loadMultipleBoxesRewards(self):
        from holiday_ops.gui.impl.lobby.lootbox_system.submodels.multiple_boxes_rewards import MultipleBoxesRewards
        return MultipleBoxesRewards(self._mainView.viewModel.multipleBoxesRewards, self._mainView)


class MainView(BaseMainView):

    def _getPresentersMap(self):
        return MainViewPresenters(self)


class MainWindow(WindowImpl):

    def __init__(self, layer, ctx=None, *args, **kwargs):
        super(MainWindow, self).__init__(WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN, content=MainView(ctx, *args, **kwargs), layer=layer)
