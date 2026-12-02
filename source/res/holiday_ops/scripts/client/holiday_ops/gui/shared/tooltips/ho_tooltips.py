# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/shared/tooltips/ho_tooltips.py
from __future__ import absolute_import
from gui.shared.tooltips import WulfTooltipData
from holiday_ops.gui.Scaleform.genConsts.TOOLTIPS_CONSTANTS import TOOLTIPS_CONSTANTS as HO_TOOLTIPS
from holiday_ops.gui.impl.lobby.tooltips.ny_gift_machine_token_tooltip import NyGiftMachineTokenTooltip
from holiday_ops.gui.impl.lobby.tooltips.random_resource_tooltip import RandomResourceTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_resource_list_tooltip import NyResourceListTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_resource_shop_tooltip import NyResourceShopTooltip
from holiday_ops.gui.impl.lobby.tooltips.resource_tooltip import ResourceTooltip
from holiday_ops.gui.impl.lobby.tooltips.ny_reward_kit_restriction_tooltip import NyRewardKitRestrictionTooltip
from holiday_ops.gui.impl.lobby.tooltips.sack_random_reward_tooltip import SackRandomRewardTooltip

class HoResourceTooltipContentWindowData(WulfTooltipData):

    def __init__(self, context):
        super(HoResourceTooltipContentWindowData, self).__init__(context, HO_TOOLTIPS.HO_RESOURCE)

    def getTooltipContent(self, *args, **kwargs):
        return ResourceTooltip(*args)


class HoResourceShopTooltipContentWindowData(WulfTooltipData):

    def __init__(self, context):
        super(HoResourceShopTooltipContentWindowData, self).__init__(context, HO_TOOLTIPS.HO_RESOURCE_FOR_SHOP)

    def getTooltipContent(self, *args, **kwargs):
        return NyResourceShopTooltip(*args)


class HoRewardKitRestrictionTooltipContentWindowData(WulfTooltipData):

    def __init__(self, context):
        super(HoRewardKitRestrictionTooltipContentWindowData, self).__init__(context, HO_TOOLTIPS.HO_REWARD_KIT_RESTRICTION)

    def getTooltipContent(self, *args, **kwargs):
        return NyRewardKitRestrictionTooltip(*args)


class HoResourceListTooltipContentWindowData(WulfTooltipData):

    def __init__(self, context):
        super(HoResourceListTooltipContentWindowData, self).__init__(context, HO_TOOLTIPS.HO_RESOURCE_LIST)

    def getTooltipContent(self, *args, **kwargs):
        return NyResourceListTooltip()


class HoRandomResourceTooltipContentWindowData(WulfTooltipData):

    def __init__(self, context):
        super(HoRandomResourceTooltipContentWindowData, self).__init__(context, HO_TOOLTIPS.HO_RANDOM_RESOURCE)

    def getTooltipContent(self, *args, **kwargs):
        return RandomResourceTooltip(*args)


class HoCoinTokenTooltipContentWindowData(WulfTooltipData):

    def __init__(self, context):
        super(HoCoinTokenTooltipContentWindowData, self).__init__(context, HO_TOOLTIPS.HO_COIN_TOKEN)

    def getTooltipContent(self, *args, **kwargs):
        return NyGiftMachineTokenTooltip(*args)


class HoSackRandomRewardTooltipContentWindowData(WulfTooltipData):

    def __init__(self, context):
        super(HoSackRandomRewardTooltipContentWindowData, self).__init__(context, HO_TOOLTIPS.HO_SACK_RANDOM_REWARD)

    def getTooltipContent(self, *args, **kwargs):
        return SackRandomRewardTooltip(*args)
