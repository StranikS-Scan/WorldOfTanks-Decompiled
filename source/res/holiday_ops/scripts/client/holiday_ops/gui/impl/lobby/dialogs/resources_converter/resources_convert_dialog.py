# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/dialogs/resources_converter/resources_convert_dialog.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resource_model import HoResourceModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.dialogs.resources_converter.resources_convert_dialog_model import ResourcesConvertDialogModel
from gui.impl.lobby.dialogs.full_screen_dialog_view import FullScreenDialogBaseView
from holiday_ops.gui.impl.lobby.tooltips.resource_tooltip import ResourceTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_market_lack_the_res_tooltip import NyMarketLackTheResTooltip
from helpers import dependency
from holiday_ops.gui.ho_constants import RESOURCES_ORDER
from holiday_ops.skeletons.game_control import IHolidayOpsController
from skeletons.gui.game_control import IWalletController
from gui.impl.pub.dialog_window import DialogButtons

class ResourcesConvertDialogView(FullScreenDialogBaseView):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __wallet = dependency.descriptor(IWalletController)
    __slots__ = ('__fromResourceType',)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.dialogs.converter.resources_convert_dialog())
        settings.args = args
        settings.kwargs = kwargs
        settings.model = ResourcesConvertDialogModel()
        self.__fromResourceType = ''
        super(ResourcesConvertDialogView, self).__init__(settings)

    @property
    def viewModel(self):
        return super(ResourcesConvertDialogView, self).getViewModel()

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_tooltip():
            resourceType = event.getArgument('type')
            return ResourceTooltip(resourceType)
        return NyMarketLackTheResTooltip(str(event.getArgument('resourceType')), int(event.getArgument('price'))) if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_market_lack_the_res_tooltip() else super(ResourcesConvertDialogView, self).createToolTipContent(event, contentID)

    def _onLoading(self, fromResourceType, fromValue, toResourceType, toValue, *args, **kwargs):
        super(ResourcesConvertDialogView, self)._onLoaded(args, kwargs)
        self.__fromResourceType = fromResourceType
        self.viewModel.onAccept += self._onAccept
        self.viewModel.onCancel += self._onCancel
        self.__hoController.currencies.onBalanceUpdated += self.__onBalanceUpdated
        self.__wallet.onWalletStatusChanged += self.__onWalletChanged
        self.__updateBalance()
        with self.viewModel.transaction() as model:
            model.resourceFrom.setType(fromResourceType)
            model.resourceFrom.setValue(fromValue)
            model.resourceTo.setType(toResourceType)
            model.resourceTo.setValue(toValue)
            model.setIsWalletAvailable(self.__wallet.isAvailable)

    def _finalize(self):
        self.viewModel.onAccept -= self._onAccept
        self.viewModel.onCancel -= self._onCancel
        self.__wallet.onWalletStatusChanged -= self.__onWalletChanged
        self.__hoController.currencies.onBalanceUpdated -= self.__onBalanceUpdated
        super(ResourcesConvertDialogView, self)._finalize()

    def _onAccept(self):
        self._setResult(DialogButtons.SUBMIT)

    def _onCancel(self):
        self._setResult(DialogButtons.CANCEL)

    def __onBalanceUpdated(self):
        self.__updateBalance()

    def __updateBalance(self):
        with self.viewModel.transaction() as model:
            resources = model.getResources()
            resources.clear()
            for resource in RESOURCES_ORDER:
                amount = self.__hoController.currencies.getResourceBalance(resource.value)
                resourceModel = HoResourceModel()
                resourceModel.setType(resource.value)
                resourceModel.setValue(amount)
                resources.addViewModel(resourceModel)

            resources.invalidate()

    def __onWalletChanged(self, _):
        if self.__fromResourceType:
            self.viewModel.setIsWalletAvailable(self.__wallet.isAvailable)
