# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/web/ui/holiday_ops_ui.py
from __future__ import absolute_import
from holiday_ops.gui.Scaleform.genConsts.TOOLTIPS_CONSTANTS import TOOLTIPS_CONSTANTS as HO_TOOLTIPS
from web.web_client_api import w2c, w2capi, W2CSchema, Field
from web.web_client_api.ui import UtilWebApi

class _ShowResourceTooltipSchema(W2CSchema):
    args = Field(required=False, type=dict)
    x = Field(required=True, type=int)
    y = Field(required=True, type=int)


class HolidayOpsUtilWebMixin(UtilWebApi):

    @w2c(_ShowResourceTooltipSchema, 'show_random_resource_tooltip')
    def showRandomResourceTooltip(self, cmd):
        self._getTooltipMgr().onCreateWulfTooltip(HO_TOOLTIPS.HO_RANDOM_RESOURCE, [cmd.args['resourceValue'], cmd.args['isShownFromStore']], cmd.x, cmd.y)

    @w2c(_ShowResourceTooltipSchema, 'show_resource_tooltip')
    def showResourceTooltip(self, cmd):
        self._getTooltipMgr().onCreateWulfTooltip(HO_TOOLTIPS.HO_RESOURCE_FOR_SHOP, [cmd.args['type']], cmd.x, cmd.y)

    @w2c(_ShowResourceTooltipSchema, 'show_resource_list_tooltip')
    def showResourceListTooltip(self, cmd):
        self._getTooltipMgr().onCreateWulfTooltip(HO_TOOLTIPS.HO_RESOURCE_LIST, [], cmd.x, cmd.y)

    @w2c(_ShowResourceTooltipSchema, 'show_restriction_tooltip')
    def showRestrictionTooltip(self, cmd):
        self._getTooltipMgr().onCreateWulfTooltip(HO_TOOLTIPS.HO_REWARD_KIT_RESTRICTION, [cmd.args['count'],
         cmd.args['maxCount'],
         cmd.args['isLastDay'],
         cmd.args['countdownTimestamp']], cmd.x, cmd.y)


@w2capi(name='util', key='action', finiHandlerName='_utilFini')
class HolidayOpsUtilWebApi(HolidayOpsUtilWebMixin):
    pass
