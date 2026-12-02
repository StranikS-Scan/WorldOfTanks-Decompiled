# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/glade/ny_toys_list.py
from __future__ import absolute_import
from Event import EventsSubscriber
from adisp import adisp_process
from holiday_ops.gui.impl.lobby.helpers.sounds.sounds import HolidayOpsSoundEvents, HolidayOpsSoundsManager
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_toy_slots_bar_model import HoToySlotsBarModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.glade.toy_model import SlotState, SlotType, ToyModel
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common.ho_constants import INVALID_TOY_ID, ToyDropSources, ToyTypes
from skeletons.account_helpers.settings_core import ISettingsCore
from skeletons.gui.shared import IItemsCache
_HANG_SOUNDS_MAP = {ToyTypes.TOP: HolidayOpsSoundEvents.ADD_TOY_TREE,
 ToyTypes.BALL: HolidayOpsSoundEvents.ADD_TOY_TREE,
 ToyTypes.GARLAND_FIR: HolidayOpsSoundEvents.ADD_TOY_TREE,
 ToyTypes.FLOOR: HolidayOpsSoundEvents.ADD_TOY_TREE_DOWN,
 ToyTypes.COLOR_FIR: HolidayOpsSoundEvents.ADD_COLOR_FIR,
 ToyTypes.PAVILION: HolidayOpsSoundEvents.ADD_TOY_KITCHEN_TABLE,
 ToyTypes.KITCHEN: HolidayOpsSoundEvents.ADD_TOY_KITCHEN_BBQ,
 ToyTypes.GARLAND_FAIR: HolidayOpsSoundEvents.ADD_TOY_BIG_GARLANDS,
 ToyTypes.ATTRACTION: HolidayOpsSoundEvents.ADD_TOY_KITCHEN_ATTRACTION,
 ToyTypes.EXPOSITION: HolidayOpsSoundEvents.ADD_TOY_KITCHEN_ATTRACTION,
 ToyTypes.SCULPTURE: HolidayOpsSoundEvents.ADD_TOY_SNOWTANK,
 ToyTypes.SCULPTURE_LIGHT: HolidayOpsSoundEvents.ADD_TOY_BIG_GARLANDS,
 ToyTypes.GARLAND_INSTALLATION: HolidayOpsSoundEvents.ADD_TOY_SNOWTANK_LIGHT,
 ToyTypes.PYRO: HolidayOpsSoundEvents.ADD_TOY_SNOWTANK,
 ToyTypes.KIOSK: HolidayOpsSoundEvents.ADD_TOY_SNOWTANK,
 ToyTypes.SACK_OWNER_BOWL: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL,
 ToyTypes.SACK_OWNER_TOY: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL,
 ToyTypes.SACK_OWNER_HOUSE: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL,
 ToyTypes.SACK_OWNER_HAT: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL}
_UNHANG_SOUNDS_MAP = {ToyTypes.TOP: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL,
 ToyTypes.BALL: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL,
 ToyTypes.GARLAND_FIR: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL,
 ToyTypes.FLOOR: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL,
 ToyTypes.COLOR_FIR: HolidayOpsSoundEvents.REMOVE_COLOR_FIR,
 ToyTypes.PAVILION: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_EXPL,
 ToyTypes.KITCHEN: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_EXPL,
 ToyTypes.GARLAND_FAIR: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL,
 ToyTypes.ATTRACTION: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_CIRCLE,
 ToyTypes.EXPOSITION: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_CIRCLE,
 ToyTypes.SCULPTURE: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_EXPL,
 ToyTypes.SCULPTURE_LIGHT: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL,
 ToyTypes.GARLAND_INSTALLATION: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL,
 ToyTypes.PYRO: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_SMALL,
 ToyTypes.KIOSK: HolidayOpsSoundEvents.REMOVE_TOY_EFFECT_EXPL,
 ToyTypes.SACK_OWNER_BOWL: HolidayOpsSoundEvents.REMOVE_SACK_OWNER_EFFECT,
 ToyTypes.SACK_OWNER_TOY: HolidayOpsSoundEvents.REMOVE_SACK_OWNER_EFFECT,
 ToyTypes.SACK_OWNER_HOUSE: HolidayOpsSoundEvents.REMOVE_SACK_OWNER_EFFECT,
 ToyTypes.SACK_OWNER_HAT: HolidayOpsSoundEvents.REMOVE_SACK_OWNER_EFFECT}
_DROP_SOURCE_ORDER = {v:i for i, v in enumerate((ToyDropSources.CUSTOMIZATION_OBJECTS,
 ToyDropSources.SACK_OWNER,
 ToyDropSources.GUEST,
 ToyDropSources.BIG_BOXES,
 ToyDropSources.ADVENT_CALENDAR))}

def _toySortKey(toyDescriptor):
    return (_DROP_SOURCE_ORDER.get(toyDescriptor.dropSource, len(_DROP_SOURCE_ORDER)), toyDescriptor.id)


