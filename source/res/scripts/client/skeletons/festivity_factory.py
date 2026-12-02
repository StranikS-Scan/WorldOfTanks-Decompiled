# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/skeletons/festivity_factory.py


class IFestivityFactory(object):

    def getRequester(self):
        raise NotImplementedError

    def getRaidRequester(self):
        return None

    def getProcessor(self):
        raise NotImplementedError

    def getController(self):
        raise NotImplementedError

    def getDataSyncKey(self):
        raise NotImplementedError

    def getChildControllerInterface(self):
        raise NotImplementedError
