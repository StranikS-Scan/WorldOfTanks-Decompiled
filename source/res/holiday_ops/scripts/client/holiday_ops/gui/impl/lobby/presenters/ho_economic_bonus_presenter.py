# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/presenters/ho_economic_bonus_presenter.py
from __future__ import absolute_import
from future.utils import viewitems
from CurrentVehicle import g_currentVehicle
from gui.impl.gen import R
from gui.impl.pub.view_component import ViewComponent
from gui.impl.wrappers.function_helpers import replaceNoneKwargsModel
from helpers import dependency
from holiday_ops.bonuses import isBonusApplicable, getXpBonusNameByID, EconomicBonusHelper, toPrettyCumulativeBonusValue
from holiday_ops.gui.ho_constants import SyncDataKeys
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.widgets.ho_economic_bonus_widget_model import HoEconomicBonusWidgetModel
from holiday_ops.gui.impl.lobby.popovers.ho_economic_bonus_popover import HOEconomicBonusPopover
from holiday_ops.gui.impl.lobby.states import AssignmentsState
from holiday_ops.gui.impl.lobby.tooltips.ho_economic_bonus_simple_tooltip import HOEconomicBonusSimpleTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_widget_bonus_tooltip import NyWidgetBonusTooltip
from holiday_ops.helpers.ho_level_helper import HolidayOpsAtmospherePresenter
from holiday_ops.skeletons.game_control import IHolidayOpsController, ICelebrityController
from skeletons.gui.impl import IGuiLoader
from skeletons.gui.shared import IItemsCache

class HOEconomicBonusPresenter(ViewComponent[HoEconomicBonusWidgetModel]):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __itemsCache = dependency.descriptor(IItemsCache)
    __celebrityController = dependency.descriptor(ICelebrityController)
    __guiLoader = dependency.descriptor(IGuiLoader)

    def __init__(self):
        super(HOEconomicBonusPresenter, self).__init__(model=HoEconomicBonusWidgetModel)

    @property
    def viewModel(self):
        return super(HOEconomicBonusPresenter, self).getViewModel()

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_widget_bonus_tooltip():
            return NyWidgetBonusTooltip()
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_economic_bonus_simple_tooltip():
            header = event.getArgument('header', '')
            body = event.getArgument('body', '')
            return HOEconomicBonusSimpleTooltip(header, body)
        return super(HOEconomicBonusPresenter, self).createToolTipContent(event, contentID)

    def createPopOverContent(self, event):
        return HOEconomicBonusPopover() if event.contentID == R.views.holiday_ops.mono.holiday_ops.popovers.ho_economic_bonus_popover() else super(HOEconomicBonusPresenter, self).createPopOverContent(event)

    def _getEvents(self):
        return ((self.__hoController.onDataUpdated, self.__onDataUpdated),
         (self.__hoController.onStateChanged, self.__updateBonusError),
         (self.__celebrityController.onCelebCompletedTokensUpdated, self.__onCelebCompletedTokensUpdated),
         (self.viewModel.onGoToAssignments, self.__onGoToAssignments),
         (g_currentVehicle.onChanged, self.__onCurrentVehicleChanged))

    def _onLoading(self, *args, **kwargs):
        super(HOEconomicBonusPresenter, self)._onLoading(*args, **kwargs)
        with self.viewModel.transaction() as model:
            self.__updateSelectedBonus(model)
            self.__updateBonusError(model=model)

    def __onGoToAssignments(self):
        if self.__hoController.isEnabled():
            AssignmentsState.goTo(instantly=True)

    def __onDataUpdated(self, keys, _):
        if SyncDataKeys.XP_BONUS_CHOICE in keys:
            with self.viewModel.transaction() as model:
                self.__updateSelectedBonus(model)

    def __onCurrentVehicleChanged(self):
        self.__updateBonusError()

    @replaceNoneKwargsModel
    def __updateBonusError(self, model=None):
        bonusError = isBonusApplicable(g_currentVehicle.item, HolidayOpsAtmospherePresenter.getLevel())
        model.setBonusError(bonusError)

    def __updateSelectedBonus(self, model):
        selectedBonusID = self.__itemsCache.items.festivity.getChosenXPBonus()
        selectedBonusName = getXpBonusNameByID(selectedBonusID)
        model.setSelectedBonusName(selectedBonusName)
        self.__onCelebCompletedTokensUpdated()

    def __onCelebCompletedTokensUpdated(self):
        with self.viewModel.transaction() as model:
            self.__updateEconomicBonusValues(model)

    def __updateEconomicBonusValues(self, model):
        selectedBonusID = self.__itemsCache.items.festivity.getChosenXPBonus()
        selectedBonusName = getXpBonusNameByID(selectedBonusID)
        bonuses = EconomicBonusHelper.getBonusesDataInventory()
        for bonusID, value in viewitems(bonuses):
            if bonusID == selectedBonusName:
                model.setSelectedBonusValue(toPrettyCumulativeBonusValue(value))
