# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/challenge/ho_challenge.py
from __future__ import absolute_import
import logging
import typing
import weakref
from collections import namedtuple
from functools import partial
import BigWorld
import CGF
from future.utils import viewvalues
from cgf_components.hangar_camera_manager import HangarCameraSystem
from gui.Scaleform.lobby_entry import getLobbyStateMachine
from helpers import dependency
from holiday_ops.gui.ho_constants import HOWidgetTopMenu, HOTabBarChallengeView as TabBarNames
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_model import HoChallengeModel, ChallengeViewStates
from holiday_ops.gui.impl.lobby.ho_selectable_logic_presenter import HOSelectableLogicPresenter
from holiday_ops.gui.impl.lobby.ho_sidebar_component import ViewWithSidebarStateObserver
from holiday_ops.gui.impl.lobby.scene_rotatable_view import SceneRotatableView
from holiday_ops.gui.impl.lobby.states import ChallengeState
from holiday_ops.helpers.holiday_ops_helper import hoCreateToolTipContentDecorator
from holiday_ops.skeletons.game_control import ICelebritySceneController
from skeletons.gui.shared.utils import IHangarSpace
if typing.TYPE_CHECKING:
    from typing import Dict, Optional, List
    from frameworks.wulf.view.submodel_presenter import SubModelPresenter
_logger = logging.getLogger(__name__)
_SubViewInfo = namedtuple('_SubViewInfo', ('uiID', 'presenter'))
_CAMERA_LANDING_TIMEOUT = 2.0

class _PresentersMap(object):

    def __init__(self, mainView):
        self.__presentersCache = {}
        self.__mainView = weakref.proxy(mainView)
        self.__loadersMap = self.__makeLoadersMap()

    def presenterValues(self):
        return viewvalues(self.__presentersCache)

    def clear(self):
        for view in viewvalues(self.__presentersCache):
            view.presenter.clear()

        self.__presentersCache.clear()
        self.__loadersMap.clear()
        self.__mainView = None
        return

    def __getitem__(self, item):
        if item not in self.__presentersCache:
            self.__tryToLoadPresenter(item)
        return self.__presentersCache.get(item, None)

    def __tryToLoadPresenter(self, key):
        if key in self.__loadersMap:
            self.__presentersCache[key] = self.__loadersMap[key]()

    def __makeLoadersMap(self):
        return {TabBarNames.TOURNAMENT: partial(self.__makeSubView, ChallengeViewStates.TOURNAMENT, self.__loadTournament),
         TabBarNames.TOURNAMENT_COMPLETED: partial(self.__makeSubView, ChallengeViewStates.COMPLETED, self.__loadTournamentCompleted),
         TabBarNames.GUEST_A: partial(self.__makeSubView, ChallengeViewStates.GUESTA, self.__loadGuestA),
         TabBarNames.SACK_OWNER: partial(self.__makeSubView, ChallengeViewStates.SACKOWNER, self.__loadSackOwner),
         TabBarNames.HEADQUARTERS: partial(self.__makeSubView, ChallengeViewStates.HEADQUARTERS, self.__loadHeadquarters)}

    def __loadTournament(self):
        from holiday_ops.gui.impl.lobby.challenge.challenge_tournament import ChallengeTournament
        return ChallengeTournament(self.__mainView.viewModel.tournamentCelebrityModel, self.__mainView)

    def __loadTournamentCompleted(self):
        from holiday_ops.gui.impl.lobby.challenge.challenge_tournament_completed import ChallengeTournamentCompleted
        return ChallengeTournamentCompleted(self.__mainView.viewModel.completedModel, self.__mainView)

    def __loadGuestA(self):
        from holiday_ops.gui.impl.lobby.challenge.challenge_guest import ChallengeGuest
        return ChallengeGuest(self.__mainView.viewModel.questsCelebrityModel, self.__mainView)

    def __loadSackOwner(self):
        from holiday_ops.gui.impl.lobby.challenge.challenge_sack_owner import ChallengeSackOwner
        return ChallengeSackOwner(self.__mainView.viewModel.sackOwnerModel, self.__mainView)

    def __loadHeadquarters(self):
        from holiday_ops.gui.impl.lobby.challenge.challenge_headquarters import ChallengeHeadquarters
        return ChallengeHeadquarters(self.__mainView.viewModel.challengeOfficeModel, self.__mainView)

    @staticmethod
    def __makeSubView(viewAlias, loader):
        return _SubViewInfo(viewAlias, loader())


