# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/popovers/select_vehicle_for_discount_popover.py
from __future__ import absolute_import
from future.utils import viewvalues
import json
from gui import SystemMessages, GUI_NATIONS
from gui.impl import backport
from gui.impl.gen import R
from gui.impl.pub.view_component import ViewComponent
from gui.shared.gui_items import GUI_ITEM_TYPE
from gui.shared.items_cache import CACHE_SYNC_REASON
from gui.shared.notifications import NotificationPriorityLevel
from gui.shared.utils import decorators
from gui.shared.utils.requesters import REQ_CRITERIA
from items import getTypeOfCompactDescr
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.popovers.discount_popover_model import DiscountPopoverModel
from holiday_ops.gui.impl.lobby.tooltips.discount_vehicle_card_tooltip import DiscountVehicleCardTooltip
from holiday_ops.processor import ApplyVehicleDiscountProcessor
from holiday_ops.variadic_discount import VariadicDiscount
from skeletons.gui.shared import IItemsCache

class SelectVehicleForDiscountPopover(ViewComponent[DiscountPopoverModel]):
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self):
        super(SelectVehicleForDiscountPopover, self).__init__(model=DiscountPopoverModel)
        self.__variadicDiscount = None
        self.__vehiclesByDiscount = None
        return

    def _onLoading(self, *args, **kwargs):
        super(SelectVehicleForDiscountPopover, self)._onLoading(*args, **kwargs)
        with self.viewModel.transaction() as model:
            model.getNationsOrder().clear()
            for nation in GUI_NATIONS:
                model.getNationsOrder().addString(nation)

    def _finalize(self):
        self.__variadicDiscount = None
        self.__vehiclesByDiscount = None
        super(SelectVehicleForDiscountPopover, self)._finalize()
        return

    @property
    def viewModel(self):
        return super(SelectVehicleForDiscountPopover, self).getViewModel()

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.discount_vehicle_card_tooltip():
            vehicleCD = event.getArgument('vehicleCD')
            if vehicleCD is not None:
                vehicle = self.__itemsCache.items.getItemByCD(int(vehicleCD))
                if vehicle is not None:
                    for _, _, itemCD, _ in vehicle.getUnlocksDescrs():
                        if getTypeOfCompactDescr(itemCD) == GUI_ITEM_TYPE.VEHICLE:
                            return DiscountVehicleCardTooltip(int(vehicleCD))

        return super(SelectVehicleForDiscountPopover, self).createToolTipContent(event, contentID)

    def _getEvents(self):
        events = super(SelectVehicleForDiscountPopover, self)._getEvents()
        return events + ((self.__itemsCache.onSyncCompleted, self.__onResync), (self.viewModel.onSetVariadicID, self.__onSetVariadicID), (self.viewModel.onSelectVehicle, self.__onSelectVehicle))

    def __onResync(self, reason, diff):
        if self.__variadicDiscount is not None and (reason == CACHE_SYNC_REASON.INVENTORY_RESYNC or GUI_ITEM_TYPE.VEHICLE in diff):
            self.__updateData()
        return

    def __onSetVariadicID(self, ctx):
        discountID = ctx.get('variadicID')
        self.__variadicDiscount = VariadicDiscount(discountID)
        self.__vehiclesByDiscount = self.__variadicDiscount.getVehiclesByDiscount()
        self.__updateData()

    def __updateData(self):
        allVehicles = self.__itemsCache.items.getVehicles(REQ_CRITERIA.VEHICLE.SPECIFIC_BY_CD(self.__vehiclesByDiscount) | ~REQ_CRITERIA.INVENTORY)
        with self.viewModel.transaction() as model:
            model.setLevel(self.__variadicDiscount.getTankLevel())
            model.setDiscount(self.__variadicDiscount.getDiscountValue())
            model.getVehicles().clear()
            for vehicle in viewvalues(allVehicles):
                self.__setItem(model, vehicle)

    def __setItem(self, model, vehicle):
        item = self._toModelItem(vehicle)
        model.getVehicles().set(str(item['vehicleId']), json.dumps(item))

    @staticmethod
    def _toModelItem(vehicle):
        return {'vehicleId': vehicle.intCD,
         'level': vehicle.level,
         'type': vehicle.type,
         'name': vehicle.name,
         'shortName': vehicle.shortUserName,
         'nationId': vehicle.nationID,
         'fullName': vehicle.typeDescr.userString}

    @decorators.adisp_process('holidayOps/applyVehicleDiscount')
    def __onSelectVehicle(self, ctx):
        vehicleCD = ctx.get('vehicleCD')
        vehicle = self.__itemsCache.items.getItemByCD(int(vehicleCD))
        goodiesID = self.__vehiclesByDiscount[vehicle.intCD]
        discountID = self.__variadicDiscount.getID()
        discountValue = self.__variadicDiscount.getDiscountValue()
        confirmKwargs = {'vehicle': vehicle,
         'discountValue': discountValue,
         'goodiesID': goodiesID,
         'discountID': discountID}
        result = yield ApplyVehicleDiscountProcessor(**confirmKwargs).request()
        if result is None:
            return
        else:
            if result.success:
                SystemMessages.pushMessage(backport.text(R.strings.system_messages.holidayOps.applyVehicleDiscount.success(), discount=discountValue, vehName=vehicle.userName), priority=NotificationPriorityLevel.MEDIUM, type=result.sysMsgType)
            elif result.userMsg:
                SystemMessages.pushMessage(result.userMsg, type=result.sysMsgType, priority=result.msgPriority)
            return
