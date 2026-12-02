# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/gift_machine/loot_list_view.py
from __future__ import absolute_import
import logging
from future.utils import viewvalues
from frameworks.wulf import ViewSettings, ViewFlags, WindowFlags, WindowLayer
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from gui.impl.pub.lobby_window import LobbyWindow
from gui.shared.money import Currency
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.gift_machine.ho_gift_machine_loot_list_view_model import HoGiftMachineLootListViewModel, RewardGroupModel
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import packBonusModelAndTooltipData, getHORandomsBonusPacker
from holiday_ops.gui.impl.lobby.tooltips.sack_random_reward_tooltip import SackRandomRewardTooltip
from holiday_ops.helpers.holiday_ops_helper import backportTooltipDecorator, ADDITIONAL_BONUS_NAME_GETTERS, getAdvancedBonusName
from holiday_ops.helpers.loot_box_helper import LootBoxHelper
from holiday_ops.skeletons.game_control import IGiftMachineController
from math_common import round_py2_style_int
from shared_utils import first
_logger = logging.getLogger(__name__)

def __getAdditionalNameItems(bonus):
    item = first(bonus.getItems())
    return item.descriptor.name if item is not None else bonus.getName()


_BONUS_NAME_GETTERS = {'items': __getAdditionalNameItems}
_BONUS_NAME_GETTERS.update(ADDITIONAL_BONUS_NAME_GETTERS)
_BONUSES_ORDER = ('modernizedExtraHealthReserveAntifragmentationLining1',
 'modernizedTurbochargerRotationMechanism1',
 'modernizedAimDrivesAimingStabilizer1',
 Currency.EQUIP_COIN,
 Currency.FREE_XP,
 Currency.CREDITS,
 'booster_credits',
 'booster_xp',
 'randomHOBooklet',
 'randomHOInstruction',
 'randomHOCrewInstruction',
 'goodies',
 'largeRepairkit',
 'largeMedkit',
 'autoExtinguishers')

def _getBonusValue(bonus):
    bonusValue = bonus.getValue()
    if isinstance(bonusValue, dict):
        value = first(viewvalues(bonusValue))
        if isinstance(value, dict) and 'count' in value:
            return value['count']
        if isinstance(value, int):
            return value
        _logger.warning('Unhandled inner value for bonus %s: %s', type(bonus), bonusValue)
        return 0
    if isinstance(bonusValue, int):
        return bonusValue
    _logger.warning('Unhandled bonus value %s: %s', type(bonus), bonusValue)


def _bonusesSortOrder(bonusName):
    return _BONUSES_ORDER.index(bonusName) if bonusName in _BONUSES_ORDER else len(_BONUSES_ORDER)


def _bonusesOrderKey(bonus):
    return (_bonusesSortOrder(getAdvancedBonusName(bonus, _BONUS_NAME_GETTERS)), -_getBonusValue(bonus))


class LootListView(ViewImpl):
    __giftMachineCtrl = dependency.descriptor(IGiftMachineController)

    def __init__(self, layoutID):
        settings = ViewSettings(layoutID, flags=ViewFlags.VIEW, model=HoGiftMachineLootListViewModel())
        super(LootListView, self).__init__(settings)
        self._tooltips = {}

    @property
    def viewModel(self):
        return self.getViewModel()

    @backportTooltipDecorator()
    def createToolTip(self, event):
        return super(LootListView, self).createToolTip(event)

    def createToolTipContent(self, event, contentID):
        return SackRandomRewardTooltip(event.getArgument('resourceType')) if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_sack_random_reward_tooltip() else super(LootListView, self).createToolTipContent(event, contentID)

    def _getEvents(self):
        events = super(LootListView, self)._getEvents()
        return events + ((self.__giftMachineCtrl.onLootListInfoUpdated, self.__update),)

    def _onLoading(self, *args, **kwargs):
        super(LootListView, self)._onLoading(*args, **kwargs)
        self.__update()
        self.__giftMachineCtrl.onLootListInfoWindowStateChanged(True)

    def _finalize(self):
        super(LootListView, self)._finalize()
        self.__giftMachineCtrl.onLootListInfoWindowStateChanged(False)

    def __update(self):
        lootListInfo = self.__giftMachineCtrl.getLootListInfo().copy()
        if not lootListInfo:
            _logger.warning('lootListInfo empty')
            self.destroyWindow()
        groupsWithBonuses = LootBoxHelper.getLootBoxBonuses(lootListInfo, convertToNyRandom=True)
        groupsWithBonuses.sort(key=lambda group: -group.probability)
        with self.viewModel.transaction() as tx:
            self._tooltips.clear()
            rewardGrpoups = tx.getRewardGroups()
            rewardGrpoups.clear()
            for group in groupsWithBonuses:
                bonuses = group.bonuses[:]
                bonuses.sort(key=_bonusesOrderKey)
                groupModel = RewardGroupModel()
                groupModel.setProbabilities(round_py2_style_int(group.probability * 100))
                packBonusModelAndTooltipData(bonuses, groupModel.getRewards(), getHORandomsBonusPacker(), self._tooltips)
                rewardGrpoups.addViewModel(groupModel)

            rewardGrpoups.invalidate()


class NyGiftMachineLootListWindow(LobbyWindow):

    def __init__(self):
        super(NyGiftMachineLootListWindow, self).__init__(wndFlags=WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN, content=LootListView(R.views.holiday_ops.mono.holiday_ops.ho_gift_machine_loot_list()), layer=WindowLayer.OVERLAY)
