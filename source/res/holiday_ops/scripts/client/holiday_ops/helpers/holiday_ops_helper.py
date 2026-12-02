# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/holiday_ops_helper.py
from __future__ import absolute_import
from builtins import str
from future.utils import viewitems
import typing
from account_helpers import AccountSettings
from account_helpers.AccountSettings import HolidayOps
from constants import LOOTBOX_TOKEN_PREFIX
from gui.impl import backport
from gui.impl.gen import R
from holiday_ops.gui.impl.lobby.tooltips.ny_discount_reward_tooltip import NyDiscountRewardTooltip
from gui.server_events.bonuses import BlueprintsBonusSubtypes
from gui.shared.gui_items.loot_box import NewYearLootBoxes
from gui.shared.utils.requesters.tokens_requester import TOTAL_KEY
from helpers import dependency, getLanguageCode, int2roman
from holiday_ops.gui.ho_constants import HO_LEVEL_PREFIX
from holiday_ops.gui.server_events.events_constants import CELEBRITY_MARATHON_PREFIX, CELEBRITY_QUESTS_PREFIX
from holiday_ops.helpers.gift_machine_helper import getCoinToken, getCoinType
from holiday_ops.skeletons.game_control import IHolidayOpsController
from items.components.crew_books_constants import CREW_BOOK_RARITY
from holiday_ops_common.ho_constants import HOATMReward
from shared_utils import first
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from holiday_ops_common.configs.general_config import GeneralConfig
    from holiday_ops_common.configs.sack_owner_config import SackOwnerConfig
    from holiday_ops_common.configs.mastery_challenge_reward_config import MasteryChallengeRewardConfig
_ARABIC_NUMBERS_LANGUAGE_CODES = ('ko', 'no')
IS_ROMAN_NUMBERS_ALLOWED = getLanguageCode() not in _ARABIC_NUMBERS_LANGUAGE_CODES
_BONUSES_ORDER = ({'bonusName': 'tmanToken'},
 {'bonusName': 'battleToken',
  'tagStartsWith': LOOTBOX_TOKEN_PREFIX},
 {'bonusName': 'entitlements'},
 {'bonusName': 'crewBooks',
  'tag': CREW_BOOK_RARITY.PERSONAL},
 {'bonusName': 'dossier',
  'tag': 'isPrefixBadge'},
 {'bonusName': 'customizations',
  'tag': 'style'},
 {'bonusName': 'customizations'},
 {'bonusName': 'dossier'},
 {'bonusName': 'vehicles'},
 {'bonusName': 'slots'},
 {'bonusNameStartsWith': 'BlueprintNation'},
 {'bonusNameStartsWith': 'Blueprint'},
 {'bonusName': 'goodies'},
 {'bonusName': 'crewBooks'})
_NATION_ORDER = ('ussr', 'italy', 'germany', 'usa', 'china', 'france', 'uk', 'japan', 'sweden', 'czech', 'poland')
BLUEPRINT_NATION_ORDER = tuple(('{}_{}'.format(BlueprintsBonusSubtypes.NATION_FRAGMENT, n) for n in _NATION_ORDER))
CREEBOOK_NATION_ORDER = tuple(('{}_{}'.format(CREW_BOOK_RARITY.CREW_RARE, n) for n in _NATION_ORDER))
CREW_BOOK_TYPES = (CREW_BOOK_RARITY.PERSONAL,
 CREW_BOOK_RARITY.UNIVERSAL_GUIDE,
 CREW_BOOK_RARITY.CREW_COMMON,
 CREW_BOOK_RARITY.CREW_EPIC,
 CREW_BOOK_RARITY.UNIVERSAL,
 CREW_BOOK_RARITY.UNIVERSAL_BROCHURE)
_TOKEN_TO_NAME = {}

def __getAdditionalNameBattleToken(bonus):
    tokens = list(bonus.getTokens())
    if not _TOKEN_TO_NAME:
        _TOKEN_TO_NAME.update({getCoinToken(): getCoinType(),
         HOATMReward.MARKETPLACE_TOKEN: HOATMReward.MARKETPLACE,
         HOATMReward.SACK_OWNER_TOKEN: HOATMReward.SACK_OWNER})
    for tokenID, userName in viewitems(_TOKEN_TO_NAME):
        if tokenID in tokens:
            return userName

    coinToken = getCoinToken()
    return 'lootBox' if any((t.startswith(LOOTBOX_TOKEN_PREFIX) and t != coinToken for t in tokens)) else bonus.getName()


def __getAdditionalNameCustomizations(bonus):
    if bonus.getC11nItem(first(bonus.getCustomizations())).itemTypeName == 'style':
        if bonus.getC11nItem(first(bonus.getCustomizations())).is3D:
            return 'customizations_style_3d'
        return 'customizations_style'
    return 'attachment' if bonus.getC11nItem(first(bonus.getCustomizations())).itemTypeName == 'attachment' else bonus.getName()


def __getAdditionalNameGoodies(bonus):
    booster = first(bonus.getBoosters())
    return booster.boosterGuiType if booster else bonus.getName()


def __getAdditionalNameCrewBooks(bonus):
    item = first(bonus.getItems())[0]
    if item.getBookType() == CREW_BOOK_RARITY.CREW_RARE:
        nation = item.getNation()
        if nation in _NATION_ORDER:
            return '{}_{}'.format(CREW_BOOK_RARITY.CREW_RARE, nation)
    return item.getBookType()


def __getAdditionalNameDossier(bonus):
    bonusRecords = bonus.getRecords()
    if bonusRecords:
        achievementType, _ = first(bonusRecords)
        return achievementType
    return bonus.getName()


