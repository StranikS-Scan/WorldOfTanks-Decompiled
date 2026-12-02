# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/Scaleform/daapi/view/tooltips/ho_lobby_builders.py
from __future__ import absolute_import
from gui.Scaleform.genConsts.TOOLTIPS_CONSTANTS import TOOLTIPS_CONSTANTS
from gui.shared.tooltips import contexts
from gui.shared.tooltips.builders import TooltipWindowBuilder, DataBuilder
from holiday_ops.gui.Scaleform.daapi.view.lobby.customization.tooltips.element import MultiElementAwardTooltip, ShortMultiElementAwardTooltip
from holiday_ops.gui.Scaleform.genConsts.TOOLTIPS_CONSTANTS import TOOLTIPS_CONSTANTS as HO_TOOLTIPS
from holiday_ops.gui.shared.tooltips.ho_tooltips import HoResourceTooltipContentWindowData, HoResourceListTooltipContentWindowData, HoResourceShopTooltipContentWindowData, HoRandomResourceTooltipContentWindowData, HoRewardKitRestrictionTooltipContentWindowData, HoCoinTokenTooltipContentWindowData, HoSackRandomRewardTooltipContentWindowData
__all__ = ('getTooltipBuilders',)

def getTooltipBuilders():
    return (TooltipWindowBuilder(HO_TOOLTIPS.HO_RESOURCE, None, HoResourceTooltipContentWindowData(contexts.ToolTipContext(None))),
     TooltipWindowBuilder(HO_TOOLTIPS.HO_RESOURCE_LIST, None, HoResourceListTooltipContentWindowData(contexts.ToolTipContext(None))),
     TooltipWindowBuilder(HO_TOOLTIPS.HO_RESOURCE_FOR_SHOP, None, HoResourceShopTooltipContentWindowData(contexts.ToolTipContext(None))),
     TooltipWindowBuilder(HO_TOOLTIPS.HO_RANDOM_RESOURCE, None, HoRandomResourceTooltipContentWindowData(contexts.ToolTipContext(None))),
     TooltipWindowBuilder(HO_TOOLTIPS.HO_REWARD_KIT_RESTRICTION, None, HoRewardKitRestrictionTooltipContentWindowData(contexts.ToolTipContext(None))),
     TooltipWindowBuilder(HO_TOOLTIPS.HO_COIN_TOKEN, None, HoCoinTokenTooltipContentWindowData(contexts.ToolTipContext(None))),
     TooltipWindowBuilder(HO_TOOLTIPS.HO_SACK_RANDOM_REWARD, None, HoSackRandomRewardTooltipContentWindowData(contexts.ToolTipContext(None))),
     DataBuilder(HO_TOOLTIPS.COLLAPSE_CUSTOMIZATION_ITEM_AWARD, TOOLTIPS_CONSTANTS.TECH_CUSTOMIZATION_ITEM_UI, MultiElementAwardTooltip(contexts.TechCustomizationContext())),
     DataBuilder(HO_TOOLTIPS.SHORT_COLLAPSE_CUSTOMIZATION_ITEM_AWARD, TOOLTIPS_CONSTANTS.TECH_CUSTOMIZATION_ITEM_UI, ShortMultiElementAwardTooltip(contexts.TechCustomizationContext())))
