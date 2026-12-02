# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/shared/event_dispatcher.py
from __future__ import absolute_import
from frameworks.wulf import ViewStatus, WindowFlags, WindowLayer
from gui import GUI_SETTINGS
from gui.impl.gen import R
from gui.impl.lobby.gf_notifications import pushGFNotification
from gui.impl.pub.notification_commands import WindowNotificationCommand
from gui.shared import events, g_eventBus
from gui.shared.event_dispatcher import findAndLoadWindow
from helpers import dependency
from holiday_ops.constants import HolidayOpsGFNotificationTemplates
from holiday_ops.skeletons.game_control import IFriendServiceController, IHolidayOpsController
from skeletons.gui.impl import IGuiLoader, INotificationWindowController

@dependency.replace_none_kwargs(notificationMgr=INotificationWindowController, hoController=IHolidayOpsController)
def showCelebrityAnimationWindow(justReceived, previewType, notificationMgr=None, hoController=None):
    from holiday_ops.gui.impl.lobby.challenge.ho_celebrity_animation_view import HOCelebrityAnimationWindow
    if not hoController.isEnabled():
        return
    window = HOCelebrityAnimationWindow(justReceived, previewType)
    notificationMgr.append(WindowNotificationCommand(window))


def pushHOLevelUpMessage(data):
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_RECEIVING_AWARDS, data)


def pushHOChallengeRewardsMessage(data):
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_CHALLENGE_REWARDS, data)


def pushHOMasteryRewardsMessage(data):
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_MASTERY_REWARDS, data)


def pushHOAttached3DRewardsMessage(data):
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_ATTACHED_3D_REWARDS, data)


def pushHOQuestRewardsMessage(data):
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_QUEST_REWARDS, data)


def pushHOPiggyBankSingleRewardMessage(data):
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_PIGGY_BANK_ONE_REWARD, data)


def pushHOPiggyBankMultipleRewardsMessage(data):
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_PIGGY_BANK_MULTIPLE_REWARDS, data)


def pushHOSackOwnerMissionCompletedMessage(data):
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_SACK_OWNER_MISSION_COMPLETED, data)


def pushHOSacksRareLootMessage(data):
    pushGFNotification(HolidayOpsGFNotificationTemplates.HO_SACKS_RARE_LOOT, data)


def showHOLevelUpWindow(useQueue=True, *args, **kwargs):
    from holiday_ops.gui.impl.lobby.atmosphere_level_up.ho_level_up_view import HOLevelUpWindow
    holidayOpsLevelUpWindow = findAndLoadWindow(useQueue, HOLevelUpWindow, *args, **kwargs)
    levelUpView = holidayOpsLevelUpWindow.content
    if levelUpView is not None and levelUpView.viewStatus in (ViewStatus.CREATED, ViewStatus.LOADING, ViewStatus.LOADED):
        levelUpView.appendRewards(*args, **kwargs)
    return


def showHOHangarNameSelectionWindow(*args):
    from holiday_ops.gui.impl.lobby.hangar_name.hangar_name_view import HangarNameViewWindow
    hangarNameWindow = HangarNameViewWindow(*args)
    hangarNameWindow.load()


def showHOPetRewardWindow(petID, useQueue=True):
    from holiday_ops.gui.impl.lobby.reward.ho_pet_reward import HOPetRewardWindow
    findAndLoadWindow(useQueue, HOPetRewardWindow, petID)


def showAboutEvent():
    url = GUI_SETTINGS.newYearInfo.get('aboutEventURL')
    g_eventBus.handleEvent(events.OpenLinkEvent(events.OpenLinkEvent.SPECIFIED, url))


def showGiftMachineTokenPurchaseDialog(resourceType, amount):
    from gui.impl.pub.lobby_window import LobbyWindow
    from holiday_ops.gui.impl.lobby.dialogs.gift_machine.gift_machine_token_purchase_dialog import GiftMachineCoinPurchaseDialogView
    window = LobbyWindow(content=GiftMachineCoinPurchaseDialogView(R.views.holiday_ops.mono.holiday_ops.dialogs.gift_machine.gift_machine_coin_purchase_dialog(), resourceType=resourceType, amount=amount), wndFlags=WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN)
    window.load()


