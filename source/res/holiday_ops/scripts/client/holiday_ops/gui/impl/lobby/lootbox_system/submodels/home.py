# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/lootbox_system/submodels/home.py
from __future__ import absolute_import
from gui.impl.lobby.lootbox_system.base.submodels.home import Home as BaseHome
from holiday_ops.gui.impl.lobby.lootbox_system.decorators import createHOTooltipContentDecorator
from holiday_ops.gui.impl.lobby.lootbox_system.statistics import Statistics

class Home(BaseHome):

    def __init__(self, viewModel, parentView):
        super(Home, self).__init__(viewModel, parentView)
        self._stats = Statistics()

    @createHOTooltipContentDecorator()
    def createToolTipContent(self, event, contentID):
        return super(Home, self).createToolTipContent(event, contentID)
