# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch/scripts/client/grinch/gui/prb_control/entities/squad/actions_validator.py
from __future__ import absolute_import
from CurrentVehicle import g_currentVehicle
from constants import BATTLE_MODE_VEH_TAGS_EXCEPT_EVENT
from gui.periodic_battles.prb_control.actions_validator import SquadPrimeTimeValidator
from gui.prb_control.entities.base.squad.actions_validator import SquadActionsValidator, SquadVehiclesValidator
from gui.prb_control.entities.base.actions_validator import ActionsValidatorComposite
from gui.prb_control.entities.base.unit.actions_validator import CommanderValidator
from gui.prb_control.entities.random.squad.actions_validator import SquadRestrictionsVehiclesValidator
from gui.prb_control.items import ValidationResult
from gui.prb_control.settings import UNIT_RESTRICTION
from grinch.gui.prb_control.settings import GRINCH_UNIT_RESTRICTION
from grinch.skeletons.battle_controller import IGrinchController
from helpers import dependency
PLATOON_RESTRICTED_VEHICLE_TAGS = ('role_LT_wheeled', 'scout', 'mediumTank', 'heavyTank', 'AT-SPG', 'SPG')

def getRestrictedVehicleClassTag(vehicleTags):
    for tag in PLATOON_RESTRICTED_VEHICLE_TAGS:
        if tag in vehicleTags:
            return tag

    return None


class GrinchSquadStateValidator(SquadPrimeTimeValidator):
    __grinchCtrl = dependency.descriptor(IGrinchController)

    def _getController(self):
        return self.__grinchCtrl


class GrinchSquadVehiclesValidator(SquadVehiclesValidator):

    def _isValidMode(self, vehicle):
        return vehicle.isEvent and not bool(vehicle.tags & BATTLE_MODE_VEH_TAGS_EXCEPT_EVENT)


class GrinchSquadActionsValidator(SquadActionsValidator):

    def _createStateValidator(self, entity):
        return GrinchSquadStateValidator(entity)

    def _createVehiclesValidator(self, entity):
        return ActionsValidatorComposite(entity, [GrinchSquadVehiclesValidator(entity)])

    def _createSlotsValidator(self, entity):
        baseValidator = super(GrinchSquadActionsValidator, self)._createSlotsValidator(entity)
        return ActionsValidatorComposite(entity, validators=[baseValidator, BalancedSquadSlotsValidator(entity), GrinchRoleValidator(entity)])


class GrinchRoleValidator(SquadRestrictionsVehiclesValidator):

    def _validate(self):
        pInfo = self._entity.getPlayerInfo()
        result = super(GrinchRoleValidator, self)._validate()
        if pInfo.isReady or not g_currentVehicle.isPresent():
            return result
        hasSlot, tagsWithoutSlot = self._entity.hasSlotForVehicle(g_currentVehicle.item)
        if not hasSlot:
            result = ValidationResult(False, GRINCH_UNIT_RESTRICTION.ROLE_FULL, ctx={'tags': tagsWithoutSlot})
        return result


class BalancedSquadSlotsValidator(CommanderValidator):

    def _validate(self):
        stats = self._entity.getStats()
        pInfo = self._entity.getPlayerInfo()
        return ValidationResult(False, UNIT_RESTRICTION.COMMANDER_VEHICLE_NOT_SELECTED) if stats.occupiedSlotsCount > 1 and not pInfo.isReady else super(BalancedSquadSlotsValidator, self)._validate()
