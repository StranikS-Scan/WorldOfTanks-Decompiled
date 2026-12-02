# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/server_events/recruit_helper.py
from __future__ import absolute_import
from constants import ENDLESS_TOKEN_TIME
from gui.impl import backport
from gui.impl.gen import R
from gui.Scaleform.locale.RES_ICONS import RES_ICONS
from gui.server_events.recruit_helper import getRecruitInfo, _TokenRecruitInfo
from holiday_ops_common.ho_constants import YEARS_INFO
from items import tankmen
DEFAULT_HO_GIRL = 'tman_template::true:ny{}_girl_1:210063:::brotherhood:100:ny{}defaultGirl:'.format(YEARS_INFO.CURRENT_YEAR, YEARS_INFO.CURRENT_YEAR)
HO_SOURCE_GROUP = 'ny{}defaultGirl'.format(YEARS_INFO.CURRENT_YEAR)

def _getDefaultHOGirl():
    tokenData = tankmen.getRecruitInfoFromToken(DEFAULT_HO_GIRL)
    return None if tokenData is None else _DefaultHOGirlInfo(DEFAULT_HO_GIRL, ENDLESS_TOKEN_TIME, **tokenData)


def _getObtainedHOGirl(tokenId):
    tokenData = tankmen.getRecruitInfoFromToken(tokenId)
    return None if tokenData is None else _ObtainedHOGirlInfo(tokenId, ENDLESS_TOKEN_TIME, **tokenData)


def getHORecruitInfo(recruitID):
    if HO_SOURCE_GROUP in recruitID:
        if recruitID == DEFAULT_HO_GIRL:
            return _getDefaultHOGirl()
        return _getObtainedHOGirl(recruitID)
    return getRecruitInfo(recruitID)


class HOTokenRecruitInfo(_TokenRecruitInfo):

    def getSpecialIcon(self):
        return RES_ICONS.getSpecialIcon(self._icon)


class _DefaultHOGirlInfo(HOTokenRecruitInfo):

    def __init__(self, *args, **kwargs):
        super(_DefaultHOGirlInfo, self).__init__(*args, **kwargs)
        self._sourceID = 'ny{}defaultGirl'.format(YEARS_INFO.CURRENT_YEAR)

    def getFullUserName(self):
        return backport.text(R.strings.holiday_ops.levelsRewards.tankWoman())

    def getSpecialIcon(self):
        return RES_ICONS.MAPS_ICONS_TANKMEN_ICONS_SPECIAL_GIRL_EMPTY


class _ObtainedHOGirlInfo(HOTokenRecruitInfo):

    def __init__(self, *args, **kwargs):
        super(_ObtainedHOGirlInfo, self).__init__(*args, **kwargs)
        self._sourceID = self._group
