# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: new_year/scripts/client/new_year/gui/game_control/ny_window_helper.py
from new_year.skeletons.new_year import INyWindowHelper

class NyWindowHelper(INyWindowHelper):
    __slots__ = ('__windowLocks',)

    def __init__(self):
        self.__windowLocks = set()

    def isLocked(self, windowTag):
        return windowTag in self.__windowLocks

    def lock(self, windowTag):
        self.__windowLocks.add(windowTag)

    def unlock(self, windowTag):
        self.__windowLocks.remove(windowTag)
