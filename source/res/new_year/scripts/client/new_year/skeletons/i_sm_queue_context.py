# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: new_year/scripts/client/new_year/skeletons/i_sm_queue_context.py


class IQueueContext(object):
    wasInBattle = False
    isLocked = False
    firstBattleLatch = False

    def reset(self):
        raise NotImplementedError