class NyToysList(object):
    __slots__ = ('__slotType', '__slotID', '__installedToyID', '__es')
    __hoController = dependency.descriptor(IHolidayOpsController)
    __itemsCache = dependency.descriptor(IItemsCache)
    __settingsCore = dependency.descriptor(ISettingsCore)

    def __init__(self):
        self.__slotType = None
        self.__slotID = None
        self.__installedToyID = None
        self.__es = EventsSubscriber()
        return

    def clear(self):
        self.__sendSeenToys()
        self.__es.unsubscribeFromAllEvents()
        self.__slotType = None
        self.__slotID = None
        self.__installedToyID = None
        return

    def open(self, slotID, viewModel):
        if slotID > -1:
            self.__slotID = slotID
            self.__slotType = self.__hoController.getSlotDescrs()[slotID].type
            self.__installedToyID = self.__hoController.getInstalledToyInSlot(slotID)
            self.__fillSlots(viewModel)
            self.__es.subscribeToEvent(viewModel.toysList.onApplySelection, self.__onApplySelection)
            self.__es.subscribeToEvent(viewModel.toysList.onListClose, self.__onListClose)
            self.__es.subscribeToEvent(viewModel.toysList.onAllToysSeen, self.__onAllToysSeen)
            self.__es.addCallbackOnUnsubscribe(lambda : self.__clearToys(viewModel))

    def finalize(self):
        self.clear()

    @staticmethod
    def __clearToys(viewModel):
        with viewModel.transaction() as model:
            model.setSelectedSlot(-1)
            toys = model.toysList.getToys()
            toys.clear()
            toys.invalidate()

    def __onApplySelection(self, args):
        requester = self.__getNewYearRequester()
        inventoryToys = requester.getToys()
        self.__installedToyID = self.__hoController.getInstalledToyInSlot(self.__slotID)
        toyID = int(args.get('toyId', INVALID_TOY_ID))
        isRemoval = self.__installedToyID == toyID
        if toyID != INVALID_TOY_ID and self.__slotID in inventoryToys and toyID in inventoryToys[self.__slotID] and (inventoryToys[self.__slotID][toyID].getCount() or toyID == self.__installedToyID):
            toy = inventoryToys[self.__slotID][toyID] if not isRemoval else None
            self.__hangToy(toy)
        return

    def __onListClose(self):
        self.clear()

    def __onAllToysSeen(self):
        self.__sendSeenToys()

    @staticmethod
    def __playHangDecorationSound(type_):
        if type_ in _HANG_SOUNDS_MAP:
            HolidayOpsSoundsManager.playEvent(_HANG_SOUNDS_MAP[type_])

    @staticmethod
    def __playUnhangDecorationSound(type_):
        if type_ in _UNHANG_SOUNDS_MAP:
            HolidayOpsSoundsManager.playEvent(_UNHANG_SOUNDS_MAP[type_])

    @adisp_process
    def __hangToy(self, toy):
        toyID = toy.getID() if toy is not None else INVALID_TOY_ID
        slotID = self.__slotID
        slotType = self.__slotType
        result = yield self.__hoController.hangToy(toyID, slotID)
        if result.success:
            if toy is not None:
                self.__playHangDecorationSound(slotType)
            else:
                self.__playUnhangDecorationSound(slotType)
            self.clear()
        return

    def __getNewYearRequester(self):
        return self.__itemsCache.items.festivity

    def __sendSeenToys(self):
        if self.__slotID > -1:
            self.__hoController.sendSeenToys(self.__slotID)

    def __fillSlots(self, viewModel):
        with viewModel.toysList.transaction() as model:
            allToysDescr = sorted(self.__hoController.getAllToysDescrsByType(self.__slotType), key=_toySortKey)
            inventoryToys = self.__hoController.getToysBySlot(self.__slotID)
            toys = model.getToys()
            toys.clear()
            for toyDescriptor in allToysDescr:
                toyID = toyDescriptor.id
                toyModel = ToyModel()
                toyModel.setToyID(toyID)
                toyModel.setIcon(toyDescriptor.icon)
                isAvailable = toyID in inventoryToys and (inventoryToys[toyID].getCount() or toyID == self.__installedToyID)
                if isAvailable:
                    state = SlotState.AVAILABLE
                    toy = inventoryToys[toyID]
                    if toy.getID() == self.__installedToyID:
                        state = SlotState.SELECTED
                    toyModel.setIsNew(toy.getUnseenCount() > 0)
                elif toyDescriptor.type in ToyTypes.SACK_OWNER:
                    state = SlotState.LOCKED
                else:
                    state = SlotState.UNAVAILABLE
                toyModel.setSlotType(SlotType.SACKOWNER if toyDescriptor.type in ToyTypes.SACK_OWNER else SlotType.DECORATION)
                toyModel.setState(state)
                toyModel.setDropSource('' if toyDescriptor.type in ToyTypes.SACK_OWNER else toyDescriptor.dropSource)
                toys.addViewModel(toyModel)

            toys.invalidate()
            model.setType(self.__slotType)
