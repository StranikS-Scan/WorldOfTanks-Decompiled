# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ny_economic_bonus_tooltip.py
from __future__ import absolute_import
from future.utils import viewitems
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from holiday_ops.bonuses import getBonusTokensDependencies, EconomicBonusHelper, toPrettyCumulativeBonusValue, toPrettySingleBonusValue
from holiday_ops.gui.ho_constants import GuestsQuestsTokens
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_economic_bonus_model import HoEconomicBonusModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_economic_bonus_tooltip_model import HoEconomicBonusTooltipModel
from holiday_ops.helpers.celebrity_quests_helpers import GuestsQuestsConfigHelper

class NyEconomicBonusTooltip(ViewImpl):

    def __init__(self, isMaxBonus, index, guestName):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_economic_bonus_tooltip())
        settings.model = HoEconomicBonusTooltipModel()
        super(NyEconomicBonusTooltip, self).__init__(settings)
        self.__isMaxBonus = isMaxBonus
        self.__index = index
        self.__guestName = guestName

    @property
    def viewModel(self):
        return super(NyEconomicBonusTooltip, self).getViewModel()

    def _onLoading(self, *args, **kwargs):
        super(NyEconomicBonusTooltip, self)._onLoading()
        dependenciesTokens = getBonusTokensDependencies()
        totalQuests = len(GuestsQuestsConfigHelper.getQuestsWithRewards(dependenciesTokens))
        with self.viewModel.transaction() as model:
            self.__updateEconomicBonus(model)
            model.setIsMaxBonus(self.__isMaxBonus)
            model.setTotalQuestsQuantity(totalQuests)

    def __updateEconomicBonus(self, model):
        if self.__isMaxBonus:
            bonusesData = EconomicBonusHelper.getMaxBonuses()
            prittyFn = toPrettyCumulativeBonusValue
        elif self.__index >= -1:
            dependency = GuestsQuestsTokens.getGuestCompletedTokenName(self.__guestName)
            bonusesData = EconomicBonusHelper.getBonusesDataByToken(dependency, self.__index)
            prittyFn = toPrettySingleBonusValue
        else:
            bonusesData = EconomicBonusHelper.getBonusesDataInventory()
            prittyFn = toPrettyCumulativeBonusValue
        eBonuses = model.getEconomicBonuses()
        for bName, value in viewitems(bonusesData):
            bonus = HoEconomicBonusModel()
            bonus.setBonusName(bName)
            bonus.setBonusValue(prittyFn(value))
            eBonuses.addViewModel(bonus)

        eBonuses.invalidate()
