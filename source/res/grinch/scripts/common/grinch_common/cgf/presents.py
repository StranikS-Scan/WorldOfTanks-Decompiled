# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/common/grinch_common/cgf/presents.py
from __future__ import absolute_import
import CGF
import Triggers
from cgf_script.registration import registerComponent, ComponentProperty
SMALL_PRESENT_POINTS = 1
BIG_PRESENT_POINTS = 7

@registerComponent
class PresentSunflowerHolder(object):
    category = 'Grinch'
    editorTitle = 'PresentSunflowerHolder'
    domain = CGF.Domain.All
    count = ComponentProperty(type=CGF.PropertyType.Int, editorName='count', value=50)
    radius = ComponentProperty(type=CGF.PropertyType.Float, editorName='radius', value=40)

    def __init__(self):
        self.__positions = []

    def release(self, pos):
        self.__positions.append(pos)

    def acquire(self, root):
        positions = self.__positions
        if not positions:
            return None
        else:
            pos = min(positions, key=root.flatDistSqrTo)
            positions.remove(pos)
            return pos


@registerComponent
class PresentSunflowerSeed(object):
    category = 'Grinch'
    editorTitle = 'PresentSunflowerSeed'
    domain = CGF.Domain.All


@registerComponent
class PresentPickupAreaTriggerComponent(object):
    category = 'Grinch'
    editorTitle = 'PresentPickupAreaTriggerComponent'
    domain = CGF.Domain.All
    trigger = ComponentProperty(type=CGF.PropertyType.Link, editorName='AreaTrigger', value=Triggers.AreaTriggerComponent)

    def __init__(self):
        self.reactionID = None
        return


@registerComponent
class PresentDeliveryAreaTriggerComponent(object):
    category = 'Grinch'
    editorTitle = 'PresentDeliveryAreaTriggerComponent'
    domain = CGF.Domain.All
    trigger = ComponentProperty(type=CGF.PropertyType.Link, editorName='AreaTrigger', value=Triggers.AreaTriggerComponent)

    def __init__(self):
        self.enterReactionID = None
        self.exitReactionID = None
        return


class DeliverableComponent(object):
    category = 'Grinch'
    domain = CGF.Domain.All
    amount = None

    def __init__(self):
        self.beingPickedUp = False


@registerComponent
class PresentDeliverableComponent(DeliverableComponent):
    editorTitle = 'PresentDeliverableComponent'
    amount = ComponentProperty(type=CGF.PropertyType.Int, editorName='amount', value=SMALL_PRESENT_POINTS)


@registerComponent
class BigPresentDeliverableComponent(DeliverableComponent):
    editorTitle = 'BigPresentDeliverableComponent'
    amount = ComponentProperty(type=CGF.PropertyType.Int, editorName='amount', value=BIG_PRESENT_POINTS)


@registerComponent
class HomebaseComponent(object):
    category = 'Grinch'
    editorTitle = 'HomebaseComponent'
    domain = CGF.Domain.All
    team = ComponentProperty(type=CGF.PropertyType.Int, editorName='Team', value=1)


@registerComponent
class IsAtHomebaseComponent(object):
    category = 'Grinch'
    editorTitle = 'IsAtHomebaseComponent'
    domain = CGF.Domain.All
    base = ComponentProperty(type=CGF.PropertyType.Link, value=CGF.GameObject)

    def __init__(self, base):
        self.base = base


@registerComponent
class DeliveredPresentComponent(object):
    category = 'Grinch'
    editorTitle = 'DeliveredPresentComponent'
    domain = CGF.Domain.All
    base = ComponentProperty(type=CGF.PropertyType.Link, value=CGF.GameObject)
    amount = ComponentProperty(type=CGF.PropertyType.Int, editorName='amount', value=1)

    def __init__(self, base, amount):
        self.base = base
        self.amount = amount


