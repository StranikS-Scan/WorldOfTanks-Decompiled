# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/challenge/ho_challenge_office_model.py
from frameworks.wulf import Array, ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_action_model import HoChallengeActionModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_story_model import HoChallengeStoryModel

class HoChallengeOfficeModel(ViewModel):
    __slots__ = ('onStartAction', 'onShowStory')

    def __init__(self, properties=2, commands=2):
        super(HoChallengeOfficeModel, self).__init__(properties=properties, commands=commands)

    def getActions(self):
        return self._getArray(0)

    def setActions(self, value):
        self._setArray(0, value)

    @staticmethod
    def getActionsType():
        return HoChallengeActionModel

    def getStories(self):
        return self._getArray(1)

    def setStories(self, value):
        self._setArray(1, value)

    @staticmethod
    def getStoriesType():
        return HoChallengeStoryModel

    def _initialize(self):
        super(HoChallengeOfficeModel, self)._initialize()
        self._addArrayProperty('actions', Array())
        self._addArrayProperty('stories', Array())
        self.onStartAction = self._addCommand('onStartAction')
        self.onShowStory = self._addCommand('onShowStory')
