# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/lootboxes/bonus_items_names.py
from frameworks.wulf import ViewModel

class BonusItemsNames(ViewModel):
    __slots__ = ()
    TOYS = 'ho27Toys'
    PREMIUM_PLUS = 'premium_plus'
    VARIADIC_DISCOUNT = 'variadicDiscount'
    MODERNIZED_EQUIPMENT = 'modernizedEquipment'
    OTHER = 'other'

    def __init__(self, properties=0, commands=0):
        super(BonusItemsNames, self).__init__(properties=properties, commands=commands)

    def _initialize(self):
        super(BonusItemsNames, self)._initialize()
