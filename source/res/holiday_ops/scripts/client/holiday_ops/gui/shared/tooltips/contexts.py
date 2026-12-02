# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/shared/tooltips/contexts.py
from __future__ import absolute_import
from gui.shared.tooltips.contexts import HangarContext
from holiday_ops.gui.server_events import recruit_helper

class HONotRecruitedTankmanContext(HangarContext):

    def buildItem(self, recruitID):
        return recruit_helper.getHORecruitInfo(recruitID)
