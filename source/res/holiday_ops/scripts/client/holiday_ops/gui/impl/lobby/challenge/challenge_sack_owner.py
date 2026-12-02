# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/challenge/challenge_sack_owner.py
from __future__ import absolute_import
import typing
from account_helpers.AccountSettings import HolidayOps
from helpers.CallbackDelayer import CallbacksSetByID
import CGF
from cgf_components import hangar_camera_manager
from frameworks.wulf.view.submodel_presenter import SubModelPresenter
from gui.ClientUpdateManager import g_clientUpdateManager
from gui.impl.gen import R
from gui.shared import EVENT_BUS_SCOPE, g_eventBus
from helpers import dependency
from holiday_ops.cgf_components.lobby_customization_components import LobbyCustomizableObjectsSystem
from holiday_ops.gui.ho_constants import SyncDataKeys, HOObjects, GuestsQuestsTokens
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_sack_owner_model import ViewState, WidgetState
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_sacks_model import HoSacksModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.glade.group_slots_model import GroupSlotsModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.glade.slot_model import SlotModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.glade.toy_model import SlotType
from holiday_ops.gui.impl.lobby.challenge.ho_challenge_bonuses_helpers import getLootboxBonuses
from holiday_ops.gui.impl.lobby.glade.ny_toys_list import NyToysList
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import packBonusModelAndTooltipData, getNYSackRewardBonusPacker
from holiday_ops.gui.impl.lobby.ho_views_helpers import resizeModelArray
from holiday_ops.gui.impl.lobby.tooltips.decoration_tooltip import DecorationTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_decoration_unavailable_tooltip import NyDecorationUnavailableTooltip
from holiday_ops.gui.impl.lobby.tooltips.sack_owner_decoration_tooltip import SackOwnerDecorationTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_sacks_tooltip import NySacksTooltip
from holiday_ops.gui.shared.event_dispatcher import showBundlePurchaseDialog
from holiday_ops.gui.shared.events import SackOwnerEvent
from holiday_ops.helpers.celebrity_quests_helpers import getSackOwnerLevel, getTotalSacksCount
from holiday_ops.helpers.holiday_ops_helper import getHolidayOpsSetting, setHolidayOpsSetting
from holiday_ops.skeletons.game_control import IHolidayOpsController, IFriendServiceController
from holiday_ops_common.ho_constants import SACK_OWNER_CUSTOMIZATION_SLOT_GROUP, INVALID_TOY_ID
from skeletons.gui.shared import IItemsCache
from skeletons.gui.shared.utils import IHangarSpace
if typing.TYPE_CHECKING:
    from Event import Event
    from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_sack_owner_model import HoChallengeSackOwnerModel
    from typing import Tuple, Callable
WIDGET_STATE_MAP = {-1: WidgetState.UNAVAILABLE,
 0: WidgetState.LEVEL2,
 1: WidgetState.LEVEL3,
 2: WidgetState.LEVEL4,
 3: WidgetState.LEVEL5,
 4: WidgetState.ALLPURCHASED}
TIME_TILL_TO_HIDE_MARKER = 12.0
INFO_MARKER_ID = 1

