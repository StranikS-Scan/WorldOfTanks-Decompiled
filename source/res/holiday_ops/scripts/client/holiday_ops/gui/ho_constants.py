# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/ho_constants.py
from __future__ import absolute_import
from collections import namedtuple
from future.utils import viewitems
from gui.Scaleform.daapi.settings import views
from constants_utils import ConstInjector
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_constants import Resource
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.ho_tabs import ChallengeViewTabs, FriendGladeViewTabs
from holiday_ops_common.ho_constants import CustomizationObjects, ALL_HO_TOYS_COLLECTIONS, YEARS
from holiday_ops_common.settings import GuestsQuestsConsts
from shared_utils import CONST_CONTAINER

class HOObjects(CONST_CONTAINER):
    TREE = CustomizationObjects.FIR
    FIELD_KITCHEN = CustomizationObjects.FAIR
    SCULPTURE = CustomizationObjects.INSTALLATION
    CELEBRITY = 'CelebrityPlace'
    CELEBRITY_A = 'Celebrity_1'
    SACK_OWNER = 'Celebrity_3'
    CHALLENGE = 'Challenge'
    MARKETPLACE = 'Marketplace'
    RESOURCES = 'Resources'
    GIFT_MACHINE = 'GiftMachine'
    GIFT_MACHINE_SIDE = 'GiftMachineSide'
    TOWN = 'Town'
    CELEBRITY_GROUP = (CHALLENGE,
     CELEBRITY_A,
     CELEBRITY,
     SACK_OWNER)
    UPGRADABLE_GROUP = (TREE, FIELD_KITCHEN, SCULPTURE)
    ALL = CELEBRITY_GROUP + UPGRADABLE_GROUP + (MARKETPLACE,
     RESOURCES,
     GIFT_MACHINE,
     GIFT_MACHINE_SIDE,
     TOWN)


class MegaDecorationsObjects(CONST_CONTAINER):
    FIR = 'Mega_Fir_Camera'
    FAIR = 'Mega_Fair_Camera'
    INSTALLATION = 'Mega_Installation_Camera'


GLADE_OBJECTS = (HOObjects.TOWN,
 HOObjects.RESOURCES,
 HOObjects.TREE,
 HOObjects.FIELD_KITCHEN,
 HOObjects.SCULPTURE)
TOY_PREFIX = 'toy_'
HO_LEVEL_PREFIX = 'ho:level'
TOY_COLLECTIONS = ALL_HO_TOYS_COLLECTIONS
TANK_SLOT_BONUS_ORDER = ['xpFactor', 'tankmenXPFactor', 'freeXPFactor']
HO_TUTORIAL_NOTIFICATION_LOCK_KEY = 'hoTutorial'
NY_LEVEL_UP_NOTIFICATION_LOCK_KEY = 'nyLevelUpAnimation'
_ACTION_TOKEN_DECORATION_ID_TO_UI = {'ho:guest_A:decoration:1': 'headquarters',
 'ho:guest_A:decoration:2': 'snowman',
 'ho:guest_A:decoration:3': 'train'}
GUEST_ECONOMIC_BONUS_ID = 'nyGuestEconomic'
MARKETPLACE_UNLOCK = 'ho:marketplace_unlock'
HO_ATM_AWARD_SCREEN_LEVELS = [2, 10]
DAYS_BETWEEN_FRIEND_TAB_REMINDER = 3
MAX_TOKENS_DISPLAYED = 9999
DAY_START_TIME = 7
DAY_END_TIME = 19

class GuestsQuestsTokens(GuestsQuestsConsts):
    GUEST_TOKEN = 'guest_'
    ACTION_TOKEN_PREFIX = 'ho:{}'.format(GUEST_TOKEN)
    TOKEN_SACK_OWNER = 'ho:sack_owner_unlock'
    GUEST_A = '{}{}'.format(GUEST_TOKEN, 'A')
    GUESTS_ALL = (GUEST_A,)
    GUEST_A_COMPLETED = '{}_quest_complete'.format(GUEST_A)
    GUEST_ALL_COMPLETED = (GUEST_A_COMPLETED,)
    GUEST_DEPENDENCIES = GUEST_ALL_COMPLETED
    ECONOMIC_GUESTS_TOKENS = (GUEST_A_COMPLETED,)

    @classmethod
    def getGuestCompletedTokenName(cls, guestName):
        return '{}_quest_complete'.format(guestName) if guestName in cls.GUESTS_ALL else None

    @classmethod
    def getUIActionIconID(cls, tokenID):
        _, actionType, _ = parseCelebrityTokenActionType(tokenID)
        return _ACTION_TOKEN_DECORATION_ID_TO_UI.get(tokenID) if actionType == GuestQuestTokenActionType.DECORATION else actionType

    @classmethod
    def isActionToken(cls, tokenID):
        _, actionType, __ = parseCelebrityTokenActionType(tokenID)
        return actionType in GuestQuestTokenActionType.ALL

    @classmethod
    def generateDefaultActionToken(cls, guestName, actionType, level=''):
        return 'ho:{}:{}:{}'.format(guestName, actionType, level)


