# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/visual_script_client/grinch_progression_blocks.py
from __future__ import absolute_import
from visual_script import ASPECT
from visual_script.block import Meta, Block
from visual_script.dependency import dependencyImporter
dependency, grinch_skeletons_battle_controller, grinch_skeletons_progression_controller, periodic_battles_models = dependencyImporter('helpers.dependency', 'grinch.skeletons.battle_controller', 'grinch_progression.skeletons.game_controller', 'gui.periodic_battles.models')

class GrinchProgressionMeta(Meta):

    @classmethod
    def blockColor(cls):
        pass

    @classmethod
    def blockCategory(cls):
        pass

    @classmethod
    def blockIcon(cls):
        pass

    @classmethod
    def blockAspects(cls):
        return [ASPECT.CLIENT, ASPECT.HANGAR]


class SelectGrinchBattle(Block, GrinchProgressionMeta):
    __grinchCtrl = dependency.descriptor(grinch_skeletons_battle_controller.IGrinchController)

    def __init__(self, *args, **kwargs):
        super(SelectGrinchBattle, self).__init__(*args, **kwargs)
        self._in = self._makeEventInputSlot('in', self._execute)
        self._out = self._makeEventOutputSlot('out')

    def _execute(self):
        self.__grinchCtrl.selectMode()
        self._out.call()