class ChallengeSackOwner(SubModelPresenter):
    __hangarSpace = dependency.descriptor(IHangarSpace)
    __itemsCache = dependency.descriptor(IItemsCache)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __friendsService = dependency.descriptor(IFriendServiceController)
    __SYNC_KEYS = {SyncDataKeys.INVENTORY_TOYS, SyncDataKeys.SLOTS, SyncDataKeys.OBJECTS_LEVELS}

    def __init__(self, viewModel, parentView):
        super(ChallengeSackOwner, self).__init__(viewModel, parentView)
        self.__highlightedSlotId = None
        self.__toysList = NyToysList()
        self.__delayer = CallbacksSetByID()
        return

    @property
    def viewModel(self):
        return self.getViewModel()

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_sacks_tooltip():
            return NySacksTooltip(event.getArgument('bundleType'))
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_decoration_tooltip():
            toyID = event.getArgument('toyID')
            return DecorationTooltip(toyID)
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_decoration_unavailable_tooltip():
            toyID = event.getArgument('toyID')
            return NyDecorationUnavailableTooltip(toyID)
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_sack_owner_decoration_tooltip():
            toyID = event.getArgument('toyID')
            state = event.getArgument('state')
            return SackOwnerDecorationTooltip(toyID, state)
        return super(ChallengeSackOwner, self).createToolTipContent(event, contentID)

    def initialize(self, *args, **kwargs):
        super(ChallengeSackOwner, self).initialize(*args, **kwargs)
        g_clientUpdateManager.addCallbacks({'tokens': self.__onTokensUpdate})
        if self.__hasSackOwnerToken():
            self.__delayer.delayCallback(INFO_MARKER_ID, TIME_TILL_TO_HIDE_MARKER, self.__hideInfoMarker)
        self.__subscribeCameraEvents(self.__getCameraEvents())
        with self.viewModel.transaction() as model:
            self.__updateSlots(fullUpdate=True, model=model)
            self.__updateMainState()
            self.__updateSacksEntryPoint()
            if self.__isCameraSwitched():
                self.__updateSacksVisible(True)
                self.__updateSacks()
            else:
                self.__updateSacksVisible(False)

    def finalize(self):
        super(ChallengeSackOwner, self).finalize()
        g_clientUpdateManager.removeObjectCallbacks(self)
        self.__unsubscribeCameraEvents(self.__getCameraEvents())
        self.__toysList.finalize()
        self.__delayer.clear()
        if self.__hasSackOwnerToken():
            self.__hideInfoMarker()
        if self.__highlightedSlotId:
            self.__setSlotHighlight(self.__highlightedSlotId, False)
            self.__highlightedSlotId = None
        return

    @property
    def _cameraManager(self):
        return CGF.getSystem(self.__hangarSpace.spaceID, hangar_camera_manager.HangarCameraSystem) if self.__hangarSpace.spaceID is not None else None

    def _getEvents(self):
        return super(ChallengeSackOwner, self)._getEvents() + ((self.viewModel.toySlotsBar.onHoverSlot, self.__onHoverSlot),
         (self.viewModel.toySlotsBar.onHoverOutSlot, self.__onHoverOutSlot),
         (self.viewModel.toySlotsBar.onSelectSlot, self.__onSelectSlot),
         (self.viewModel.onOpenBuySacksScreen, self.__onOpenBuySacksScreen),
         (self.viewModel.sacksModel.onOpenSack, self.__onOpenSack),
         (self.viewModel.sacksModel.onOpenAnimationStart, self.__onOpenAnimationStart),
         (self.viewModel.sacksModel.onOpenAnimationEnd, self.__onOpenAnimationEnd),
         (self.__hoController.onDataUpdated, self.__onDataUpdated),
         (self.__hoController.onUpdateSlots, self.__onUpdateSlots),
         (self.__hoController.onSacksMarkerShow, self.__onSacksMarkerShow),
         (self.__hoController.sacksHelper.onSackOpened, self.__onSackOpened),
         (self.__friendsService.onFriendHangarEnter, self.__updateSacks),
         (self.__friendsService.onFriendHangarExit, self.__updateSacks),
         (self.__hoController.sacksHelper.onUpdated, self.__updateSacks),
         (self.__hoController.sacksHelper.onUpdated, self.__updateSacksEntryPoint))

    @classmethod
    def __subscribeCameraEvents(cls, handlers):
        for event, handler in handlers:
            event += handler

    @classmethod
    def __unsubscribeCameraEvents(cls, handlers):
        for event, handler in handlers:
            if event:
                event -= handler

    def __getCameraEvents(self):
        cameraEvents = tuple()
        cameraManager = self._cameraManager
        if cameraManager:
            cameraEvents += ((cameraManager.onCameraSwitched, self.__onCameraSwitched),)
        return cameraEvents

    def __onCameraSwitched(self, cameraName):
        if cameraName == HOObjects.SACK_OWNER:
            self.__updateSacksVisible(True)
            self.__updateSacks()

    def __isCameraSwitched(self):
        cameraManager = self._cameraManager
        return cameraManager and cameraManager.getCurrentCameraName() == HOObjects.SACK_OWNER and not cameraManager.isCameraSwitching()

    def __updateSacksVisible(self, visible=False):
        self.viewModel.sacksModel.setIsReady(visible)

    def __updateSacks(self, *args, **kwargs):
        if self.viewModel.sacksModel.getIsOpening():
            return
        sackOwnerLevel = getSackOwnerLevel()
        widgetState = WIDGET_STATE_MAP[sackOwnerLevel]
        isMarkerShown = self.__hoController.isSacksMarkerShown() and widgetState != WidgetState.ALLPURCHASED
        with self.viewModel.sacksModel.transaction() as model:
            sacksHelper = self.__hoController.sacksHelper
            model.setMissionsCompleted(sacksHelper.getMissionsCompleted())
            model.setMissionsTotal(sacksHelper.getMissionsTotal())
            model.setMissionsCountdown(sacksHelper.getMissionsCountDown())
            model.setMissionDescription(sacksHelper.getMissionsDescription())
            model.setIsSacksMarkerShown(isMarkerShown)
            model.setCount(getTotalSacksCount())
            model.setLevel(sackOwnerLevel + 1)

    def __updateSlots(self, fullUpdate, model):
        customizationPair = (SACK_OWNER_CUSTOMIZATION_SLOT_GROUP, model.toySlotsBar)
        slotsData = self.__itemsCache.items.festivity.getSlotsData()
        toys = self.__itemsCache.items.festivity.getToys()
        groups, groupsModel = customizationPair
        actualLength = len(groups)
        currentLength = groupsModel.groupSlots.getItemsLength()
        if currentLength != actualLength:
            fullUpdate = True
            resizeModelArray(currentLength, actualLength, groupsModel.groupSlots, GroupSlotsModel)
        slots = self.__hoController.getSlotDescrs()
        for groupIdx, slotTypes in enumerate(groups):
            descrSlots = [ slot for slot in slots if slot.type in slotTypes ]
            groupModel = groupsModel.groupSlots.getItem(groupIdx)
            if fullUpdate:
                groupModel.slots.clearItems()
            for slotIdx, slotDescr in enumerate(descrSlots):
                toyID = slotsData[slotDescr.id]
                slotType = slotDescr.type
                if toyID == INVALID_TOY_ID:
                    icon = R.images.holiday_ops.gui.maps.icons.holidayOps.decoration_types.craft.dyn(slotType)()
                    isEmpty = True
                else:
                    toy = toys[slotDescr.id][toyID]
                    icon = toy.getIcon()
                    isEmpty = False
                slot = SlotModel() if fullUpdate else groupModel.slots.getItem(slotIdx)
                slot.setSlotId(slotDescr.id)
                slot.setIsEmpty(isEmpty)
                slot.setToyId(toyID)
                slot.setIcon(icon)
                slot.setSlotType(SlotType.SACKOWNER.value)
                if fullUpdate:
                    groupModel.slots.addViewModel(slot)

            if fullUpdate:
                groupsModel.groupSlots.invalidate()

    def __updateSacksEntryPoint(self):
        sackOwnerLevel = getSackOwnerLevel()
        with self.viewModel.transaction() as model:
            model.setWidgetState(WIDGET_STATE_MAP[sackOwnerLevel])
            model.setHasWidgetMarker(self.__hoController.isSacksMarkerShown())

    def __updateMainState(self):
        state = ViewState.ACTIVE if self.__hoController.isTokenReceived(GuestsQuestsTokens.TOKEN_SACK_OWNER) else ViewState.EMPTY
        if state == ViewState.ACTIVE:
            if not getHolidayOpsSetting(HolidayOps.HO_SACK_OWNER_PAGE_VISITED):
                setHolidayOpsSetting(HolidayOps.HO_SACK_OWNER_PAGE_VISITED, True)
                g_eventBus.handleEvent(SackOwnerEvent(SackOwnerEvent.SACK_OWNER_PAGE_VISITED), scope=EVENT_BUS_SCOPE.LOBBY)
        self.viewModel.setState(state)

    def __onHoverSlot(self, args):
        slotId = int(args['slotId'])
        self.__setSlotHighlight(slotId, True)
        self.__highlightedSlotId = slotId

    def __onHoverOutSlot(self, args):
        self.__setSlotHighlight(int(args['slotId']), False)
        self.__highlightedSlotId = None
        return

    def __onSelectSlot(self, args):
        selectedSlotId = int(args['slotId'])
        self.viewModel.toySlotsBar.setSelectedSlot(selectedSlotId)
        self.__toysList.open(selectedSlotId, self.viewModel.toySlotsBar)

    def __setSlotHighlight(self, slotId, isEnabled):
        if self.__hangarSpace.space is None:
            return
        else:
            customizationManager = CGF.getSystem(self.__hangarSpace.spaceID, LobbyCustomizableObjectsSystem)
            if customizationManager:
                customizationManager.updateSlotHighlight(slotId, isEnabled)
            return

    def __onDataUpdated(self, keys, _):
        if self.__SYNC_KEYS.intersection(set(keys)):
            with self.viewModel.transaction() as model:
                self.__updateSlots(fullUpdate=False, model=model)
                self.__updateSacks()

    def __onUpdateSlots(self, _):
        with self.viewModel.transaction() as model:
            self.__updateSlots(fullUpdate=False, model=model)

    def __onSacksMarkerShow(self, isShown):
        sackOwnerLevel = getSackOwnerLevel()
        widgetState = WIDGET_STATE_MAP.get(sackOwnerLevel, WidgetState.ALLPURCHASED)
        isMarkerShown = widgetState != WidgetState.ALLPURCHASED and isShown
        with self.viewModel.sacksModel.transaction() as model:
            model.setIsSacksMarkerShown(isMarkerShown)

    def __onTokensUpdate(self, tokens):
        if GuestsQuestsTokens.TOKEN_SACK_OWNER in tokens:
            self.__updateMainState()

    def __onOpenBuySacksScreen(self):
        showBundlePurchaseDialog()
        if self.__hoController.isSacksMarkerShown():
            self.__hideInfoMarker()

    def __hideInfoMarker(self):
        self.__hoController.setIsSacksMarker(False)
        with self.viewModel.transaction() as model:
            model.setHasWidgetMarker(False)

    def __onOpenSack(self):
        self.__hoController.sacksHelper.onOpenBox()

    def __onSackOpened(self, rewards):
        if rewards is None:
            return
        else:
            bonuses = getLootboxBonuses(rewards)
            if not bonuses:
                return
            with self.viewModel.sacksModel.transaction() as model:
                rewardsModel = model.getRewards()
                rewardsModel.clear()
                packBonusModelAndTooltipData(bonuses, rewardsModel, getNYSackRewardBonusPacker())
                rewardsModel.invalidate()
            return

    def __onOpenAnimationStart(self):
        self.viewModel.sacksModel.setIsOpening(True)

    def __onOpenAnimationEnd(self):
        self.viewModel.sacksModel.setIsOpening(False)
        self.__updateSacks()

    def __hasSackOwnerToken(self):
        return self.__hoController.isTokenReceived(GuestsQuestsTokens.TOKEN_SACK_OWNER)
