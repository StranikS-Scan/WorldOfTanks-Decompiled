# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/common/grinch_common/cgf/healing_base.py
from __future__ import absolute_import
import CGF
import Triggers
from cgf_script.registration import ComponentProperty, registerComponent

@registerComponent
class GrinchHealingBaseComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchHealingBaseComponent'
    domain = CGF.Domain.All
    trigger = ComponentProperty(type=CGF.PropertyType.Link, editorName='AreaTrigger', value=Triggers.AreaTriggerComponent)

    def __init__(self):
        self.enterReactionID = None
        self.exitReactionID = None
        return


@registerComponent
class IsAtHealBaseComponent(object):
    category = 'Grinch'
    editorTitle = 'IsAtHealBaseComponent'
    domain = CGF.Domain.All
