# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gf_notifications/sack_owner_mission_completed.py
from __future__ import absolute_import
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.notifications.ho_sack_owner_mission_completed_model import HoSackOwnerMissionCompletedModel
from holiday_ops.gui.impl.lobby.gf_notifications.ho_notification import HONotification
from holiday_ops.skeletons.game_control import IFriendServiceController

class SackOwnerMissionCompleted(HONotification):
    __friendController = dependency.descriptor(IFriendServiceController)

    def __init__(self, resId, *args, **kwargs):
        model = HoSackOwnerMissionCompletedModel()
        super(SackOwnerMissionCompleted, self).__init__(resId, model, *args, **kwargs)

    @property
    def viewModel(self):
        return super(SackOwnerMissionCompleted, self).getViewModel()

    def _update(self):
        data = self._getPayload()
        with self.viewModel.transaction() as model:
            model.setIsPopUp(self._isPopUp)
            model.setMissionsCompleted(data['missionsCompleted'])
            model.setMissionsTotal(data['missionsTotal'])
            model.setBundleLevel(data['sackOwnerLevel'])