def showSurpriseGiftWindow():
    from holiday_ops.gui.impl.lobby.surprise_gift_view.surprise_gift_view import SurpriseGiftWindow
    uiLoader = dependency.instance(IGuiLoader)
    contentResId = R.views.holiday_ops.mono.holiday_ops.surprise_gift_view()
    if uiLoader.windowsManager.getViewByLayoutID(contentResId) is None:
        window = SurpriseGiftWindow()
        window.load()
    return


def showBundlePurchaseDialog(parent=None, *args, **kwargs):
    from holiday_ops.gui.impl.lobby.challenge.bundle_purchase_view import BundlePurchaseDialogWindow
    window = BundlePurchaseDialogWindow(parent=parent, *args, **kwargs)
    window.load()


def showHOMasteryProgressioDialog(parent=None, *args, **kwargs):
    from holiday_ops.gui.impl.lobby.challenge.ho_mastery_progression_overlay import HOMasteryProgressioOverlayWindow
    window = HOMasteryProgressioOverlayWindow(parent=parent, *args, **kwargs)
    window.load()


def showHolidayOpsMainView(objectName, *args, **kwargs):
    from holiday_ops.gui.impl.lobby.states import STATES_BY_OBJECT, FRIEND_STATES_BY_OBJECT
    friendService = dependency.instance(IFriendServiceController)
    statesMap = STATES_BY_OBJECT if not friendService.isInFriendHangar else FRIEND_STATES_BY_OBJECT
    state = statesMap.get(objectName)
    if state:
        state.goTo(objectName=objectName, *args, **kwargs)


@dependency.replace_none_kwargs(notificationMgr=INotificationWindowController, hoController=IHolidayOpsController)
def showCelebrityStories(level, justReceived, notificationMgr=None, hoController=None):
    from holiday_ops.gui.impl.lobby.challenge.ho_challenge_stories_view import ChallengeStoriesViewWindow
    if not hoController.isEnabled():
        return
    window = ChallengeStoriesViewWindow(level, justReceived)
    notificationMgr.append(WindowNotificationCommand(window))


def showHOGiftMachineLootListView():
    from holiday_ops.gui.impl.lobby.gift_machine.helper import isGiftMachineAnimationPlaying
    from holiday_ops.gui.impl.lobby.gift_machine.loot_list_view import NyGiftMachineLootListWindow
    if isGiftMachineAnimationPlaying():
        return
    else:
        uiLoader = dependency.instance(IGuiLoader)
        contentResId = R.views.holiday_ops.mono.holiday_ops.ho_gift_machine_loot_list()
        fullScreenWindows = uiLoader.windowsManager.findWindows(lambda w: w.layer == WindowLayer.FULLSCREEN_WINDOW)
        if uiLoader.windowsManager.getViewByLayoutID(contentResId) is None and not fullScreenWindows:
            window = NyGiftMachineLootListWindow()
            window.load()
        return


def showHOInfoViewWindow(*args, **kwargs):
    from holiday_ops.gui.impl.lobby.gift_machine.helper import isGiftMachineAnimationPlaying
    from holiday_ops.gui.impl.lobby.glade.helper import isGladeLevelUpAnimationPlaying
    from holiday_ops.gui.impl.lobby.info_page.ho_info_view import HOInfoViewWindow
    if isGiftMachineAnimationPlaying() or isGladeLevelUpAnimationPlaying():
        return
    else:
        uiLoader = dependency.instance(IGuiLoader)
        contentResId = R.views.holiday_ops.mono.holiday_ops.info_view()
        fullScreenWindows = uiLoader.windowsManager.findWindows(lambda w: w.layer == WindowLayer.FULLSCREEN_WINDOW)
        if uiLoader.windowsManager.getViewByLayoutID(contentResId) is None and not fullScreenWindows:
            window = HOInfoViewWindow(*args, **kwargs)
            window.load()
        return


def showHOResourcesIntro():
    from holiday_ops.gui.impl.lobby.user_missions.hub.ho_resources_intro_view import HOResourcesIntroWindow
    window = HOResourcesIntroWindow()
    window.load()
