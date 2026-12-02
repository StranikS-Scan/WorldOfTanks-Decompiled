# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/helpers/bots.py
from __future__ import absolute_import
import unicodedata
from constants import ARENA_BONUS_TYPE
from constants import LocalizableBotName, BotNamingType, IS_DEVELOPMENT
from items import tankmen, vehicles
from helpers import getLanguageCode, i18n
_NAME_FORMAT_CREW_WINBACK = u'{0}_{1}'
_NAME_FORMAT_CREW = ':{0} {1}:'
_DEV_PREFIX_FORMAT_CREW = '{0}_{1}_{2} '
_DEV_PREFIX_FORMAT_VEHICLE = '[{0}] '
_DEV_PREFIX_FORMAT_CUSTOM = '[{0}] '
_BOT_MASTER_NAME_FORMAT = ' ({0})'
_WINBACK_ENGLISH_CREW_CODES = ('ru', 'be', 'uk')

def preprocessBotName(name, arenaBonusType=ARENA_BONUS_TYPE.REGULAR):
    namingType, args = LocalizableBotName.parse(name)
    languageCode = getLanguageCode()
    if namingType == BotNamingType.CREW_MEMBER:
        nationID, firstNameID, lastNameID = args
        nationConfig = tankmen.getNationConfig(nationID)
        firstName = i18n.convert(nationConfig.getFirstName(firstNameID))
        lastName = i18n.convert(nationConfig.getLastName(lastNameID))
        if IS_DEVELOPMENT:
            name = _DEV_PREFIX_FORMAT_CREW.format(nationID, firstNameID, lastNameID) + name
        elif arenaBonusType == ARENA_BONUS_TYPE.WINBACK:
            if languageCode in _WINBACK_ENGLISH_CREW_CODES and nationID == 0:
                firstName = i18n.convert(i18n.makeString('#ussr_crew_en:names/rusn{}'.format(firstNameID)))
                lastName = i18n.convert(i18n.makeString('#ussr_crew_en:names/rus{}'.format(lastNameID)))
            name = _removeSpecialSymbols(_NAME_FORMAT_CREW_WINBACK.format(firstName, lastName))
        else:
            name = _NAME_FORMAT_CREW.format(firstName, lastName)
    elif namingType == BotNamingType.VEHICLE_MODEL:
        uniqueIndex, nationID, vehicleTypeID = args
        name = i18n.convert(vehicles.g_cache.vehicle(nationID, vehicleTypeID).shortUserString)
        if IS_DEVELOPMENT:
            name = _DEV_PREFIX_FORMAT_VEHICLE.format(uniqueIndex) + name
    elif namingType == BotNamingType.CUSTOM:
        uniqueIndex, stringKey = args
        name = i18n.makeString(stringKey)
        if IS_DEVELOPMENT:
            name = _DEV_PREFIX_FORMAT_CUSTOM.format(uniqueIndex) + name
    elif namingType == BotNamingType.MASTER:
        uniqueIndex, stringKey, masterName, _ = args
        name = i18n.makeString(stringKey)
        if masterName:
            name += _BOT_MASTER_NAME_FORMAT.format(masterName)
        if IS_DEVELOPMENT:
            name = _DEV_PREFIX_FORMAT_CUSTOM.format(uniqueIndex) + name
    return name


def _removeSpecialSymbols(unicodeStr):
    normalized = unicodedata.normalize('NFD', unicodeStr)
    shaved = ''.join((x for x in normalized if not unicodedata.combining(x)))
    return i18n.encodeUtf8(unicodedata.normalize('NFC', shaved))
