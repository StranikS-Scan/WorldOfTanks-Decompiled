# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/gui/impl/gen/view_models/views/lobby/post_battle/score_player_model.py
from grinch.gui.impl.gen.view_models.views.battle.grinch_player_model import VehicleTypeEnum
from frameworks.wulf import ViewModel

class ScorePlayerModel(ViewModel):
    __slots__ = ()

    def __init__(self, properties=11, commands=0):
        super(ScorePlayerModel, self).__init__(properties=properties, commands=commands)

    def getPlatoon(self):
        return self._getNumber(0)

    def setPlatoon(self, value):
        self._setNumber(0, value)

    def getIsPlayerPlatoon(self):
        return self._getBool(1)

    def setIsPlayerPlatoon(self, value):
        self._setBool(1, value)

    def getVehicle(self):
        return VehicleTypeEnum(self._getString(2))

    def setVehicle(self, value):
        self._setString(2, value.value)

    def getName(self):
        return self._getString(3)

    def setName(self, value):
        self._setString(3, value)

    def getScore(self):
        return self._getNumber(4)

    def setScore(self, value):
        self._setNumber(4, value)

    def getIsCurrentPlayer(self):
        return self._getBool(5)

    def setIsCurrentPlayer(self, value):
        self._setBool(5, value)

    def getIsSelectedPlayer(self):
        return self._getBool(6)

    def setIsSelectedPlayer(self, value):
        self._setBool(6, value)

    def getDatabaseID(self):
        return self._getNumber(7)

    def setDatabaseID(self, value):
        self._setNumber(7, value)

    def getIsFriend(self):
        return self._getBool(8)

    def setIsFriend(self, value):
        self._setBool(8, value)

    def getIsBlocked(self):
        return self._getBool(9)

    def setIsBlocked(self, value):
        self._setBool(9, value)

    def getCanInviteToPlatoon(self):
        return self._getBool(10)

    def setCanInviteToPlatoon(self, value):
        self._setBool(10, value)

    def _initialize(self):
        super(ScorePlayerModel, self)._initialize()
        self._addNumberProperty('platoon', 0)
        self._addBoolProperty('isPlayerPlatoon', False)
        self._addStringProperty('vehicle', VehicleTypeEnum.LIGHTTANK.value)
        self._addStringProperty('name', '')
        self._addNumberProperty('score', 0)
        self._addBoolProperty('isCurrentPlayer', False)
        self._addBoolProperty('isSelectedPlayer', False)
        self._addNumberProperty('databaseID', 0)
        self._addBoolProperty('isFriend', False)
        self._addBoolProperty('isBlocked', False)
        self._addBoolProperty('canInviteToPlatoon', False)
