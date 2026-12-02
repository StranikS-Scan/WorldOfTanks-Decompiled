# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/gui/shared/event_dispatcher.py
from __future__ import absolute_import
from grinch_progression.skeletons.game_controller import IGrinchProgressionController
from gui import GUI_SETTINGS, SystemMessages
from gui.impl.common.fade_manager import UseFading
from gui.impl.gen import R
from gui.impl.pub.notification_commands import WindowNotificationCommand
from gui.prb_control.dispatcher import g_prbLoader
from gui.shared import events, g_eventBus
from helpers import dependency
from skeletons.gui.impl import IGuiLoader, INotificationWindowController

def showHangar():
    if not isHangarLoaded():
        gpController = dependency.instance(IGrinchProgressionController)
        if gpController.getIsFirstEntry():
            showGameBoardProgressionInfoView()
            return
        showGameBoardView()


def isHangarLoaded():
    return isViewLoaded(R.views.grinch_progression.mono.lobby.game_board())


def isViewLoaded(layoutID):
    uiLoader = dependency.instance(IGuiLoader)
    return True if uiLoader.windowsManager.getViewByLayoutID(layoutID) else False


def showGameBoardView():
    from grinch_progression.gui.impl.lobby.states import GrinchHangarState
    GrinchHangarState.goTo()


def showGrinchResultsView(arenaUniqueID):
    from grinch_progression.gui.impl.lobby.states import GrinchBattleResultsState
    prbDispatcher = g_prbLoader.getDispatcher()
    if prbDispatcher is not None and prbDispatcher.getFunctionalState().isNavigationDisabled():
        SystemMessages.pushI18nMessage('#system_messages:queue/isInQueue', type=SystemMessages.SM_TYPE.Error, priority='high')
        return
    else:
        GrinchBattleResultsState.goTo(arenaUniqueID)
        return


@UseFading(waitForLayoutReady=R.views.grinch_progression.mono.lobby.info_view())
def showGameBoardProgressionInfoView():
    from grinch_progression.gui.impl.lobby.states import GrinchInfoState
    GrinchInfoState.goTo()


def showIntoVideoWindow():
    uiLoader = dependency.instance(IGuiLoader)
    contentResId = R.views.grinch_progression.mono.lobby.intro_video()
    if uiLoader.windowsManager.getViewByLayoutID(contentResId) is None:
        from grinch_progression.gui.impl.lobby.views.intro_video import IntroVideoWindow
        window = IntroVideoWindow()
        window.load()
    return


def showAboutGameBoard():
    url = GUI_SETTINGS.grinchProgressionInfo.get('aboutEventURL')
    if url:
        g_eventBus.handleEvent(events.OpenLinkEvent(events.OpenLinkEvent.SPECIFIED, url))


def showAttachmentRewardWindow(element, isFirstEntry):
    from grinch_progression.gui.impl.lobby.attachment_reward_view import AttachmentRewardWindow
    notificationMgr = dependency.instance(INotificationWindowController)
    notificationMgr.append(WindowNotificationCommand(AttachmentRewardWindow(element, isFirstEntry)))
