# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/rewards_info/level_reward_presenter.py
from __future__ import absolute_import
import copy
import typing
from gui.impl.backport import TooltipData
from gui.impl.gen import R
from gui.impl.lobby.tooltips.additional_rewards_tooltip import AdditionalRewardsTooltip
from gui.server_events.bonuses import splitBonuses
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.components.ho_rewards_renderer_model import HoRewardsRendererModel
from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getHOBonusPacker, packBonusModelAndTooltipData, getHOLevelUpBonusSortOrder
from holiday_ops.gui.impl.lobby.tooltips.ny_gift_machine_token_tooltip import NyGiftMachineTokenTooltip
from holiday_ops.gui.impl.lobby.tooltips.guest_tooltip import GuestTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_marketplace_token_tooltip import NyMarketplaceTokenTooltip
from holiday_ops.gui.server_events.recruit_helper import DEFAULT_HO_GIRL
from holiday_ops.gui.Scaleform.genConsts.TOOLTIPS_CONSTANTS import TOOLTIPS_CONSTANTS as HO_TOOLTIPS
from holiday_ops.helpers.holiday_ops_helper import IS_ROMAN_NUMBERS_ALLOWED, formatRomanNumber
from holiday_ops.skeletons.game_control import IHolidayOpsController
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from typing import Dict, List
    from holiday_ops.helpers.ho_level_helper import LevelInfo
    from gui.server_events.bonuses import SimpleBonus

class LevelRewardPresenter(object):
    __slots__ = ('__index', '__levelInfo', '__tooltips', '__bonuses')
    __hoController = dependency.descriptor(IHolidayOpsController)
    __itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, index, level):
        self.__index = index
        self.__levelInfo = self.__hoController.getLevel(level)
        self.__tooltips = {}
        self.__bonuses = []

    def createToolTipData(self, tooltipId):
        if tooltipId is None:
            return
        else:
            tooltipData = self.__tooltips.get(tooltipId)
            if self.__levelInfo.hasTankman() and tooltipData is not None and tooltipData.specialAlias == HO_TOOLTIPS.HO_TANKMAN_NOT_RECRUITED and not self.__levelInfo.isAchieved():
                tooltipData = TooltipData(tooltip=None, isSpecial=True, specialAlias=HO_TOOLTIPS.HO_TANKMAN_NOT_RECRUITED, specialArgs=[DEFAULT_HO_GIRL, True])
            return tooltipData

    def createToolTipContent(self, event, contentID):
        if contentID == R.views.lobby.tooltips.AdditionalRewardsTooltip():
            showCount = int(event.getArgument('showedCount'))
            bonusPackers = getHOBonusPacker()
            bonuses = self.__bonuses[showCount:]
            packedBonuses = []
            for bonus in bonuses:
                if bonus.isShowInGUI():
                    bonusList = bonusPackers.pack(bonus)
                    for item in bonusList:
                        packedBonuses.append(item)

            return AdditionalRewardsTooltip(packedBonuses)
        elif event.contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip():
            return NyGiftMachineTokenTooltip()
        elif event.contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_guest_tooltip():
            guestType = str(event.getArgument('guestType'))
            return GuestTooltip(guestType)
        else:
            return NyMarketplaceTokenTooltip() if event.contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_marketplace_token_tooltip() else None

    def getRenderer(self):
        renderer = HoRewardsRendererModel()
        renderer.setIdx(self.__index)
        renderer.setIsRomanNumbersAllowed(IS_ROMAN_NUMBERS_ALLOWED)
        self.updateRenderer(renderer)
        self.__makeRewardsGroup(renderer)
        return renderer

    def updateRenderer(self, renderer):
        with renderer.transaction() as tx:
            tx.setIsCurrentLevel(self.__levelInfo.isCurrent())
            tx.setIsLevelAchieved(self.__levelInfo.isAchieved())
            tx.setLevelText(formatRomanNumber(self.__levelInfo.level()))

    def clear(self):
        self.__levelInfo = None
        self.__tooltips.clear()
        return

    def __makeRewardsGroup(self, renderer):
        rewardModelsList = renderer.rewardsGroup.getItems()
        rewardModelsList.clear()
        self.__tooltips.clear()
        self.__bonuses = copy.deepcopy(self.__levelInfo.getBonuses())
        self.__bonuses = splitBonuses(self.__bonuses)
        self.__bonuses.sort(key=getHOLevelUpBonusSortOrder)
        packBonusModelAndTooltipData(self.__bonuses, rewardModelsList, getHOBonusPacker(), self.__tooltips)
