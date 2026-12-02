# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/visual_script_client/enum_types.py
from __future__ import absolute_import
from typing import Any
from visual_script.type import VScriptEnum
from grinch_common.grinch_constants import MissileLauncherStatuses
from visual_script.misc import ASPECT

class MissileLauncherStateEnum(VScriptEnum):

    @classmethod
    def vs_name(cls):
        pass

    @classmethod
    def vs_enum(cls):
        return MissileLauncherStatuses

    @classmethod
    def vs_aspects(cls):
        return [ASPECT.CLIENT]
