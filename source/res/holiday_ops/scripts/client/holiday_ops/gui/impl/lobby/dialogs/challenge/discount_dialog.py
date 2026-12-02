# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/dialogs/challenge/discount_dialog.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.dialogs.challenge.discount_dialog_model import DiscountDialogModel
from gui.impl.lobby.dialogs.full_screen_dialog_view import FullScreenDialogBaseView
from gui.impl.pub.dialog_window import DialogButtons

class DiscountDialogView(FullScreenDialogBaseView):
    __slots__ = ()

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.dialogs.challenge.discount_dialog())
        settings.args = args
        settings.kwargs = kwargs
        settings.model = DiscountDialogModel()
        super(DiscountDialogView, self).__init__(settings)

    @property
    def viewModel(self):
        return super(DiscountDialogView, self).getViewModel()

    def _onLoading(self, vehicle, discountValue, *args, **kwargs):
        super(DiscountDialogView, self)._onLoading(*args, **kwargs)
        with self.viewModel.transaction() as tx:
            tx.vehicleInfo.setIsElite(vehicle.isElite)
            tx.vehicleInfo.setVehicleName(vehicle.shortUserName)
            tx.vehicleInfo.setVehicleType(vehicle.type)
            tx.setDiscountInPercent(discountValue)

    def _getEvents(self):
        return ((self.viewModel.onAccept, self._onAccept), (self.viewModel.onCancel, self._onCancel))

    def _onAccept(self):
        self._setResult(DialogButtons.SUBMIT)

    def _onCancel(self):
        self._setResult(DialogButtons.CANCEL)