class GuestQuestTokenActionType(object):
    ANIM = 'anim'
    STORY = 'story'
    DECORATION = 'decoration'
    ALL = (ANIM, STORY, DECORATION)


def parseCelebrityTokenActionType(tokenID):
    guestName = None
    actionType = None
    level = None
    if tokenID.startswith(GuestsQuestsTokens.ACTION_TOKEN_PREFIX) and len(tokenID.split(':')) > 3:
        splited = tokenID.split(':')
        guestName = splited[1]
        actionType = splited[2]
        try:
            level = splited[-1]
            level = int(level) if level != '' and int(level) >= 0 else None
        except ValueError:
            return (guestName, actionType, level)

    return (guestName, actionType, level)


class Collections(CONST_CONTAINER):
    NewYear26 = YEARS.getYearStrFromYearNum(26)
    NewYear25 = YEARS.getYearStrFromYearNum(25)
    NewYear24 = YEARS.getYearStrFromYearNum(24)
    NewYear23 = YEARS.getYearStrFromYearNum(23)
    NewYear22 = YEARS.getYearStrFromYearNum(22)
    NewYear21 = YEARS.getYearStrFromYearNum(21)
    NewYear20 = YEARS.getYearStrFromYearNum(20)
    NewYear19 = YEARS.getYearStrFromYearNum(19)
    NewYear18 = YEARS.getYearStrFromYearNum(18)
    Previous = 'previous'


class SyncDataKeys(CONST_CONTAINER):
    INVENTORY_TOYS = 'inventoryToys'
    SLOTS = 'slots'
    FRIEND_SLOTS = 'friendSlots'
    LEVEL = 'level'
    POINTS = 'atmospherePoints'
    TOY_COLLECTION = 'toyCollection'
    VEHICLE_BONUS_CHOICES = 'bonusChoices'
    SELECTED_DISCOUNTS = 'selectedDiscounts'
    OBJECTS_LEVELS = 'objectsLevels'
    XP_BONUS_CHOICE = 'xpBonusChoice'
    COMPLETED_GUEST_QUESTS = 'lastCompletedGuestQuestsIndexes'
    HANGAR_NAME_MASK = 'hangarNameMask'
    RESOURCE_COLLECTING = 'resourceCollecting'
    STROKE_COUNT = 'strokeCount'
    PIGGY_BANK_ACTIVE_ITEM_INDEX = 'nyPiggyBankActiveItemIndex'
    PREV_HO_LEVEL = 'prevHOLevel'


class FormulaInfo(object):
    MULTIPLIER = 0
    COLLECTION_BONUS = 1


class HOWidgetTopMenu(object):
    GLADE = 'glade'
    REWARDS = 'rewards'
    MARKETPLACE = 'marketplace'
    GIFT_MACHINE = 'gift'
    FRIENDS = 'friends'
    CHALLENGE = 'challenge'
    FRIEND_GLADE = 'friendGlade'
    FRIEND_CHALLENGE = 'friendChallenge'
    ALL_PLAYER_HANGAR = (GLADE,
     FRIENDS,
     CHALLENGE,
     MARKETPLACE,
     GIFT_MACHINE,
     REWARDS)
    ALL_FRIEND_HANGAR = (FRIEND_GLADE, FRIEND_CHALLENGE)


class NyTabBarMainView(object):
    TOWN = HOObjects.TOWN
    FIR = HOObjects.TREE
    FAIR = HOObjects.FIELD_KITCHEN
    INSTALLATION = HOObjects.SCULPTURE
    RESOURCES = HOObjects.RESOURCES
    ALL = (RESOURCES,
     TOWN,
     FIR,
     FAIR,
     INSTALLATION)


class NyTabBarMarketplaceView(object):
    NY18_CATEGORY = Collections.NewYear18
    NY19_CATEGORY = Collections.NewYear19
    NY20_CATEGORY = Collections.NewYear20
    NY21_CATEGORY = Collections.NewYear21
    NY22_CATEGORY = Collections.NewYear22
    NY23_CATEGORY = Collections.NewYear23
    NY24_CATEGORY = Collections.NewYear24
    NY25_CATEGORY = Collections.NewYear25
    NY26_CATEGORY = Collections.NewYear26
    PREVIOUS_CATEGORY = 'previous'
    MAXIMUM_UNIQUE_TABS = 5
    ALL = (NY18_CATEGORY,
     NY19_CATEGORY,
     NY20_CATEGORY,
     NY21_CATEGORY,
     NY22_CATEGORY,
     NY23_CATEGORY,
     NY24_CATEGORY,
     NY25_CATEGORY,
     NY26_CATEGORY)
    REVERSED_ALL = tuple(reversed(ALL))
    VISIBLE_CATEGORIES = REVERSED_ALL[:MAXIMUM_UNIQUE_TABS] + (PREVIOUS_CATEGORY,)
    PREVIOUS_CATEGORIES = REVERSED_ALL[MAXIMUM_UNIQUE_TABS:]