class HolidayOpsChallenge(SceneRotatableView, HOSelectableLogicPresenter):
    __celebrityController = dependency.descriptor(ICelebritySceneController)
    __hangarSpace = dependency.descriptor(IHangarSpace)

    def __init__(self, viewModel, parentView, *args, **kwargs):
        super(HolidayOpsChallenge, self).__init__(viewModel, parentView, *args, **kwargs)
        self.__currentSubViewID = None
        self.__switchingSubViewID = None
        self.__stateObserver = None
        self.__contentPresentersMap = None
        self.__landingCameraManager = None
        self.__landingTimeoutID = None
        return

    @property
    def viewModel(self):
        return self.getViewModel()

    @hoCreateToolTipContentDecorator
    def createToolTipContent(self, event, contentID):
        viewInfo = self.__getCurrentSubViewInfo()
        return viewInfo.presenter.createToolTipContent(event, contentID) if viewInfo else super(HolidayOpsChallenge, self).createToolTipContent(event, contentID)

    def createToolTip(self, event):
        viewInfo = self.__getCurrentSubViewInfo()
        return viewInfo.presenter.createToolTip(event) if viewInfo else super(HolidayOpsChallenge, self).createToolTip(event)

    def initialize(self, *args, **kwargs):
        self.__contentPresentersMap = _PresentersMap(self)
        self.__stateObserver = ViewWithSidebarStateObserver(ChallengeState)
        super(HolidayOpsChallenge, self).initialize(*args, **kwargs)
        lsm = getLobbyStateMachine()
        lsm.connect(self.__stateObserver)
        viewInfo = self.__contentPresentersMap[TabBarNames.TOURNAMENT]
        self.viewModel.setViewState(viewInfo.uiID)

    def finalize(self):
        self.__stopWaitingForCameraLanding()
        super(HolidayOpsChallenge, self).finalize()
        lsm = getLobbyStateMachine()
        lsm.disconnect(self.__stateObserver)
        self.__stateObserver.clear()
        self.__stateObserver = None
        viewInfo = self.__getCurrentSubViewInfo()
        if viewInfo:
            viewInfo.presenter.finalize()
        self.__currentSubViewID = None
        self.__contentPresentersMap.clear()
        self.__contentPresentersMap = None
        return

    def _getCallbacks(self):
        return tuple()

    def _getEvents(self):
        events = super(HolidayOpsChallenge, self)._getEvents()
        return events + ((self.__stateObserver.onSidebarSelected, self.__onSideBarSelected), (self.__celebrityController.onQuestsUpdated, self.__onQuestsUpdated), (self.viewModel.onUpdateContentModel, self.__onUpdateContent))

    def __onSideBarSelected(self, tabName, menuName):
        if menuName != HOWidgetTopMenu.CHALLENGE:
            return
        self.__switchingSubViewID = tabName
        self.viewModel.setIsTabSwitching(True)

    def __onUpdateContent(self):
        if self.__switchingSubViewID is not None:
            cameraManager = CGF.getSystem(self.__hangarSpace.spaceID, HangarCameraSystem)
            if cameraManager and cameraManager.isCameraSwitching():
                self.__waitForCameraLanding(cameraManager)
                return
        self.__applySwitchingSubView()
        return

    def __applySwitchingSubView(self):
        if self.__switchingSubViewID is not None:
            self.__switchSubView(self.__switchingSubViewID)
        self.__switchingSubViewID = None
        self.viewModel.setIsTabSwitching(False)
        return

    def __waitForCameraLanding(self, cameraManager):
        if self.__landingCameraManager is not None:
            return
        else:
            self.__landingCameraManager = cameraManager
            cameraManager.onCameraSwitched += self.__onCameraLanded
            self.__landingTimeoutID = BigWorld.callback(_CAMERA_LANDING_TIMEOUT, self.__onCameraLandingTimeout)
            return

    def __stopWaitingForCameraLanding(self):
        if self.__landingTimeoutID is not None:
            BigWorld.cancelCallback(self.__landingTimeoutID)
            self.__landingTimeoutID = None
        if self.__landingCameraManager is not None:
            self.__landingCameraManager.onCameraSwitched -= self.__onCameraLanded
            self.__landingCameraManager = None
        return

    def __onCameraLanded(self, _):
        if self.__landingCameraManager.isCameraSwitching():
            return
        self.__stopWaitingForCameraLanding()
        self.__applySwitchingSubView()

    def __onCameraLandingTimeout(self):
        self.__landingTimeoutID = None
        self.__stopWaitingForCameraLanding()
        self.__applySwitchingSubView()
        return

    def __switchSubView(self, tabName, *args, **kwargs):
        if tabName == TabBarNames.TOURNAMENT and self.__celebrityController.isChallengeCompleted:
            tabName = TabBarNames.TOURNAMENT_COMPLETED
        if self.__currentSubViewID == tabName:
            return
        else:
            viewInfo = self.__contentPresentersMap[tabName]
            if viewInfo is None:
                return
            view = self.__getCurrentSubViewInfo()
            if view:
                view.presenter.finalize()
            self.__initializeSubView(viewInfo.presenter, tabName, *args, **kwargs)
            self.__currentSubViewID = tabName
            self.viewModel.setViewState(viewInfo.uiID)
            self.isMoveSpaceEnable(True)
            return

    def __getCurrentSubViewInfo(self):
        return self.__contentPresentersMap[self.__currentSubViewID]

    @staticmethod
    def __initializeSubView(subView, tabName, *args, **kwargs):
        kwargs.setdefault('ctx', {}).update({'tabName': tabName})
        subView.initialize(*args, **kwargs)

    def __onQuestsUpdated(self):
        if self.__currentSubViewID == TabBarNames.TOURNAMENT and self.__celebrityController.isChallengeCompleted:
            self.__switchSubView(TabBarNames.TOURNAMENT_COMPLETED)
