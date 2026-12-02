# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/battle_results/progression/ho_pbs_stage_progress_model.py
from frameworks.wulf import Array, ViewModel
from gui.impl.gen.view_models.common.missions.bonuses.bonus_model import BonusModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.battle_results.progression.ho_pbs_quest_progress_model import HoPbsQuestProgressModel

class HoPbsStageProgressModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=2, commands=0):
        super(HoPbsStageProgressModel, self).__init__(properties=properties, commands=commands)

    def getBonuses(self):
        return self._getArray(0)

    def setBonuses(self, value):
        self._setArray(0, value)

    @staticmethod
    def getBonusesType():
        return BonusModel

    def getQuests(self):
        return self._getArray(1)

    def setQuests(self, value):
        self._setArray(1, value)

    @staticmethod
    def getQuestsType():
        return HoPbsQuestProgressModel

    def _initialize(self):
        super(HoPbsStageProgressModel, self)._initialize()
        self._addArrayProperty('bonuses', Array())
        self._addArrayProperty('quests', Array())
