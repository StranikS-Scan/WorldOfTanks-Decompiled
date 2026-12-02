# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/ho_factory.py
from __future__ import absolute_import
from holiday_ops.gui.game_control.ho_controller import HolidayOpsController
from holiday_ops.processor import CommandsProcessor
from holiday_ops.requester import HORequester
from holiday_ops_common.ho_constants import CurrentHOConstants
from skeletons.festivity_factory import IFestivityFactory

class HolidayOpsFactory(IFestivityFactory):

    def __init__(self):
        self.__requester = HORequester()
        self.__processor = CommandsProcessor()
        self.__controller = HolidayOpsController()
        self.__dataSyncKey = CurrentHOConstants.PDATA_KEY

    def getDataSyncKey(self):
        return self.__dataSyncKey

    def getRequester(self):
        return self.__requester

    def getProcessor(self):
        return self.__processor

    def getController(self):
        return self.__controller
