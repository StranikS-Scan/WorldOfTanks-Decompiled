# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/cgf/components.py
from __future__ import absolute_import
import CGF
from cgf_script.registration import registerComponent, ComponentProperty
from constants import NULL_ENTITY_ID

class ExpirableBase(object):
    dynComponentName = ComponentProperty(type=CGF.PropertyType.String, value='', editorName='dynComponentName')
    endTime = ComponentProperty(type=CGF.PropertyType.Float, value=0.0, editorName='endTime')
    startTime = ComponentProperty(type=CGF.PropertyType.Float, value=0.0, editorName='startTime')
    hasBeenChanged = ComponentProperty(type=CGF.PropertyType.Bool, value=False, editorName='hasBeenChanged')

    def __init__(self):
        super(ExpirableBase, self).__init__()
        self.vehId = NULL_ENTITY_ID


@registerComponent
class ExpirableGrinchGlue(ExpirableBase):
    category = 'Grinch'
    editorTitle = 'Expirable Grinch Glue'
    domain = CGF.Domain.Client


@registerComponent
class ExpirableGrinchFrost(ExpirableBase):
    category = 'Grinch'
    editorTitle = 'Expirable Grinch Frost'
    domain = CGF.Domain.Client


@registerComponent
class ExpirableGrinchSonarMarked(ExpirableBase):
    category = 'Grinch'
    editorTitle = 'Expirable Grinch Sonar Marked'
    domain = CGF.Domain.Client


@registerComponent
class ExpirableGrinchSonarRevealed(ExpirableBase):
    category = 'Grinch'
    editorTitle = 'Expirable Grinch Sonar Revealed'
    domain = CGF.Domain.Client


@registerComponent
class ExpirableChasedByMissile(ExpirableBase):
    category = 'Grinch'
    editorTitle = 'Expirable Chased By Missile'
    domain = CGF.Domain.Client


@registerComponent
class ExpirableHealingInterrupted(ExpirableBase):
    category = 'Grinch'
    editorTitle = 'Expirable Healing Interrupted'
    domain = CGF.Domain.Client
    currentEndTime = ComponentProperty(type=CGF.PropertyType.Float, value=0.0, editorName='currentEndTime')


@registerComponent
class ExpirableStealth(ExpirableBase):
    category = 'Grinch'
    editorTitle = 'Grinch Stealth Expirable'
    domain = CGF.Domain.Client


@registerComponent
class ExpirableRage(ExpirableBase):
    category = 'Grinch'
    editorTitle = 'Grinch Rage Expirable'
    domain = CGF.Domain.Client


@registerComponent
class ExpirableUndead(ExpirableBase):
    category = 'Grinch'
    editorTitle = 'Grinch Undead Expirable'
    domain = CGF.Domain.Client


@registerComponent
class VehicleInBase(object):
    category = 'Grinch'
    editorTitle = 'Vehicle In Base'
    domain = CGF.Domain.Client
