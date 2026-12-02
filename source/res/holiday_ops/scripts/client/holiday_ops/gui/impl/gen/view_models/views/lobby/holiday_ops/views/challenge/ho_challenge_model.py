# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/challenge/ho_challenge_model.py
from enum import Enum
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.base.ho_scene_rotatable_view import HoSceneRotatableView
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_completed_model import HoChallengeCompletedModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_office_model import HoChallengeOfficeModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_sack_owner_model import HoChallengeSackOwnerModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_quests_celebrity_model import HoQuestsCelebrityModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_tournament_celebrity_model import HoTournamentCelebrityModel

class ChallengeViewStates(Enum):
    TOURNAMENT = 'tournament'
    GUESTA = 'guestA'
    SACKOWNER = 'sackOwner'
    COMPLETED = 'completed'
    HEADQUARTERS = 'headquarters'
    ADVANCED = 'advanced'


class HoChallengeModel(HoSceneRotatableView):
    __slots__ = ('onUpdateContentModel',)

    def __init__(self, properties=9, commands=3):
        super(HoChallengeModel, self).__init__(properties=properties, commands=commands)

    @property
    def tournamentCelebrityModel(self):
        return self._getViewModel(1)

    @staticmethod
    def getTournamentCelebrityModelType():
        return HoTournamentCelebrityModel

    @property
    def questsCelebrityModel(self):
        return self._getViewModel(2)

    @staticmethod
    def getQuestsCelebrityModelType():
        return HoQuestsCelebrityModel

    @property
    def challengeOfficeModel(self):
        return self._getViewModel(3)

    @staticmethod
    def getChallengeOfficeModelType():
        return HoChallengeOfficeModel

    @property
    def completedModel(self):
        return self._getViewModel(4)

    @staticmethod
    def getCompletedModelType():
        return HoChallengeCompletedModel

    @property
    def sackOwnerModel(self):
        return self._getViewModel(5)

    @staticmethod
    def getSackOwnerModelType():
        return HoChallengeSackOwnerModel

    def getViewState(self):
        return ChallengeViewStates(self._getString(6))

    def setViewState(self, value):
        self._setString(6, value.value)

    def getIsDiscountPopoverOpened(self):
        return self._getBool(7)

    def setIsDiscountPopoverOpened(self, value):
        self._setBool(7, value)

    def getIsTabSwitching(self):
        return self._getBool(8)

    def setIsTabSwitching(self, value):
        self._setBool(8, value)

    def _initialize(self):
        super(HoChallengeModel, self)._initialize()
        self._addViewModelProperty('tournamentCelebrityModel', HoTournamentCelebrityModel())
        self._addViewModelProperty('questsCelebrityModel', HoQuestsCelebrityModel())
        self._addViewModelProperty('challengeOfficeModel', HoChallengeOfficeModel())
        self._addViewModelProperty('completedModel', HoChallengeCompletedModel())
        self._addViewModelProperty('sackOwnerModel', HoChallengeSackOwnerModel())
        self._addStringProperty('viewState')
        self._addBoolProperty('isDiscountPopoverOpened', False)
        self._addBoolProperty('isTabSwitching', False)
        self.onUpdateContentModel = self._addCommand('onUpdateContentModel')
