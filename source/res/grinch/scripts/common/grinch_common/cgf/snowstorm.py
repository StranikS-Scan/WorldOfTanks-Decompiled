# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/common/grinch_common/cgf/snowstorm.py
from __future__ import absolute_import
import CGF
import Triggers
from cgf_script.registration import registerComponent, ComponentProperty

@registerComponent
class GrinchSnowstormTriggerComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchSnowstormTriggerComponent'
    domain = CGF.Domain.All
    trigger = ComponentProperty(type=CGF.PropertyType.Link, editorName='AreaTrigger', value=Triggers.AreaTriggerComponent)

    def __init__(self):
        self.enterReactionId = None
        self.exitReactionId = None
        return


@registerComponent
class GrinchSnowstormTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchSnowstormTarget'
    domain = CGF.Domain.All
