# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: last_stand/scripts/client/last_stand/gui/scaleform/daapi/view/battle/damage_panel.py
from __future__ import absolute_import
from gui.battle_control.arena_info.settings import INVALIDATE_OP
from gui.Scaleform.daapi.view.battle.shared.damage_panel import DamagePanel

class LSDamagePanel(DamagePanel):

    def updateVehiclesInfo(self, updated, arenaDP):
        updated = [ item for item in updated if item[0] & INVALIDATE_OP.VEHICLE_INFO ]
        if updated:
            super(LSDamagePanel, self).updateVehiclesInfo(updated, arenaDP)
