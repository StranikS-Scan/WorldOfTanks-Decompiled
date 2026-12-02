# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/variadic_discount.py
from __future__ import absolute_import
import logging
import typing
from builtins import range
from future.utils import viewvalues
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.bonuses.discount_bonus_model import DiscountBonusModel
from holiday_ops_common.items import holiday_ops
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from gui.server_events.bonuses import TokensBonus
    from gui.shared.gui_items.Vehicle import Vehicle
_logger = logging.getLogger(__name__)
VARIADIC_DISCOUNT_NAME = 'variadicDiscount'

def createDiscountBonusModel(token):
    model = DiscountBonusModel()
    variadicDiscount = VariadicDiscount(token.id, useCache=True)
    model.setValue(str(token.count))
    model.setName(VARIADIC_DISCOUNT_NAME)
    model.setVariadicID(token.id)
    model.setLevel(variadicDiscount.getTankLevel())
    model.setDiscount(variadicDiscount.getDiscountValue())
    selectedVehicle = variadicDiscount.getSelectedVehicle()
    if selectedVehicle:
        model.setSelectedVehicle(selectedVehicle.name)
    return model


def updateSelectedVehicleForBonus(bonusModel):
    variadicDiscount = VariadicDiscount(bonusModel.getVariadicID())
    selectedVehicle = variadicDiscount.getSelectedVehicle()
    if selectedVehicle:
        bonusModel.setSelectedVehicle(selectedVehicle.name)
        return True
    return False


class VariadicDiscount(object):
    _itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, discountID, useCache=False):
        self.__variadicDiscount = holiday_ops.g_cache.variadicDiscounts[discountID]
        self.__useCache = useCache
        self.__vehiclesCache = None
        return

    def getTankLevel(self):
        return self.__variadicDiscount.level

    def getID(self):
        return self.__variadicDiscount.discountId

    def getDiscountValue(self):
        leftRange, rightRange = self.__variadicDiscount.goodiesRange
        vehicleDiscounts = self.__getVehicleDiscounts()
        for discountID in range(leftRange, rightRange + 1):
            if discountID in vehicleDiscounts:
                discount = vehicleDiscounts[discountID]
                return discount.resource.value

        _logger.warning('Vehicle discount has not been found for %s', self.__variadicDiscount.discountId)
        return None

    def getSelectedVehicle(self):
        selectedDiscounts = self._itemsCache.items.festivity.getSelectedDiscounts()
        leftRange, rightRange = self.__variadicDiscount.goodiesRange
        vehicleDiscounts = self.__getVehicleDiscounts()
        for discountID in range(leftRange, rightRange + 1):
            if discountID in selectedDiscounts and discountID in vehicleDiscounts:
                discount = vehicleDiscounts[discountID]
                vehicle = self._itemsCache.items.getItemByCD(discount.target.targetValue)
                if self.__variadicDiscount.level == vehicle.level:
                    return vehicle

        return None

    def getVehiclesByDiscount(self):
        result = {}
        if self.__variadicDiscount is None:
            return result
        else:
            leftRange, rightRange = self.__variadicDiscount.goodiesRange
            vehicleDiscounts = self.__getVehicleDiscounts()
            personalVehicleDiscounts = self._itemsCache.items.shop.personalVehicleDiscounts
            discountVehIntCDs = {d.target.targetValue:d.resource.value for d in viewvalues(personalVehicleDiscounts)}
            for discountID in range(leftRange, rightRange + 1):
                if discountID in vehicleDiscounts and discountID not in personalVehicleDiscounts:
                    discount = vehicleDiscounts[discountID]
                    vehicleIntCD = discount.getTargetValue()
                    if vehicleIntCD in discountVehIntCDs and discountVehIntCDs[vehicleIntCD] >= discount.resource.value:
                        continue
                    vehicle = self._itemsCache.items.getItemByCD(vehicleIntCD)
                    if vehicle.isCollectible or vehicle.level != self.__variadicDiscount.level or vehicle.isInInventory:
                        continue
                    result[vehicleIntCD] = discountID

            return result

    def __getVehicleDiscounts(self):
        if self.__useCache:
            if self.__vehiclesCache is None:
                self.__vehiclesCache = self._itemsCache.items.shop.getVehicleDiscountDescriptions()
            return self.__vehiclesCache
        else:
            return self._itemsCache.items.shop.getVehicleDiscountDescriptions()