@registerComponent
class StolenPresentsComponent(object):
    category = 'Grinch'
    editorTitle = 'StolenPresentsComponent'
    domain = CGF.Domain.All
    amount = ComponentProperty(type=CGF.PropertyType.Int, value=0)
    amountBig = ComponentProperty(type=CGF.PropertyType.Int, value=0)

    def increment(self):
        self.amount += 1

    def incrementBig(self):
        self.amountBig += 1


@registerComponent
class GrinchPresentCoreSpawnTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchPresentCoreSpawnTarget'
    domain = CGF.Domain.All


@registerComponent
class GrinchPresentEarlygameSpawnTargetA(object):
    category = 'Grinch'
    editorTitle = 'GrinchPresentEarlygameSpawnTargetA'
    domain = CGF.Domain.All


@registerComponent
class GrinchPresentEarlygameSpawnTargetB(object):
    category = 'Grinch'
    editorTitle = 'GrinchPresentEarlygameSpawnTargetB'
    domain = CGF.Domain.All


@registerComponent
class GrinchPresentEarlygameSpawnTargetC(object):
    category = 'Grinch'
    editorTitle = 'GrinchPresentEarlygameSpawnTargetC'
    domain = CGF.Domain.All


@registerComponent
class GrinchPresentEarlygameSpawnTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchPresentEarlygameSpawnTarget'
    domain = CGF.Domain.All


@registerComponent
class GrinchPresentMidgameSpawnTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchPresentMidgameSpawnTarget'
    domain = CGF.Domain.All


@registerComponent
class GrinchPresentLategameSpawnTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchPresentLategameSpawnTarget'
    domain = CGF.Domain.All


@registerComponent
class GrinchPresentIslandSpawnTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchPresentIslandSpawnTarget'
    domain = CGF.Domain.All


@registerComponent
class GrinchCaptureRewardSpawnTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchCaptureRewardSpawnTarget'
    domain = CGF.Domain.All


@registerComponent
class GrinchPresentCenterSpawnTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchPresentCenterSpawnTarget'
    domain = CGF.Domain.All


@registerComponent
class GrinchPresentOutskirtSpawnTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchPresentOutskirtSpawnTarget'
    domain = CGF.Domain.All


@registerComponent
class GrinchBigPresentSpawnTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchBigPresentSpawnTarget'
    domain = CGF.Domain.All


@registerComponent
class GrinchBotSpawnTarget(object):
    category = 'Grinch'
    editorTitle = 'GrinchBotSpawnTarget'
    domain = CGF.Domain.All


@registerComponent
class GrinchNavmeshPositionTrackerComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchNavmeshPositionTrackerComponent'
    domain = CGF.Domain.Server
    lastNavmeshValidPosition = ComponentProperty(type=CGF.PropertyType.Vector3, editorName='Last Navmesh Valid Position', value=(0, 0, 0))
    girth = ComponentProperty(type=CGF.PropertyType.String, editorName='Girth value for the navmesh', value='')


@registerComponent
class GrinchNavmeshPositionHolderComponent(object):
    category = 'Grinch'
    editorTitle = 'GrinchNavmeshPositionHolderComponent'
    domain = CGF.Domain.Server
    lastNavmeshValidPosition = ComponentProperty(type=CGF.PropertyType.Vector3, editorName='The last Vehicle valid position on Navmesh', value=(0, 0, 0))
    girth = ComponentProperty(type=CGF.PropertyType.String, editorName='Girth value for the Navmesh', value='')
    holderVehicleID = ComponentProperty(type=CGF.PropertyType.Int, editorName='The ID of a vehicle that has been carrier of the present', value=0)
    lastActualPosition = ComponentProperty(type=CGF.PropertyType.Vector3, editorName='The last actual position of the vehicle before destruction', value=(0, 0, 0))


@registerComponent
class GrinchPresentInAbyss(object):
    category = 'Grinch'
    editorTitle = 'GrinchPresentInAbyss'
    domain = CGF.Domain.Server
