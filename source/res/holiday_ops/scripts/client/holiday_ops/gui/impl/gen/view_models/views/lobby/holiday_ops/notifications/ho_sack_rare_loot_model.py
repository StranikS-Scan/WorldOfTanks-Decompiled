# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/notifications/ho_sack_rare_loot_model.py
from gui.impl.gen.view_models.common.notification_base_model import NotificationBaseModel

class HoSackRareLootModel(NotificationBaseModel):
    __slots__ = ()

    def __init__(self, properties=6, commands=0):
        super(HoSackRareLootModel, self).__init__(properties=properties, commands=commands)

    def getUserName(self):
        return self._getString(1)

    def setUserName(self, value):
        self._setString(1, value)

    def getItemType(self):
        return self._getString(2)

    def setItemType(self, value):
        self._setString(2, value)

    def getIconName(self):
        return self._getString(3)

    def setIconName(self, value):
        self._setString(3, value)

    def getAmount(self):
        return self._getNumber(4)

    def setAmount(self, value):
        self._setNumber(4, value)

    def getRarity(self):
        return self._getString(5)

    def setRarity(self, value):
        self._setString(5, value)

    def _initialize(self):
        super(HoSackRareLootModel, self)._initialize()
        self._addStringProperty('userName', '')
        self._addStringProperty('itemType', '')
        self._addStringProperty('iconName', '')
        self._addNumberProperty('amount', 0)
        self._addStringProperty('rarity', '')
