# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/battle_results/progression/ho_pbs_quest_progress_model.py
from frameworks.wulf import ViewModel

class HoPbsQuestProgressModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=6, commands=0):
        super(HoPbsQuestProgressModel, self).__init__(properties=properties, commands=commands)

    def getTotalProgress(self):
        return self._getNumber(0)

    def setTotalProgress(self, value):
        self._setNumber(0, value)

    def getEarned(self):
        return self._getNumber(1)

    def setEarned(self, value):
        self._setNumber(1, value)

    def getCurrentProgress(self):
        return self._getNumber(2)

    def setCurrentProgress(self, value):
        self._setNumber(2, value)

    def getDescription(self):
        return self._getString(3)

    def setDescription(self, value):
        self._setString(3, value)

    def getIconKey(self):
        return self._getString(4)

    def setIconKey(self, value):
        self._setString(4, value)

    def getIsCumulative(self):
        return self._getBool(5)

    def setIsCumulative(self, value):
        self._setBool(5, value)

    def _initialize(self):
        super(HoPbsQuestProgressModel, self)._initialize()
        self._addNumberProperty('totalProgress', 0)
        self._addNumberProperty('earned', 0)
        self._addNumberProperty('currentProgress', 0)
        self._addStringProperty('description', '')
        self._addStringProperty('iconKey', '')
        self._addBoolProperty('isCumulative', False)
