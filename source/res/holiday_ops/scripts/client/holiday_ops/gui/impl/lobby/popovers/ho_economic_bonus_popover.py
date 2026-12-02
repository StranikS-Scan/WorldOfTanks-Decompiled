# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/popovers/ho_economic_bonus_popover.py
from __future__ import absolute_import
from builtins import str
from future.utils import viewitems
from frameworks.wulf import ViewSettings
from gui.impl.gen.resources import R
from gui.impl.pub import PopOverViewImpl
from helpers import dependency
from holiday_ops.bonuses import EconomicBonusHelper, getXpBonusNameByID, toPrettyCumulativeBonusValue, getXpBonusIDbyName
from holiday_ops.gui.ho_constants import SyncDataKeys
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_economic_bonus_model import HoEconomicBonusModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.popovers.ho_economic_bonus_popover_model import HoEconomicBonusPopoverModel
from holiday_ops.gui.impl.lobby.tooltips.ho_economic_bonus_simple_tooltip import HOEconomicBonusSimpleTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_widget_bonus_tooltip import NyWidgetBonusTooltip
from holiday_ops.skeletons.game_control import IHolidayOpsController
from skeletons.gui.shared import IItemsCache
from skeletons.gui.system_messages import ISystemMessages

class HOEconomicBonusPopover(PopOverViewImpl):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __systemMessages = dependency.descriptor(ISystemMessages)
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.popovers.ho_economic_bonus_popover())
        settings.model = HoEconomicBonusPopoverModel()
        super(HOEconomicBonusPopover, self).__init__(settings)

    @property
    def viewModel(self):
        return super(HOEconomicBonusPopover, self).getViewModel()

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_widget_bonus_tooltip():
            return NyWidgetBonusTooltip()
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_economic_bonus_simple_tooltip():
            header = event.getArgument('header', '')
            body = event.getArgument('body', '')
            return HOEconomicBonusSimpleTooltip(header, body)
        return super(HOEconomicBonusPopover, self).createToolTipContent(event, contentID)

    def _onLoading(self, *args, **kwargs):
        super(HOEconomicBonusPopover, self)._onLoading(*args, **kwargs)
        with self.viewModel.transaction() as model:
            self.__updateEconomicBonus(model)
            self.__updateSelectedBonus(model)

    def _getEvents(self):
        return ((self.__hoController.onDataUpdated, self.__onDataUpdated), (self.__hoController.onStateChanged, self.__onEventStateChanged), (self.viewModel.onSelectBonus, self.__onSelectBonus))

    def __onDataUpdated(self, keys, _):
        if SyncDataKeys.XP_BONUS_CHOICE in keys:
            with self.viewModel.transaction() as model:
                self.__updateSelectedBonus(model)

    @staticmethod
    def __updateEconomicBonus(model):
        bonuses = EconomicBonusHelper.getBonusesDataInventory()
        economicBonuses = model.getEconomicBonuses()
        economicBonuses.clear()
        for bonusID, value in viewitems(bonuses):
            bonus = HoEconomicBonusModel()
            bonus.setBonusName(bonusID)
            bonus.setBonusValue(toPrettyCumulativeBonusValue(value))
            economicBonuses.addViewModel(bonus)

        economicBonuses.invalidate()

    def __onSelectBonus(self, args):
        bonusName = str(args['bonusName'])
        selectedBonusID = getXpBonusIDbyName(bonusName)
        if selectedBonusID is not None:
            self.__hoController.chooseXPBonus(selectedBonusID)
        return

    def __updateSelectedBonus(self, model):
        selectedBonusID = self.__itemsCache.items.festivity.getChosenXPBonus()
        model.setSelectedBonusName(getXpBonusNameByID(selectedBonusID))

    def __onEventStateChanged(self):
        if not self.__hoController.isEnabled():
            self.destroyWindow()
