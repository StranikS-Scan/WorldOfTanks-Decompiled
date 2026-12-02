# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/exception.py
from __future__ import absolute_import
from holiday_ops_common.ho_constants import YEARS_INFO
from soft_exception import SoftException

class HOSoftException(SoftException):

    def __init__(self, msg, *args):
        super(HOSoftException, self).__init__()
        self.msg = msg
        self.args = args

    def __str__(self):
        return 'HO{}: {} {}'.format(YEARS_INFO.CURRENT_YEAR, self.msg, self.args)
