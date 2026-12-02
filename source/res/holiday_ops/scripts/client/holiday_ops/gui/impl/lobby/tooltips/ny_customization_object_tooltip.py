# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_customization_object_tooltip.py
from __future__ import absolute_import
from future.utils import viewitems
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency, time_utils
from holiday_ops.gui.ho_constants import HOObjects
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_customization_object_tooltip_model import HoCustomizationObjectTooltipModel, ResourceCollectState
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.glade.levelup_price_model import LevelupPriceModel
from holiday_ops.helpers.ho_resource_collecting_helper import getAvgResourcesByCollecting, getCollectingCooldownTime, isCollectingAvailable
from holiday_ops.helpers.holiday_ops_helper import getHOGeneralConfig
from holiday_ops.skeletons.game_control import IHolidayOpsController

class NyCustomizationObjectTooltip(ViewImpl):
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, objectName):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_customization_object_tooltip())
        settings.model = HoCustomizationObjectTooltipModel()
        self.__objectName = objectName
        super(NyCustomizationObjectTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyCustomizationObjectTooltip, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        with self.viewModel.transaction() as model:
            model.setObjectName(self.__objectName)
            if self.__objectName in HOObjects.UPGRADABLE_GROUP:
                self.__fillAdditionalData(model)
            elif self.__objectName == HOObjects.RESOURCES:
                self.__fillResourceData(model)

    def __fillAdditionalData(self, model):
        currentLevel = self.__hoController.customizationObjects.getLevel(self.__objectName)
        objectsConfig = self.__hoController.customizationObjects.getConfig()
        nextLevelDescr = objectsConfig.getObjectByID(self.__objectName).getNextLevel(currentLevel)
        maxLevel = len(objectsConfig.getObjectByID(self.__objectName).getLevels()) - 1
        model.setCurrentLevel(currentLevel)
        model.setMaxLevel(maxLevel)
        pricesModel = model.price
        pricesModel.clearItems()
        if nextLevelDescr:
            for currency, count in viewitems(nextLevelDescr.getLevelPrice()):
                priceItem = LevelupPriceModel()
                priceItem.setCurrency(currency)
                priceItem.setValue(count)
                pricesModel.addViewModel(priceItem)

        pricesModel.invalidate()

    def __fillResourceData(self, model):
        model.setResourceBaseCollectAmount(getAvgResourcesByCollecting(forceExtraCollect=False))
        model.setResourceExtraCollectAmount(getAvgResourcesByCollecting(forceExtraCollect=True))
        model.setResourceCollectState(self.__getState())

    @staticmethod
    def __getState():
        cooldownTime = getCollectingCooldownTime()
        eventEndTimeTill = getHOGeneralConfig().getEventEndTime() - time_utils.getServerUTCTime()
        if isCollectingAvailable():
            return ResourceCollectState.AVAILABLE
        return ResourceCollectState.FINISHED if cooldownTime > eventEndTimeTill else ResourceCollectState.COLLECTED
