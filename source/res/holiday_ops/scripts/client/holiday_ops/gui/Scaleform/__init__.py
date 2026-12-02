# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/Scaleform/__init__.py
from __future__ import absolute_import
from gui.shared.system_factory import registerLobbyTooltipsBuilders, registerLifecycleHandledSubViews, registerScaleformLobbyPackages
from holiday_ops.gui.Scaleform.genConsts.TOOLTIPS_CONSTANTS import TOOLTIPS_CONSTANTS as HO_TOOLTIPS
from holiday_ops.gui.ho_constants import VIEW_ALIAS

def registerHolidayOpsScaleform():
    registerLobbyTooltipsBuilders([('holiday_ops.gui.Scaleform.daapi.view.tooltips.ho_lobby_builders', HO_TOOLTIPS.HO_COMMON_SET), ('holiday_ops.gui.Scaleform.daapi.view.tooltips.tankman_builders', HO_TOOLTIPS.TANKMAN_SET)])
    registerScaleformLobbyPackages(('holiday_ops.gui.impl.lobby', 'holiday_ops.gui.Scaleform.daapi.view.lobby'))
    registerLifecycleHandledSubViews([VIEW_ALIAS.HOLIDAY_OPS])
