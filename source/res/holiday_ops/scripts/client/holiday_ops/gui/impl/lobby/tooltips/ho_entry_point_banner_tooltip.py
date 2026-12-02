# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ho_entry_point_banner_tooltip.py
from __future__ import absolute_import
import copy
import typing
from frameworks.wulf import ViewSettings, ViewModel
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from gui.server_events.bonuses import splitBonuses
from helpers import dependency, time_utils
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_entry_point_banner_tooltip_model import HoEntryPointBannerTooltipModel
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getHOBonusPacker, packBonusModelAndTooltipData, getHOLevelUpBonusSortOrder
from holiday_ops.helpers.ho_level_helper import HolidayOpsAtmospherePresenter
from holiday_ops.helpers.holiday_ops_helper import IS_ROMAN_NUMBERS_ALLOWED, getHOGeneralConfig
from holiday_ops.skeletons.game_control import IHolidayOpsController
if typing.TYPE_CHECKING:
    from holiday_ops.helpers.ho_level_helper import LevelInfo

class HOEntryPointBannerTooltip(ViewImpl):
    __hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_entry_point_banner_tooltip())
        settings.model = HoEntryPointBannerTooltipModel()
        super(HOEntryPointBannerTooltip, self).__init__(settings)

    @property
    def viewModel(self):
        return super(HOEntryPointBannerTooltip, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        super(HOEntryPointBannerTooltip, self)._onLoading()
        with self.viewModel.transaction() as tx:
            tx.setIsRomanNumbersAllowed(IS_ROMAN_NUMBERS_ALLOWED)
            level = HolidayOpsAtmospherePresenter.getLevel()
            currentPoints, maxPoints = HolidayOpsAtmospherePresenter.getLevelProgress()
            tx.setLevel(level)
            tx.setCurrentPoints(currentPoints)
            tx.setMaxPoints(maxPoints)
            end = getHOGeneralConfig().getEventEndTime()
            now = time_utils.getServerUTCTime()
            tx.setTimeLeft(end - now)
            state = self._pickState(level, currentPoints)
            tx.setProgressionState(state)
            if state != HoEntryPointBannerTooltipModel.STATE_MAXED:
                self._fillRewards(tx, level + 1)

    def _pickState(self, level, currentPoints):
        if level <= 1 and currentPoints <= 0:
            return HoEntryPointBannerTooltipModel.STATE_INTRO
        return HoEntryPointBannerTooltipModel.STATE_MAXED if level >= HolidayOpsAtmospherePresenter.getMaxLevel() else HoEntryPointBannerTooltipModel.STATE_IN_PROGRESS

    def _fillRewards(self, tx, level):
        levelInfo = self.__hoController.getLevel(level)
        bonuses = copy.deepcopy(levelInfo.getBonuses())
        bonuses = splitBonuses(bonuses)
        bonuses.sort(key=getHOLevelUpBonusSortOrder)
        packBonusModelAndTooltipData(bonuses, tx.rewards, packer=getHOBonusPacker())
