# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_main_widget_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_level_info import HoLevelInfo
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_main_widget_tooltip_model import HoMainWidgetTooltipModel
from holiday_ops.helpers.ho_level_helper import HolidayOpsAtmospherePresenter
from holiday_ops.helpers.holiday_ops_helper import IS_ROMAN_NUMBERS_ALLOWED
from holiday_ops.skeletons.game_control import IHolidayOpsController

class NyMainWidgetTooltip(ViewImpl):
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_main_widget_tooltip())
        settings.model = HoMainWidgetTooltipModel()
        super(NyMainWidgetTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(NyMainWidgetTooltip, self).getViewModel()

    def _getEvents(self):
        return ((self.__hoController.onStateChanged, self.__onStateChanged),)

    def __onStateChanged(self):
        if not self.__hoController.isEnabled():
            self.destroyWindow()

    def _onLoading(self, *args, **kwargs):
        super(NyMainWidgetTooltip, self)._onLoading(*args, **kwargs)
        level = HolidayOpsAtmospherePresenter.getLevel()
        currentPoints, toPoints = HolidayOpsAtmospherePresenter.getLevelProgress()
        with self.viewModel.transaction() as model:
            model.setCurrentLevel(level)
            model.setCurrentPoints(currentPoints)
            model.setToPoints(toPoints)
            model.setIsRomanNumbersAllowed(IS_ROMAN_NUMBERS_ALLOWED)
            self.__updateLevels(model)

    @staticmethod
    def __updateLevels(model):
        levels = model.getLevels()
        levels.clear()
        atmosphereLimits = HolidayOpsAtmospherePresenter.getAtmosphereLevelLimits()
        maxLevel = len(atmosphereLimits)
        for level, limit in enumerate(atmosphereLimits):
            levelInfo = HoLevelInfo()
            nextLevel = level + 1
            finalPoints = atmosphereLimits[nextLevel] - 1 if nextLevel < maxLevel else limit
            levelInfo.setLevel(nextLevel)
            levelInfo.setInitialPoints(limit)
            levelInfo.setFinalPoints(finalPoints)
            levels.addViewModel(levelInfo)

        levels.invalidate()
