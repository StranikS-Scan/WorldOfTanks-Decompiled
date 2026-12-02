# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/discount_vehicle_card_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from gui.shared.gui_items import GUI_ITEM_TYPE
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.discount_vehicle_card import DiscountVehicleCard
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.discount_vehicle_card_tooltip_model import DiscountVehicleCardTooltipModel
from items import getTypeOfCompactDescr
from skeletons.gui.shared import IItemsCache

class DiscountVehicleCardTooltip(ViewImpl):
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, vehicleCD):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.discount_vehicle_card_tooltip(), model=DiscountVehicleCardTooltipModel())
        self.__vehicleCD = vehicleCD
        super(DiscountVehicleCardTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(DiscountVehicleCardTooltip, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        with self.viewModel.transaction() as model:
            vehicle = self.__itemsCache.items.getItemByCD(self.__vehicleCD)
            if vehicle is not None:
                model.setVehicleName(vehicle.shortUserName)
                self.__fillVehiclesList(vehicle.intCD, model.getVehiclesList())
        return

    def __fillVehiclesList(self, vehicleIntCD, vehiclesList):
        vehiclesList.clear()
        stack = [vehicleIntCD]
        topVehiclesCDs = []
        while stack:
            vehIntCD = stack.pop()
            vehicle = self.__itemsCache.items.getItemByCD(vehIntCD)
            if vehicle is not None:
                nextVehiclesCDs = [ vehicleItem[2] for vehicleItem in vehicle.getUnlocksDescrs() if getTypeOfCompactDescr(vehicleItem[2]) == GUI_ITEM_TYPE.VEHICLE ]
                if not nextVehiclesCDs:
                    topVehiclesCDs.append(vehIntCD)
                else:
                    stack.extend(nextVehiclesCDs)

        for intCD in topVehiclesCDs:
            vehiclesList.addViewModel(self.__getCard(intCD))

        vehiclesList.invalidate()
        return

    def __getCard(self, vehicleIntCD):
        vehicle = self.__itemsCache.items.getItemByCD(vehicleIntCD)
        card = DiscountVehicleCard()
        card.setLevel(vehicle.level)
        card.setType(vehicle.type)
        card.setName(vehicle.shortUserName)
        return card
