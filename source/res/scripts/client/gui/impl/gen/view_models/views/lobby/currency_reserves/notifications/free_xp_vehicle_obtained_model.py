# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/gen/view_models/views/lobby/currency_reserves/notifications/free_xp_vehicle_obtained_model.py
from gui.impl.gen.view_models.common.notification_base_model import NotificationBaseModel

class FreeXpVehicleObtainedModel(NotificationBaseModel):
    __slots__ = ('onClick',)

    def __init__(self, properties=1, commands=1):
        super(FreeXpVehicleObtainedModel, self).__init__(properties=properties, commands=commands)

    def _initialize(self):
        super(FreeXpVehicleObtainedModel, self)._initialize()
        self.onClick = self._addCommand('onClick')
