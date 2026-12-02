# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/common/grinch_common/cgf/common_components.py
from __future__ import absolute_import
import CGF
from cgf_script.registration import ComponentProperty, registerComponent

@registerComponent
class GrinchTeamComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchTeamComponent'
    domain = CGF.Domain.All
    team = ComponentProperty(type=CGF.PropertyType.Int, editorName='team', value=0)


@registerComponent
class GrinchVulnerabilityConfigComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchVulnerabilityConfigComponent'
    domain = CGF.Domain.All
    team = ComponentProperty(type=CGF.PropertyType.Int, editorName='team', value=1)
    ownerId = ComponentProperty(type=CGF.PropertyType.Int, editorName='ownerId', value=1)
    debuffDuration = ComponentProperty(type=CGF.PropertyType.Float, editorName='debuffDuration', value=10.0)
    receivedDamageFactor = ComponentProperty(type=CGF.PropertyType.Float, editorName='receivedDamageFactor', value=0.5)
    blockers = ComponentProperty(type=CGF.PropertyType.StringList, editorName='blockers', value=[])
    activationDelay = ComponentProperty(type=CGF.PropertyType.Float, editorName='activationDelay', value=0.0)
    startingDamage = ComponentProperty(type=CGF.PropertyType.Int, editorName='startingDamage', value=0)


class OnLinkedDisappearPrefabSpawner(object):
    category = 'Grinch'
    domain = CGF.Domain.All
    prefab = ComponentProperty(type=CGF.PropertyType.String, editorName='prefab', value='', annotations={'path': '*.prefab'})
    useTransform = ComponentProperty(type=CGF.PropertyType.Bool, editorName='Use Transform', value=True)
    linkedComponent = None
