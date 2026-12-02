# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: new_year/scripts/client/new_year/interactive_state_machine/context.py
from new_year.skeletons.i_sm_queue_context import IQueueContext

class QueueContext(IQueueContext):
    __slots__ = ('wasInBattle', 'isLocked', 'firstBattleLatch')

    def __init__(self):
        super(QueueContext, self).__init__()
        self.reset()

    def reset(self):
        self.wasInBattle = False
        self.isLocked = False
        self.firstBattleLatch = False
