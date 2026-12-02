# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_decoration_unavailable_tooltip.py
from __future__ import absolute_import
from future.utils import viewitems
from holiday_ops.toy_info import CurrentToyInfo
from holiday_ops_common.ho_constants import TOY_TYPES_BY_OBJECT, ToyTypes
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_decoration_unavailable_tooltip_model import HoDecorationUnavailableTooltipModel

class NyDecorationUnavailableTooltip(ViewImpl):

    def __init__(self, toyID, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_decoration_unavailable_tooltip())
        settings.model = HoDecorationUnavailableTooltipModel()
        settings.args = args
        settings.kwargs = kwargs
        super(NyDecorationUnavailableTooltip, self).__init__(settings)
        self.__toyID = int(toyID)

    @property
    def viewModel(self):
        return super(NyDecorationUnavailableTooltip, self).getViewModel()

    @staticmethod
    def __getObjectTypeByToy(toy):
        for objectType, types in viewitems(TOY_TYPES_BY_OBJECT):
            toyType = toy.getToyType()
            if toyType in types:
                if toyType == ToyTypes.COLOR_FIR:
                    return ToyTypes.COLOR_FIR
                return objectType

        return toy.getDropSource()

    def _onLoading(self, *args, **kwargs):
        super(NyDecorationUnavailableTooltip, self)._onLoading(*args, **kwargs)
        toy = CurrentToyInfo(self.__toyID)
        with self.viewModel.transaction() as model:
            objectType = self.__getObjectTypeByToy(toy)
            model.setType(objectType)
            model.setDropSource(toy.getDropSource())
            if objectType == ToyTypes.COLOR_FIR:
                model.setToyName(toy.getName())
