# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/common/grinch_common/visual_script_common/__init__.py
from __future__ import absolute_import
from visual_script.misc import ASPECT
from visual_script.registrar import VSBlockRegistrar
from grinch_common.visual_script_common import arena_blocks, cgf_blocks, vehicle_blocks
g_blockRegistrar = VSBlockRegistrar(ASPECT.CLIENT, ASPECT.SERVER)
g_blockRegistrar.regBlocksFromModule(arena_blocks)
g_blockRegistrar.regBlocksFromModule(cgf_blocks)
g_blockRegistrar.regBlocksFromModule(vehicle_blocks)