def __getAdditionalNameBlueprint(bonus):
    blueprintName = bonus.getBlueprintName()
    if blueprintName == BlueprintsBonusSubtypes.NATION_FRAGMENT:
        nation = bonus.getImageCategory()
        if nation in _NATION_ORDER:
            return '{}_{}'.format(BlueprintsBonusSubtypes.NATION_FRAGMENT, nation)
    return blueprintName


ADDITIONAL_BONUS_NAME_GETTERS = {'battleToken': __getAdditionalNameBattleToken,
 'blueprints': __getAdditionalNameBlueprint,
 'customizations': __getAdditionalNameCustomizations,
 'crewBooks': __getAdditionalNameCrewBooks,
 'goodies': __getAdditionalNameGoodies,
 'dossier': __getAdditionalNameDossier}

def getAdvancedBonusName(bonus, addGetter=None):
    addGetter = addGetter or ADDITIONAL_BONUS_NAME_GETTERS
    bonusName = bonus.getName()
    getAdditionalName = addGetter.get(bonusName)
    if getAdditionalName is not None:
        bonusName = getAdditionalName(bonus)
    return bonusName


_BONUSES_ORDER_CACHE = (('customizations', 'style'),
 ('customizations', 'projectionDecal'),
 ('customizations', 'emblem'),
 ('customizations', 'inscription'))

def nyBonusSortOrder(preformattedBonus):
    bonusName, tags = preformattedBonus.bonusName, preformattedBonus.postProcessTags
    if isinstance(tags, tuple):
        tags = '' if not tags else tags[0]
    primaryKey = (bonusName, tags)
    if primaryKey in _BONUSES_ORDER_CACHE:
        return _BONUSES_ORDER_CACHE.index(primaryKey)
    result = len(_BONUSES_ORDER)
    for index, criteria in enumerate(_BONUSES_ORDER):
        if 'bonusName' in criteria and bonusName != criteria['bonusName']:
            continue
        if 'bonusNameStartsWith' in criteria and not bonusName.startswith(criteria['bonusNameStartsWith']):
            continue
        if 'tag' in criteria and criteria['tag'] not in tags:
            continue
        if 'tagStartsWith' in criteria and not tags.startswith(criteria['tagStartsWith']):
            continue
        result = index
        break

    return result


@dependency.replace_none_kwargs(itemsCache=IItemsCache)
def getRewardKitsCount(itemsCache=None):
    itemsByType = itemsCache.items.tokens.getLootBoxesCountByType()
    return itemsByType.get(NewYearLootBoxes.PREMIUM, {}).get(TOTAL_KEY, 0)


def hoCreateToolTipContentDecorator(func):

    def wrapper(self, event, contentID):
        if contentID == R.views.holiday_ops.mono.holiday_ops.tooltips.ho_discount_reward_tooltip():
            variadicID, discount, isCurrentProgressionCompleted = event.getArgument('variadicID'), event.getArgument('discount'), event.getArgument('isCurrentProgressionCompleted')
            return NyDiscountRewardTooltip(variadicID, discount, isCurrentProgressionCompleted)
        return func(self, event, contentID)

    return wrapper


def backportTooltipDecorator(tooltipItemsName='_tooltips', dataExtractor=None):

    def decorator(func):

        def wrapper(self, event):
            if event.contentID == R.views.common.tooltip_window.backport_tooltip_content.BackportTooltipContent():
                tooltipId = event.getArgument('tooltipId')
                tooltipItems = getattr(self, tooltipItemsName, {})
                tooltipData = tooltipItems.get(tooltipId, None)
                if tooltipData is not None:
                    if dataExtractor:
                        tooltipData = dataExtractor(tooltipData)
                    window = backport.BackportTooltipWindow(tooltipData, self.getParentWindow(), event)
                    window.load()
                    return window
            return func(self, event)

        return wrapper

    return decorator


def formatRomanNumber(number):
    return int2roman(number) if IS_ROMAN_NUMBERS_ALLOWED else str(number)


def parseGuestToken(token):
    if token.startswith(CELEBRITY_MARATHON_PREFIX):
        try:
            level = int(token.split(':')[-1])
            return level
        except ValueError:
            return None

    return None


def parseHOLevelToken(token):
    if token.startswith(HO_LEVEL_PREFIX):
        try:
            level = int(token.split(':')[-1])
            return level
        except ValueError:
            return None

    return None


def parseHOChallengeToken(token):
    if token.startswith(CELEBRITY_QUESTS_PREFIX):
        try:
            tokenId = token.split(':')[-1]
            return tokenId
        except ValueError:
            return None

    return None


@dependency.replace_none_kwargs(hoCtrl=IHolidayOpsController)
def getHOGeneralConfig(hoCtrl=None):
    return hoCtrl.serverSettings.getGeneralConfig()


@dependency.replace_none_kwargs(hoCtrl=IHolidayOpsController)
def getHOSackOwnerConfig(hoCtrl=None):
    return hoCtrl.serverSettings.getSackOwnerConfig()


@dependency.replace_none_kwargs(hoCtrl=IHolidayOpsController)
def getMasteryChallengeRewardConfig(hoCtrl=None):
    return hoCtrl.serverSettings.getMasteryChallengeRewardConfig()


def getHolidayOpsSetting(settingName):
    return AccountSettings.getSettings(HolidayOps.SETTINGS).get(settingName)


def setHolidayOpsSetting(settingName, settingValue):
    settings = AccountSettings.getSettings(HolidayOps.SETTINGS)
    settings.update({settingName: settingValue})
    AccountSettings.setSettings(HolidayOps.SETTINGS, settings)
