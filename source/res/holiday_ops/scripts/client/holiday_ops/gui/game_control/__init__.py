# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/game_control/__init__.py
from __future__ import absolute_import

def registerHolidayOpsControllers():
    from gui.shared.system_factory import registerGameControllers
    from holiday_ops.gui.game_control.celebrity_controller import CelebrityController
    from holiday_ops.gui.game_control.celebrity_scene_controller import CelebritySceneController
    from holiday_ops.gui.game_control.friend_service_controller import FriendServiceController
    from holiday_ops.gui.game_control.gf_notifications_controller import GFNotificationsController
    from holiday_ops.gui.game_control.gift_machine_controller import GiftMachineController
    from holiday_ops.gui.game_control.ho_trigger_hints_controller import HolidayOpsTriggerHintsController
    from holiday_ops.gui.game_control.ho_tutorial_controller import HolidayOpsTutorialController
    from holiday_ops.skeletons.game_control import ICelebrityController, ICelebritySceneController, IFriendServiceController, IGFNotificationsController, IGiftMachineController, IHolidayOpsTriggerHintsController, IHolidayOpsTutorialController
    registerGameControllers([(ICelebrityController, CelebrityController, False),
     (ICelebritySceneController, CelebritySceneController, False),
     (IFriendServiceController, FriendServiceController, False),
     (IGiftMachineController, GiftMachineController, False),
     (IHolidayOpsTriggerHintsController, HolidayOpsTriggerHintsController, False),
     (IHolidayOpsTutorialController, HolidayOpsTutorialController, False),
     (IGFNotificationsController, GFNotificationsController, False)])


def registerHolidayOpsAwardControllers():
    from gui.shared.system_factory import registerAwardControllerHandlers
    from holiday_ops.gui.game_control.awards_controller import HOAtmosphereHandler, HOCelebrityHandler, HOCelebrityMasteryHandler, HOSackOwnerMissionRewardHandler, HOLootBoxReceivedHandler, HOPetAcquireRewardHandler, HOPetPurchaseRewardHandler, HOPiggyRewardHandler, HOReceivingAwardsHandler, HOCustomizationRewardHandler
    registerAwardControllerHandlers((HOReceivingAwardsHandler,
     HOCelebrityHandler,
     HOCelebrityMasteryHandler,
     HOLootBoxReceivedHandler,
     HOAtmosphereHandler,
     HOPiggyRewardHandler,
     HOSackOwnerMissionRewardHandler,
     HOPetPurchaseRewardHandler,
     HOPetAcquireRewardHandler,
     HOCustomizationRewardHandler))


def registerHolidayOpsSMTypes():
    from gui import SystemMessages
    SystemMessages.SM_TYPE.inject(['NewYearGiftMachineAvailable', 'NyBuyToyCredits', 'NyBuyToyGold'])


def registerHolidayOpsTypes():
    from chat_shared import SYS_MESSAGE_TYPE
    from holiday_ops_common.ho_chat_shared import SM_TYPES
    SYS_MESSAGE_TYPE.inject(SM_TYPES)
