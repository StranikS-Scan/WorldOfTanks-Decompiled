# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/notification/actions_handlers.py
from __future__ import absolute_import
from gui.prb_control.entities.base.listener import IPrbListener
from gui.prb_control.settings import FUNCTIONAL_FLAG
from gui.shared.event_dispatcher import showHangar
from helpers import dependency
from holiday_ops.gui.ho_constants import HOObjects
from holiday_ops.gui.impl.lobby.gf_notifications.notifications_utils import createNavigationAction, isAcceptableState
from holiday_ops.helpers.ho_navigation_helper import switchHolidayOpsView
from holiday_ops.helpers.navigation import HolidayOpsNavigation
from holiday_ops.skeletons.game_control import IHolidayOpsController, IGiftMachineController, IFriendServiceController, IGFNotificationsController
from notification.actions_handlers import ActionHandler, NavigationDisabledActionHandler
from notification.settings import NOTIFICATION_TYPE
from skeletons.gui.customization import ICustomizationService

@dependency.replace_none_kwargs(c11nService=ICustomizationService)
def getInstantlyFlag(c11nService=None):
    return c11nService.getCtx() is not None


class HOGiftMachineAvailableHandler(ActionHandler, IPrbListener):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __giftMachineCtrl = dependency.descriptor(IGiftMachineController)
    __friendController = dependency.descriptor(IFriendServiceController)
    __gfNotificationController = dependency.descriptor(IGFNotificationsController)

    @classmethod
    def getNotType(cls):
        return NOTIFICATION_TYPE.MESSAGE

    @classmethod
    def getActions(cls):
        pass

    def handleAction(self, model, entityID, action):
        if self.__hoController.isEnabled():
            isInRandom = self.prbEntity.getModeFlags() == FUNCTIONAL_FLAG.RANDOM
            if not isInRandom:
                navigationAction = createNavigationAction(HOObjects.GIFT_MACHINE_SIDE)
                self.__gfNotificationController.selectRandomBattle(navigationAction)
            else:
                currentObject = HolidayOpsNavigation.getCurrentObject()
                if currentObject == HOObjects.GIFT_MACHINE:
                    self.__giftMachineCtrl.goToBuyState()
                else:
                    if self.__friendController.isInFriendHangar:
                        self.__friendController.leaveFriendHangar()
                    if not isAcceptableState(self.prbEntity):
                        showHangar()
                    switchHolidayOpsView(HOObjects.GIFT_MACHINE_SIDE, instantly=getInstantlyFlag())


class HOMarketplaceAvailableHandler(NavigationDisabledActionHandler, IPrbListener):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __friendController = dependency.descriptor(IFriendServiceController)
    __gfNotificationController = dependency.descriptor(IGFNotificationsController)

    @classmethod
    def getNotType(cls):
        return NOTIFICATION_TYPE.HO_MARKETPLACE_AVAILABLE

    @classmethod
    def getActions(cls):
        pass

    def handleAction(self, model, entityID, action):
        if self.__hoController.isEnabled():
            isInRandom = self.prbEntity.getModeFlags() == FUNCTIONAL_FLAG.RANDOM
            if not isInRandom:
                navigationAction = createNavigationAction(HOObjects.MARKETPLACE)
                self.__gfNotificationController.selectRandomBattle(navigationAction)
            else:
                if self.__friendController.isInFriendHangar:
                    self.__friendController.leaveFriendHangar()
                if not isAcceptableState(self.prbEntity):
                    showHangar()
                switchHolidayOpsView(HOObjects.MARKETPLACE, instantly=getInstantlyFlag())
