# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/gui/Scaleform/daapi/view/battle/ribbons_panel.py
from __future__ import absolute_import
from typing import TYPE_CHECKING
from grinch.gui.Scaleform.daapi.view.battle import ribbons_aggregator
from grinch.gui.Scaleform.genConsts.GRINCH_BATTLE_EFFICIENCY_TYPES import GRINCH_BATTLE_EFFICIENCY_TYPES
from gui.Scaleform.daapi.view.battle.shared.ribbons_panel import BattleRibbonsPanel, _RIBBON_SOUNDS_ENABLED, _SOUNDS
from gui.Scaleform.genConsts.BATTLE_EFFICIENCY_TYPES import BATTLE_EFFICIENCY_TYPES
from gui.battle_control import avatar_getter
from gui.impl import backport
from gui.impl.gen import R
if TYPE_CHECKING:
    from typing import Optional, List

class GrinchRibbonsPanel(BattleRibbonsPanel):
    _SHOW_GRINCH_RIBBON_BLEED_SOUND_NOTIFICATION = 'grinch_show_ribbon_bleed'
    _SHOW_GRINCH_RIBBON_HEAL_SOUND_NOTIFICATION = 'grinch_show_ribbon_heal'
    _SHOW_GRINCH_RIBBON_SNOWSTORM_SOUND_NOTIFICATION = 'grinch_show_ribbon_snowstorm_damage'
    _SOUND_NOTIFICATIONS = {GRINCH_BATTLE_EFFICIENCY_TYPES.RAGE: _SHOW_GRINCH_RIBBON_BLEED_SOUND_NOTIFICATION,
     BATTLE_EFFICIENCY_TYPES.VEHICLE_HEALTH_ADDED: _SHOW_GRINCH_RIBBON_HEAL_SOUND_NOTIFICATION,
     GRINCH_BATTLE_EFFICIENCY_TYPES.DAMAGED_BY_SNOWSTORM: _SHOW_GRINCH_RIBBON_SNOWSTORM_SOUND_NOTIFICATION}

    def __init__(self):
        super(GrinchRibbonsPanel, self).__init__(ribbonsAggregator=ribbons_aggregator.createRibbonsAggregator())

    def _getRibbonsConfig(self):
        config = super(GrinchRibbonsPanel, self)._getRibbonsConfig()
        config.extend([[GRINCH_BATTLE_EFFICIENCY_TYPES.TURRET_DEALT_DAMAGE, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.turretDealtDamage())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.BASE_DEFENDER_BONUS, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.baseDefenderBonus())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.ABILITY_ASSIST_BUFF, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.abilityAssistBuff())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.ABILITY_ASSIST_BLIZZARD, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.abilityAssistBlizzard())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.PRESENTS_DELIVERY, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.presentsDelivery())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.TURRET_DESTROYED, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.turretDestroyed())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.BLIZZARD_CAUSED_DAMAGE, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.blizzardCausedDamage())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.DAMAGED_BY_BLIZZARD, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.damagedByBlizzard())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.DAMAGED_BY_SNOWSTORM, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.damagedBySnowstorm())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.RAGE, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.rageDamage())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.DAMAGED_BY_DART, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.damageByDart())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.ABILITY_ASSIST_SONAR, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.abilityAssistSonar())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.DART_DAMAGE_CAUSED, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.dartDamageCaused())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.SONAR_CAUSED_DAMAGE, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.sonarCausedDamage())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.SONAR_DAMAGE, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.sonarDamage())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.MISSILE_DAMAGE_CAUSED, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.missileDamageCaused())],
         [GRINCH_BATTLE_EFFICIENCY_TYPES.MISSILE_DAMAGE_RECEIVED, backport.text(R.strings.grinch.ribbon.efficiencyRibbons.missileDamageReceived())]])
        return config

    def onShow(self, ribbonId):
        super(GrinchRibbonsPanel, self).onShow(ribbonId)
        notification = self._getNotification(ribbonId)
        if notification:
            self._playSound(notification)

    def onChange(self, ribbonId=None):
        notification = self._getNotification(ribbonId)
        if notification:
            self._playSound(notification)
        else:
            super(GrinchRibbonsPanel, self).onChange()

    def _getNotification(self, ribbonID):
        if ribbonID is None:
            return
        else:
            ribbon = self._ribbonsAggregator.getRibbon(ribbonID)
            return None if ribbon is None else self._SOUND_NOTIFICATIONS.get(ribbon.getType())

    def _playSound(self, eventName):
        if not self.isVisible or not _RIBBON_SOUNDS_ENABLED:
            return
        soundNotifications = avatar_getter.getSoundNotifications()
        if soundNotifications and hasattr(soundNotifications, 'play') and hasattr(soundNotifications, 'isPlaying'):
            for soundName in _SOUNDS:
                if soundNotifications.isPlaying(soundName):
                    break
            else:
                soundNotifications.play(eventName)
