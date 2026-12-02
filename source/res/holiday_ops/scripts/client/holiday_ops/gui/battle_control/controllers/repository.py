# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/battle_control/controllers/repository.py
from __future__ import absolute_import
from gui.battle_control.controllers.repositories import ClassicControllersRepository
from gui.shared.system_factory import registerDynamicBattleControllerRepo
from holiday_ops.gui.battle_control.controllers.sound_ctrls.holiday_ops_battle_sounds import HolidayOpsSoundController

class HolidayOpsControllerRepository(ClassicControllersRepository):
    __slots__ = ()

    @classmethod
    def create(cls, setup):
        repository = super(HolidayOpsControllerRepository, cls).create(setup)
        repository.addController(HolidayOpsSoundController())
        return repository


def registerHolidayOpsBattleRepo():
    registerDynamicBattleControllerRepo(HolidayOpsControllerRepository)
