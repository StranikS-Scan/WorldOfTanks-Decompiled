# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/challenge/ho_challenge_stories_view.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings, WindowLayer
from gui.impl.gen import R
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.challenge_stories_view_model import ChallengeStoriesViewModel
from gui.impl.pub import ViewImpl
from gui.impl.pub.lobby_window import LobbyNotificationWindow
from gui.shared.view_helpers.blur_manager import CachedBlur
from holiday_ops.gui.impl.lobby.observers import HolidayOpsObjectStateObserver
from helpers import dependency, uniprof
from gui.shared import EVENT_BUS_SCOPE, g_eventBus, event_dispatcher
from holiday_ops.gui.ho_constants import GuestQuestTokenActionType, parseCelebrityTokenActionType, GuestsQuestsTokens
from holiday_ops.gui.shared.events import CelebrityStoriesEvent, GladeVisibilityEvent
from holiday_ops.helpers.celebrity_quests_helpers import GuestsQuestsConfigHelper
from holiday_ops.skeletons.game_control import ICelebrityController, IHolidayOpsController
from skeletons.gui.app_loader import IAppLoader
from holiday_ops.helpers.navigation import HolidayOpsNavigation
from holiday_ops.gui.impl.lobby.states import ChallengeState
from gui.Scaleform.lobby_entry import getLobbyStateMachine
_CHANGE_LAYERS_VISIBILITY = (WindowLayer.VIEW, WindowLayer.WINDOW)

class ChallengeStoriesView(ViewImpl):
    __celebrityController = dependency.descriptor(ICelebrityController)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __appLoader = dependency.instance(IAppLoader)

    def __init__(self, level, justReceived):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.challenge_stories_view())
        settings.model = ChallengeStoriesViewModel()
        self.__objectObserver = HolidayOpsObjectStateObserver()
        self.__selectedLevel = level
        self.__justReceived = justReceived
        self.__blur = None
        super(ChallengeStoriesView, self).__init__(settings)
        return

    @property
    def viewModel(self):
        return super(ChallengeStoriesView, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        super(ChallengeStoriesView, self)._onLoading(*args, **kwargs)
        selectedIndex = 0
        with self.viewModel.transaction() as tx:
            stories = tx.getStories()
            stories.clear()
            storiesQuests = GuestsQuestsConfigHelper.getStoryGuestQuests(GuestsQuestsTokens.GUEST_A)
            completedQuests = [ q.getQuestID() for q in storiesQuests if self.__celebrityController.isGuestQuestCompleted(q) ]
            for index, quest in enumerate(storiesQuests):
                questID = quest.getQuestID()
                tokenID = GuestsQuestsConfigHelper.getQuestActionToken(quest, GuestQuestTokenActionType.STORY)
                if tokenID:
                    _, _, level = parseCelebrityTokenActionType(tokenID)
                    if self.__selectedLevel == level:
                        selectedIndex = index
                storyID = questID if questID in completedQuests else ''
                stories.addString(storyID)

            tx.setSelectIndex(selectedIndex)
            tx.setAmountOfCompletedStories(len(completedQuests))
            stories.invalidate()

    def _onLoaded(self, *args, **kwargs):
        super(ChallengeStoriesView, self)._onLoaded(*args, **kwargs)
        g_eventBus.handleEvent(GladeVisibilityEvent(eventType=GladeVisibilityEvent.START_FADE_IN), scope=EVENT_BUS_SCOPE.DEFAULT)
        if not HolidayOpsNavigation.getCurrentObject():
            self.destroyWindow()

    @uniprof.regionDecorator(label='ho_challenge_stories', scope='enter')
    def _initialize(self, *args, **kwargs):
        self.__blur = CachedBlur(blurRadius=0.3, enabled=True)
        self.__changeLayersVisibility(True, _CHANGE_LAYERS_VISIBILITY)
        self.__hoController.onStateChanged += self.__onEventStateChanged
        lsm = getLobbyStateMachine()
        lsm.connect(self.__objectObserver)
        self.__objectObserver.onObjectStateChanged += self.__onNavigation

    @uniprof.regionDecorator(label='ho_challenge_stories', scope='exit')
    def _finalize(self):
        g_eventBus.handleEvent(GladeVisibilityEvent(eventType=GladeVisibilityEvent.START_FADE_OUT), scope=EVENT_BUS_SCOPE.DEFAULT)
        g_eventBus.handleEvent(CelebrityStoriesEvent(eventType=CelebrityStoriesEvent.STORIES_VIEW_CLOSED, ctx={'justReceived': self.__justReceived}), scope=EVENT_BUS_SCOPE.DEFAULT)
        self.__changeLayersVisibility(False, _CHANGE_LAYERS_VISIBILITY)
        self.__hoController.onStateChanged -= self.__onEventStateChanged
        self.__objectObserver.onObjectStateChanged -= self.__onNavigation
        lsm = getLobbyStateMachine()
        lsm.disconnect(self.__objectObserver)
        self.__objectObserver.clear()
        self.__objectObserver = None
        if self.__blur is not None:
            self.__blur.fini()
            self.__blur = None
        super(ChallengeStoriesView, self)._finalize()
        return

    def __onEventStateChanged(self):
        if not self.__hoController.isEnabled():
            self.destroyWindow()
            event_dispatcher.showHangar()
        else:
            ChallengeState.goTo(instantly=True)

    def __onNavigation(self, _):
        self.destroyWindow()

    def __changeLayersVisibility(self, isHide, layers):
        lobby = self.__appLoader.getDefLobbyApp()
        if lobby:
            if isHide:
                lobby.containerManager.hideContainers(layers, time=0.3)
            else:
                lobby.containerManager.showContainers(layers, time=0.3)
            self.__appLoader.getApp().graphicsOptimizationManager.switchOptimizationEnabled(not isHide)


class ChallengeStoriesViewWindow(LobbyNotificationWindow):
    __slots__ = ()

    def __init__(self, level=None, justReceived=None, parent=None):
        super(ChallengeStoriesViewWindow, self).__init__(content=ChallengeStoriesView(level, justReceived), parent=parent, layer=WindowLayer.FULLSCREEN_WINDOW)
