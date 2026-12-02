# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/ho_sack_rare_loot.py
from __future__ import absolute_import
from gui.shared.gui_items import GUI_ITEM_TYPE, GUI_ITEM_TYPE_INDICES
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_sack_rare_loot_model import HoSackRareLootModel
from holiday_ops.gui.impl.lobby.gf_notifications.ho_notification import HONotification
from skeletons.gui.customization import ICustomizationService
from skeletons.gui.shared import IItemsCache

class HOSackRareLoot(HONotification):
    __itemsCache = dependency.descriptor(IItemsCache)
    __c11n = dependency.descriptor(ICustomizationService)

    def __init__(self, resId, *args, **kwargs):
        model = HoSackRareLootModel()
        self.__customizationItem = None
        super(HOSackRareLoot, self).__init__(resId, model, *args, **kwargs)
        return

    @property
    def viewModel(self):
        return super(HOSackRareLoot, self).getViewModel()

    def _update(self):
        self.__customizationItem = self.__getCustomizationItem()
        with self.viewModel.transaction() as model:
            model.setIsPopUp(self._isPopUp)
            model.setUserName(self.__customizationItem.userName)
            model.setItemType(self.__customizationItem.itemTypeName)
            model.setIconName('_'.join([self.__customizationItem.itemFullTypeName, str(self.__customizationItem.id)]))
            model.setAmount(self._getPayload()['value'])
            if self.__customizationItem.itemTypeName == 'attachment':
                model.setRarity(self.__customizationItem.rarity)

    def _finalize(self):
        self.__customizationItem = None
        super(HOSackRareLoot, self)._finalize()
        return

    def __getCustomizationItem(self):
        data = self._getPayload()
        itemType = data['custType']
        itemTypeID = self.__getItemTypeID(itemType)
        item = self.__c11n.getItemByID(itemTypeID, data['id'])
        custItem = self.__itemsCache.items.getItemByCD(item.intCD)
        return custItem

    @staticmethod
    def __getItemTypeID(itemTypeName):
        if itemTypeName == 'projection_decal':
            itemTypeID = GUI_ITEM_TYPE.PROJECTION_DECAL
        elif itemTypeName == 'personal_number':
            itemTypeID = GUI_ITEM_TYPE.PERSONAL_NUMBER
        else:
            itemTypeID = GUI_ITEM_TYPE_INDICES.get(itemTypeName)
        return itemTypeID
