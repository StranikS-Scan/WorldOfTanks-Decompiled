# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/ho_customization_objects_helper.py
from __future__ import absolute_import
import logging
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common.ho_constants import TOY_OBJECTS_IDS_BY_NAME
from helpers import dependency
from holiday_ops_common.configs.objects_config import ObjectsConfig
_logger = logging.getLogger(__name__)

class CustomizationObjectsHelper(object):
    __hoController = dependency.descriptor(IHolidayOpsController)

    def onLobbyInited(self):
        pass

    def clear(self):
        pass

    def getLevel(self, objectName):
        objectLevels = self.__hoController.requester.getObjectsLevels()
        if not objectLevels:
            _logger.warning('Objects has not been initialized or has been cleared')
            return 0
        else:
            level = objectLevels[TOY_OBJECTS_IDS_BY_NAME[objectName]]
            if level is None:
                _logger.error('Can not find object level for object %s', objectName)
                return 0
            return level

    def getConfig(self):
        return self.__hoController.serverSettings.getObjectsConfig()

    def isMaxLevel(self, objectID, level):
        config = self.getConfig()
        objDescriptor = config.getObjectByID(objectID)
        return objDescriptor.getNextLevel(level) is None
