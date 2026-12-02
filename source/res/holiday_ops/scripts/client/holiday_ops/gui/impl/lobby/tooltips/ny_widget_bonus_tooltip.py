# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_widget_bonus_tooltip.py
from __future__ import absolute_import
from future.utils import viewitems
from holiday_ops.bonuses import getBonusStatus, getXpBonusNameByID, EconomicBonusHelper, toPrettyCumulativeBonusValue
from holiday_ops_common.settings import BattleBonusesConsts
from CurrentVehicle import g_currentVehicle
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_economic_bonus_model import HoEconomicBonusModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_widget_bonus_tooltip_model import HoWidgetBonusTooltipModel, TooltipState
from holiday_ops.helpers.ho_level_helper import HolidayOpsAtmospherePresenter
from skeletons.gui.shared import IItemsCache

class NyWidgetBonusTooltip(ViewImpl):
    _itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_widget_bonus_tooltip())
        settings.model = HoWidgetBonusTooltipModel()
        self.__currentVehicle = g_currentVehicle.item
        self.__chosenXPBonus = self._itemsCache.items.festivity.getChosenXPBonus()
        self.__errorStatus = getBonusStatus(vehicle=self.__currentVehicle, maxReachedLevel=HolidayOpsAtmospherePresenter.getLevel())
        super(NyWidgetBonusTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyWidgetBonusTooltip, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        selectedBonusName = getXpBonusNameByID(self.__chosenXPBonus)
        economicBonuses = self.viewModel.getEconomicBonuses()
        economicBonuses.clear()
        with self.viewModel.transaction() as model:
            self.__tooltipState(model)
            model.setLevel(self.__currentVehicle.level)
            model.setSelectedBonusName(selectedBonusName)
            bonuses = EconomicBonusHelper.getBonusesDataInventory()
            for bonusID, value in viewitems(bonuses):
                bonus = HoEconomicBonusModel()
                bonus.setBonusName(bonusID)
                bonus.setBonusValue(toPrettyCumulativeBonusValue(value))
                economicBonuses.addViewModel(bonus)
                if bonusID == selectedBonusName:
                    model.setSelectedBonusValue(toPrettyCumulativeBonusValue(value))

            economicBonuses.invalidate()

    def _finalize(self):
        self.__chosenXPBonus = None
        self.__errorStatus = None
        super(NyWidgetBonusTooltip, self)._finalize()
        return

    def __tooltipState(self, model):
        if self.__errorStatus == BattleBonusesConsts.LEVEL_ERROR:
            model.setTooltipState(TooltipState.LEVELERROR)
        if self.__errorStatus == BattleBonusesConsts.VEHICLE_ERROR:
            model.setTooltipState(TooltipState.VEHICLEERROR)
