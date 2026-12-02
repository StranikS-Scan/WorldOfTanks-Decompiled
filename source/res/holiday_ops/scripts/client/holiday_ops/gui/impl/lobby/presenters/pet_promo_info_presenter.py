# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/presenters/pet_promo_info_presenter.py
from __future__ import absolute_import
from gui.server_events.bonuses import PetsBonus
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.pet_promo_info_model import PetPromoInfoModel
from gui.impl.pub.view_component import ViewComponent
from holiday_ops.gui.ho_constants import HOObjects
from gui.impl.gen.view_models.views.lobby.pet_system.promotion_model import PromotionModel
from holiday_ops.gui.impl.lobby.challenge.helper import getLastMasteryQuest
from holiday_ops.gui.shared.event_dispatcher import showHolidayOpsMainView, showHOMasteryProgressioDialog
from holiday_ops.skeletons.game_control import IHolidayOpsController
from shared_utils import first
from skeletons.gui.pet_system import IPetSystemController

class PetPromoInfoPresenter(ViewComponent[PetPromoInfoModel]):
    __hoController = dependency.descriptor(IHolidayOpsController)
    __petController = dependency.descriptor(IPetSystemController)

    def __init__(self):
        super(PetPromoInfoPresenter, self).__init__(model=PetPromoInfoModel)

    @property
    def viewModel(self):
        return super(PetPromoInfoPresenter, self).getViewModel()

    def getPathToPlugin(self):
        return PetPromoInfoModel.PATH if self.__hoController.isEnabled() and self.__isEqualIDs() else ''

    def _onLoading(self, *args, **kwargs):
        super(PetPromoInfoPresenter, self)._onLoading(*args, **kwargs)
        self.__fillModel()

    def __fillModel(self):
        parentView = self.getParentView()
        if parentView is None:
            return
        else:
            parentViewModel = parentView.viewModel
            if parentViewModel is None:
                return
            promotionModel = parentViewModel.promotionModel
            if promotionModel is None:
                return
            promotionModel.setPromotionPluginPath(self.getPathToPlugin())
            return

    def _getEvents(self):
        return ((self.viewModel.onChallengeSelect, self.__onChallengeSelect), (self.viewModel.onPurchaseSelect, self.__onPurchase), (self.__hoController.onStateChanged, self.__fillModel))

    @staticmethod
    def __onChallengeSelect():
        showHolidayOpsMainView(HOObjects.CHALLENGE)

    @staticmethod
    def __onPurchase():
        showHolidayOpsMainView(HOObjects.CHALLENGE)
        showHOMasteryProgressioDialog()

    def __isEqualIDs(self):
        quest = getLastMasteryQuest()
        if quest is not None:
            for bonus in quest.getBonuses():
                if isinstance(bonus, PetsBonus):
                    petsPromo = self.__petController.getPetsPromoConfig()
                    rewardPetID = first(bonus.getValue())
                    return rewardPetID is not None and rewardPetID in petsPromo.getPets()

        return False
