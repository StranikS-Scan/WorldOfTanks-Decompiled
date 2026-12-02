# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/sack_owner_decoration_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import time_utils
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_sack_owner_decoration_tooltip_model import HoSackOwnerDecorationTooltipModel
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig, getHOSackOwnerConfig
from holiday_ops.toy_info import CurrentToyInfo

class SackOwnerDecorationTooltip(ViewImpl):
    __slots__ = ('__toyID', '__state')

    def __init__(self, toyID, state, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_sack_owner_decoration_tooltip())
        settings.model = HoSackOwnerDecorationTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        self.__toyID = int(toyID)
        self.__state = state
        super(SackOwnerDecorationTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(SackOwnerDecorationTooltip, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        toy = CurrentToyInfo(self.__toyID)
        timeTillEndEvent = int(getHOGeneralConfig().getEventEndTime() - time_utils.getServerUTCTime())
        with self.viewModel.transaction() as model:
            model.setName(toy.getName())
            model.setType(toy.getToyType())
            model.setIcon(toy.getIcon(size='large'))
            model.setDescription(toy.getDesc())
            model.setTimeTill(timeTillEndEvent)
            model.setState(self.__state)
            model.setSackRequiredLevel(self.__getSackRequiredLevel(toy.getToyType()))

    def __getSackRequiredLevel(self, toyType):
        level = 1
        for level, tier in enumerate(getHOSackOwnerConfig().getLevels()):
            toys = [ toyInfo[0] for toyInfo in tier['toys'] ]
            if self.__toyID in toys:
                break

        return level
