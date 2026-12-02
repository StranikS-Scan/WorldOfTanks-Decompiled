# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/dialogs/challenge/guest_quest_purchase_confirm.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_resource_model import HoResourceModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.dialogs.challenge.buy_celebrity_quest_item_dialog_model import BuyCelebrityQuestItemDialogModel, ResourceType, DialogState
from gui.impl.lobby.dialogs.full_screen_dialog_view import FullScreenDialogBaseView
from holiday_ops.gui.impl.lobby.tooltips.ny_market_lack_the_res_tooltip import NyMarketLackTheResTooltip
from holiday_ops.gui.impl.lobby.tooltips.resource_tooltip import ResourceTooltip
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator
from gui.impl.pub.dialog_window import DialogButtons
from helpers import dependency
from holiday_ops.helpers.celebrity_quests_helpers import GuestsQuestsConfigHelper
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common.ho_constants import HOCurrency
from skeletons.gui.game_control import IWalletController

class GuestQuestPurchaseDialogView(FullScreenDialogBaseView):
    _hoController = dependency.descriptor(IHolidayOpsController)
    _wallet = dependency.descriptor(IWalletController)

    def __init__(self, guestName, questIndex, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.dialogs.challenge.buy_celebrity_quest_item_dialog(), model=BuyCelebrityQuestItemDialogModel(), args=args, kwargs=kwargs)
        self.__guestName = guestName
        self.__questIndex = questIndex
        super(GuestQuestPurchaseDialogView, self).__init__(settings)

    @property
    def viewModel(self):
        return super(GuestQuestPurchaseDialogView, self).getViewModel()

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(GuestQuestPurchaseDialogView, self).createToolTip(event)

    def createToolTipContent(self, event, contentID):
        tooltips = R.views.holiday_ops.mono.holiday_ops.tooltips
        if contentID == tooltips.ho_market_lack_the_res_tooltip():
            return NyMarketLackTheResTooltip(str(event.getArgument('resourceType')), int(event.getArgument('price')))
        if contentID == tooltips.ho_resource_tooltip():
            resourceType = event.getArgument('type')
            return ResourceTooltip(resourceType)
        return super(GuestQuestPurchaseDialogView, self).createToolTipContent(event, contentID)

    def _onLoading(self, *args, **kwargs):
        super(GuestQuestPurchaseDialogView, self)._onLoading(*args, **kwargs)
        self.__fillModel()

    def _getEvents(self):
        return ((self.viewModel.onAccept, self._onAccept),
         (self.viewModel.onCancel, self._onCancel),
         (self._hoController.currencies.onBalanceUpdated, self.__onBalanceUpdated),
         (self._wallet.onWalletStatusChanged, self.__onWalletStatusChanged))

    def __fillModel(self):
        questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(self.__guestName)
        quest = questsHolder.getQuestByQuestIndex(self.__questIndex)
        currency, price = GuestsQuestsConfigHelper.getQuestPrice(quest)
        with self.viewModel.transaction() as model:
            resources = model.getResources()
            resources.clear()
            for currency_ in HOCurrency.ALL:
                resource = HoResourceModel()
                resource.setType(currency_)
                resource.setValue(self._hoController.currencies.getResourceBalance(currency_))
                resources.addViewModel(resource)

            resources.invalidate()
            model.setQuestId(quest.getQuestID())
            model.setPrice(price)
            model.setResourceType(self.__getResourceType(currency))
            self.__updateState(model)

    def __onBalanceUpdated(self):
        self.__fillModel()

    def __onWalletStatusChanged(self, *_):
        with self.viewModel.transaction() as model:
            self.__updateState(model)

    @staticmethod
    def __getResourceType(resourceValue):
        for resource in ResourceType:
            if resourceValue == resource.value:
                return resource

        return ResourceType.CRYSTAL

    def __updateState(self, model):
        questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(self.__guestName)
        quest = questsHolder.getQuestByQuestIndex(self.__questIndex)
        currency, price = GuestsQuestsConfigHelper.getQuestPrice(quest)
        if not self._wallet.isAvailable:
            status = DialogState.NOWALLET
        elif price > self._hoController.currencies.getResourceBalance(currency):
            status = DialogState.NOTENOUGHMONEY
        else:
            status = DialogState.DEFAULT
        model.setDialogState(status)

    def _onAccept(self):
        self._setResult(DialogButtons.SUBMIT)

    def _onCancel(self):
        self._setResult(DialogButtons.CANCEL)
