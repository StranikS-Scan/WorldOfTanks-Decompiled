# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops_services_config.py
from __future__ import absolute_import
import logging
__all__ = ('updateFestivityConfig', 'updateServicesConfig')
_logger = logging.getLogger(__name__)

def updateFestivityConfig(manager):
    from holiday_ops.ho_factory import HolidayOpsFactory
    from skeletons.festivity_factory import IFestivityFactory
    festivityFactory = HolidayOpsFactory()
    manager.replaceInstance(IFestivityFactory, festivityFactory)


def updateServicesConfig(manager):
    from holiday_ops.gui.game_control.awards_controller import HOAwardController
    from holiday_ops.gui.game_control.ho_pet_controller import HOPetController
    from holiday_ops.gui.game_control.steam_completion_controller import HOSteamCompletionController
    from holiday_ops.skeletons.game_control import IHolidayOpsController
    from skeletons.festivity_factory import IFestivityFactory
    from skeletons.gui.game_control import IAwardController, IGameStateTracker, ISteamCompletionController
    from skeletons.gui.pet_system import IPetSystemController
    festivityFactory = manager.getService(IFestivityFactory)
    manager.addInstance(IHolidayOpsController, festivityFactory.getController())
    tracker = manager.getService(IGameStateTracker)

    def _replaceController(interface, controller):
        tracker.removeController(manager.getService(interface))
        tracker.addController(controller)
        controller.init()
        manager.replaceInstance(interface, controller, finalizer='fini')

    _replaceController(ISteamCompletionController, HOSteamCompletionController())
    _replaceController(IAwardController, HOAwardController())
    _replaceController(IPetSystemController, HOPetController())