class HOTabBarChallengeView(object):
    TOURNAMENT = ChallengeViewTabs.TOURNAMENT.value
    TOURNAMENT_COMPLETED = ChallengeViewTabs.TOURNAMENTCOMPLETED.value
    GUEST_A = ChallengeViewTabs.GUESTA.value
    HEADQUARTERS = ChallengeViewTabs.HEADQUARTERS.value
    SACK_OWNER = ChallengeViewTabs.SACKOWNER.value
    ALL = (TOURNAMENT,
     GUEST_A,
     HEADQUARTERS,
     SACK_OWNER)


class NyTabBarFriendGladeView(object):
    TOWN = FriendGladeViewTabs.TOWN.value
    FIR = FriendGladeViewTabs.FIR.value
    FAIR = FriendGladeViewTabs.FAIR.value
    INSTALLATION = FriendGladeViewTabs.INSTALLATION.value
    RESOURCES = FriendGladeViewTabs.RESOURCES.value
    ALL = (RESOURCES,
     TOWN,
     FIR,
     FAIR,
     INSTALLATION)


CHALLENGE_TAB_TO_CAMERA_OBJ = {HOTabBarChallengeView.TOURNAMENT: HOObjects.CHALLENGE,
 HOTabBarChallengeView.TOURNAMENT_COMPLETED: HOObjects.CHALLENGE,
 HOTabBarChallengeView.GUEST_A: HOObjects.CELEBRITY_A,
 HOTabBarChallengeView.SACK_OWNER: HOObjects.SACK_OWNER,
 HOTabBarChallengeView.HEADQUARTERS: HOObjects.CELEBRITY}
GLADE_TAB_TO_OBJECTS = {NyTabBarMainView.TOWN: HOObjects.TOWN,
 NyTabBarMainView.FIR: HOObjects.TREE,
 NyTabBarMainView.FAIR: HOObjects.FIELD_KITCHEN,
 NyTabBarMainView.INSTALLATION: HOObjects.SCULPTURE,
 NyTabBarMainView.RESOURCES: HOObjects.RESOURCES}
FRIEND_GLADE_TAB_TO_OBJECTS = {NyTabBarFriendGladeView.TOWN: HOObjects.TOWN,
 NyTabBarFriendGladeView.FIR: HOObjects.TREE,
 NyTabBarFriendGladeView.FAIR: HOObjects.FIELD_KITCHEN,
 NyTabBarFriendGladeView.INSTALLATION: HOObjects.SCULPTURE,
 NyTabBarFriendGladeView.RESOURCES: HOObjects.RESOURCES}
CAMERA_OBJ_TO_FRIEND_GLADE_TAB = {o:t for t, o in viewitems(FRIEND_GLADE_TAB_TO_OBJECTS)}
CHALLENGE_CAMERA_OBJ_TO_TAB = {HOObjects.CHALLENGE: HOTabBarChallengeView.TOURNAMENT,
 HOObjects.CELEBRITY_A: HOTabBarChallengeView.GUEST_A,
 HOObjects.SACK_OWNER: HOTabBarChallengeView.SACK_OWNER,
 HOObjects.CELEBRITY: HOTabBarChallengeView.HEADQUARTERS}
HolidayOpsSysMessages = namedtuple('HolidayOpsSysMessages', 'keyText, priority, type')
RESOURCES_ORDER = (Resource.CRYSTAL,
 Resource.EMERALD,
 Resource.AMBER,
 Resource.IRON)

class NyBonusNames(CONST_CONTAINER):
    VEHICLE_SLOT = 'newYearSlot'


class NyResourceCollectingStats(CONST_CONTAINER):
    RESOURCES = 'resources'
    SPENT_MONEY = 'price'
    COUNT = 'count'


class MarkerObjects(CONST_CONTAINER):
    FIR = HOObjects.TREE
    FAIR = HOObjects.FIELD_KITCHEN
    INSTALLATION = HOObjects.SCULPTURE


class EnvironmentState(object):
    DAY = 'Day'
    NIGHT = 'Night'
    ALL = (DAY, NIGHT)


class VIEW_ALIAS(views.VIEW_ALIAS, ConstInjector):
    _const_type = str
    HOLIDAY_OPS = 'holidayOps'
    HO_LOOT_BOXES_INFO_VIEW = 'hoLootBoxInfoView'
    HO_LOOT_BOXES_MAIN_VIEW = 'hoLootBoxMainView'
