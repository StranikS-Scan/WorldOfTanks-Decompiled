# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/decoration_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_decoration_tooltip_model import HoDecorationTooltipModel
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops.toy_info import CurrentToyInfo
from skeletons.gui.shared import IItemsCache

class DecorationTooltip(ViewImpl):
    __itemsCache = dependency.descriptor(IItemsCache)
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, toyID, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_decoration_tooltip(), model=HoDecorationTooltipModel(), args=args, kwargs=kwargs)
        super(DecorationTooltip, self).__init__(settings)
        self.__toyID = int(toyID)

    @property
    def viewModel(self):
        return super(DecorationTooltip, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        super(DecorationTooltip, self)._onLoading(*args, **kwargs)
        toy = CurrentToyInfo(self.__toyID)
        with self.viewModel.transaction() as model:
            model.setName(toy.getName())
            model.setType(toy.getToyType())
            model.setIcon(toy.getIcon(size='large'))
            model.setDescription(toy.getDesc())
            model.setDropSource(toy.getDropSource())
            model.setCustomizationObject(toy.getToyObject())
