# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/visual_script_client/__init__.py
from __future__ import absolute_import
from holiday_ops.visual_script_client import ho_blocks, winter_raid_entrypoint_blocks
from visual_script.registrar import VSBlockRegistrar
from visual_script.misc import ASPECT
g_blockRegistrar = VSBlockRegistrar(ASPECT.CLIENT, ASPECT.HANGAR)
g_blockRegistrar.regBlocksFromModule(ho_blocks)
g_blockRegistrar.regBlocksFromModule(winter_raid_entrypoint_blocks)
g_blockRegistrar.regTypesFromModule(winter_raid_entrypoint_blocks)
