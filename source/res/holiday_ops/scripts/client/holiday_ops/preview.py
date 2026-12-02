# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/preview.py
from __future__ import absolute_import
from future.utils import viewvalues
from CurrentVehicle import g_currentVehicle
from gui.customization.shared import getSingleVehicleForCustomization
from gui.shared.utils.requesters import REQ_CRITERIA
from helpers import dependency
from shared_utils import first
from skeletons.gui.shared import IItemsCache
_DEFAULT_VEH_ID = 6929

def getVehicleCDForShopPreview(style):
    if g_currentVehicle.isPresent() and g_currentVehicle.isCustomizationEnabled() and style.mayInstall(g_currentVehicle.item):
        return g_currentVehicle.item.intCD
    else:
        suitableVehicles = _getVehiclesForStylePreview(criteria=REQ_CRITERIA.INVENTORY | ~REQ_CRITERIA.VEHICLE.IS_OUTFIT_LOCKED | ~REQ_CRITERIA.VEHICLE.IS_IN_BATTLE | REQ_CRITERIA.VEHICLE.FOR_ITEM(style))
        return first(suitableVehicles).intCD if suitableVehicles else None


def getVehicleCDForPreview(style):
    if style.is3D:
        return getSingleVehicleForCustomization(style)
    else:
        vehicleCD = getVehicleCDForShopPreview(style)
        return _DEFAULT_VEH_ID if vehicleCD is None else vehicleCD


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def _getVehiclesForStylePreview(criteria=None, itemsCache=None):
    allVehicles = itemsCache.items.getVehicles(criteria=criteria)
    filtered = [ vehicle for vehicle in viewvalues(allVehicles) if not vehicle.isBroken ]
    return sorted(filtered, key=lambda item: item.level, reverse=True)
