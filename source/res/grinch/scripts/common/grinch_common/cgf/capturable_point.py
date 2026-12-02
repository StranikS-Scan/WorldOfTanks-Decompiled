# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/common/grinch_common/cgf/capturable_point.py
from __future__ import absolute_import
import CGF
import Triggers
from cgf_script.registration import ComponentProperty, registerComponent

@registerComponent
class GrinchPointPenalty(object):
    category = 'Grinch'
    editorTitle = 'GrinchPointPenalty'
    domain = CGF.Domain.ServerEditor
    points = ComponentProperty(type=CGF.PropertyType.Int, editorName='points')


@registerComponent
class GrinchDefenceTurretEmplacement(object):
    category = 'Grinch'
    editorTitle = 'GrinchDefenceTurretEmplacement'
    domain = CGF.Domain.All


@registerComponent
class GrinchBaseTurretSpawnTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchBaseTurretSpawnTarget'
    editor = 'Base defence turret spawn'
    domain = CGF.Domain.All


@registerComponent
class GrinchBaseTurretComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchBaseTurretComponent'
    editor = 'Base defence turret tag'
    domain = CGF.Domain.All
    pointName = ComponentProperty(type=CGF.PropertyType.String, editorName='Base name')


@registerComponent
class GrinchAnnouncementCooldownComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchAnnouncementCooldownComponent'
    domain = CGF.Domain.All


class GrinchCapturablePointComponentDescr(object):
    category = 'Grinch'
    domain = CGF.Domain.All
    trigger = ComponentProperty(type=CGF.PropertyType.Link, editorName='AreaTrigger', value=Triggers.AreaTriggerComponent)
    capturablePointName = ComponentProperty(type=CGF.PropertyType.String, editorName='capturablePointName')
    maxPoints = ComponentProperty(type=CGF.PropertyType.Int, editorName='Max points for capture')
    pointsForInvader = ComponentProperty(type=CGF.PropertyType.Int, editorName='Points for one invader')
    rollbackPoints = ComponentProperty(type=CGF.PropertyType.Int, editorName='Amount of rollback points in 1 second')
