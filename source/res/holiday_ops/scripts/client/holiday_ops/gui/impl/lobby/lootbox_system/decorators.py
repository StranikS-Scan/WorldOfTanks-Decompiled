# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/lootbox_system/decorators.py
from __future__ import absolute_import
from typing import TYPE_CHECKING
from gui.impl.gen import R
from gui.lootbox_system.base.decorators import createTooltipContentDecorator
from holiday_ops.gui.impl.lobby.tooltips.decoration_tooltip import DecorationTooltip
from holiday_ops.gui.impl.lobby.tooltips.random_resource_tooltip import RandomResourceTooltip
from holiday_ops.gui.impl.lobby.tooltips.resource_tooltip import ResourceTooltip
if TYPE_CHECKING:
    from typing import Optional
    from gui.impl.backport import TooltipData

def createHOTooltipContentDecorator():
    baseDecorator = createTooltipContentDecorator()

    def decorator(func):
        decorated = baseDecorator(func)

        def wrapper(self, event, contentID):
            tooltipData = getattr(self, 'getTooltipData', lambda _: None)(event)
            if tooltipData:
                if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_decoration_tooltip():
                    return DecorationTooltip(*tooltipData.specialArgs)
                if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_tooltip():
                    return ResourceTooltip(*tooltipData.specialArgs)
                if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_random_resource_tooltip():
                    return RandomResourceTooltip(*tooltipData.specialArgs)
            elif contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_resource_tooltip():
                return ResourceTooltip(event.getArgument('type'))
            return decorated(self, event, contentID)

        return wrapper

    return decorator
