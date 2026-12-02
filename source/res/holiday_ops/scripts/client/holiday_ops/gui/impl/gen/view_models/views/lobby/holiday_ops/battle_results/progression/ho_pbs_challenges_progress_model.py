# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/battle_results/progression/ho_pbs_challenges_progress_model.py
from frameworks.wulf import Array, ViewModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.battle_results.progression.ho_pbs_stage_progress_model import HoPbsStageProgressModel

class HoPbsChallengesProgressModel(ViewModel):
    __slots__ = ('onNavigate',)
    PATH = 'coui://holiday_ops/gui/gameface/_dist/production/mono/plugins/holiday_ops/ho_challenge/ho_challenge.js'

    def __init__(self, properties=1, commands=1):
        super(HoPbsChallengesProgressModel, self).__init__(properties=properties, commands=commands)

    def getStages(self):
        return self._getArray(0)

    def setStages(self, value):
        self._setArray(0, value)

    @staticmethod
    def getStagesType():
        return HoPbsStageProgressModel

    def _initialize(self):
        super(HoPbsChallengesProgressModel, self)._initialize()
        self._addArrayProperty('stages', Array())
        self.onNavigate = self._addCommand('onNavigate')
