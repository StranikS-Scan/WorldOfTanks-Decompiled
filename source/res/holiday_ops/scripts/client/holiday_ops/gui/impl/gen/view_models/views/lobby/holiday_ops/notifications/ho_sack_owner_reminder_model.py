# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/notifications/ho_sack_owner_reminder_model.py
from gui.impl.gen.view_models.common.notification_base_model import NotificationBaseModel

class HoSackOwnerReminderModel(NotificationBaseModel):
    __slots__ = ('onClick',)

    def __init__(self, properties=2, commands=1):
        super(HoSackOwnerReminderModel, self).__init__(properties=properties, commands=commands)

    def getIsButtonDisabled(self):
        return self._getBool(1)

    def setIsButtonDisabled(self, value):
        self._setBool(1, value)

    def _initialize(self):
        super(HoSackOwnerReminderModel, self)._initialize()
        self._addBoolProperty('isButtonDisabled', False)
        self.onClick = self._addCommand('onClick')
