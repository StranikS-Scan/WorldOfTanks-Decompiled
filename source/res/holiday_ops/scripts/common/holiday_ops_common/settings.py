# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/settings.py
from __future__ import absolute_import
CONFIG_NAME = 'ho_config'

class GeneralConsts(object):
    CONFIG_NAME = 'general_config'
    ATMOSPHERE_LEVEL_LIMITS = 'atmosphereLevelLimits'
    RESOURCE_CONVERTER_COEFFICIENTS = 'resourceConverterCoefficients'
    HANGAR_NAME_REROLL_TOKEN = 'hangarNameRerollToken'
    HANGAR_NAME_SET_TOKEN = 'hangarNameSetToken'
    EVENT_START_TIME = 'eventStartTime'
    EVENT_END_TIME = 'eventEndTime'
    TOKEN_EXPIRY_TIME = 'tokenExpiryTime'
    FRIEND_SERVICE_ENABLED = 'friendServiceEnabled'
    FRIEND_SERVICE_REQUEST_DELAY = 'friendServiceRequestDelay'
    MAX_NAME_TITLE_ID = 'maxNameTitleID'
    MAX_NAME_DESCRIPTION_ID = 'maxNameDescriptionID'
    SURPRISE_TOKEN = 'surpriseToken'


class CelebrityConsts(object):
    CONFIG_NAME = 'celebrity_config'
    QUEST_COUNT = 'questCount'


class MarketplaceConsts(object):
    CONFIG_NAME = 'ho_marketplace_config'
    CATEGORY_NAME = 'categoryName'
    CATEGORY_ITEMS = 'categoryItems'
    ITEM_ID = 'id'
    ITEM_PRICE = 'price'
    ITEM_ACTIONS = 'actions'
    ITEM_REWARDS = 'rewards'
    BUY_REWARDS = 'buyRewards'
    REWARD_DISCOUNT = 'discount'
    REWARD_SKIP_DUPLICATE = 'skipDuplicate'
    CHECK_PREV_HO_LEVEL = 'checkPrevHOLevel'
    ACTIONS = (BUY_REWARDS, CHECK_PREV_HO_LEVEL)


class BattleBonusesConsts(object):
    CONFIG_NAME = 'battle_bonuses_config'
    BATTLE_BONUSES = 'battleBonuses'
    BONUSES_SECTION = 'bonuses'
    XP_BONUSES = 'xpBonuses'
    CURRENCY_BONUSES = 'currencyBonuses'
    ALL_BONUSES_TYPES = (XP_BONUSES, CURRENCY_BONUSES)
    DEPENDENCIES = 'dependencies'
    CHOOSABLE_BONUS_NAME = 'choice'
    CHOOSABLE_BONUS_ID = 'id'
    HO_XP_FACTOR = 'hoXPFactor'
    HO_FREE_XP_FACTOR = 'hoFreeXPFactor'
    HO_TANKMEN_XP_FACTOR = 'hoTankmenXPFactor'
    HO_CREDITS_FACTOR = 'hoCreditsFactor'
    LEVEL_ERROR = 'levelError'
    VEHICLE_ERROR = 'vehicleError'
    APPLICABLE = 'applicable'


class GuestsQuestsConsts(object):
    CONFIG_NAME = 'guests_quests_config'
    GUESTS = 'guests'
    QUEST = 'quest'
    QUEST_ID = 'questID'
    QUEST_PRICE = 'price'
    QUEST_DEPENDENCIES = 'dependencies'
    QUEST_REWARDS = 'rewards'
    QUEST_BONUS = 'bonus'
    TOKENS = 'tokens'
    TOKEN = 'token'


class GiftMachineConsts(object):
    CONFIG_NAME = 'gift_machine_config'
    GIFT_MACHINE_COIN_ID = 'giftMachineCoinID'
    GIFT_MACHINE_COIN_PRICE = 'giftMachineCoinPrice'
    GIFT_MACHINE_COIN_TYPE = 'giftMachineCoinType'
    GIFT_MACHINE_DEPENDENCIES = 'dependencies'
    LEVEL_DEPENDENCY = 'level'
    TOKENS_DEPENDENCY = 'tokens'


class ObjectsConsts(object):
    CONFIG_NAME = 'objects_config'
    OBJECTS = 'objects'
    OBJECT_LEVELS = 'levels'
    OBJECT_LEVEL_ID = 'id'
    OBJECT_LEVEL_PRICE = 'price'
    OBJECT_LEVEL_POINTS = 'points'
    OBJECT_LEVEL_TOKEN = 'token'


class ResourceCollectingConsts(object):
    CONFIG_NAME = 'resource_collecting_config'
    FRIEND_RESOURCES = 'friendResources'
    COLLECTINGS = 'collectings'
    COLLECTING_ID = 'id'
    RESOURCES_COLLECTING = 'resourcesCollecting'
    RESOURCES = 'resources'
    COOLDOWN = 'cooldown'
    NOTIFY_TIMEOUT = 'notifyTimeout'
    NOTIFY_NO_FRIENDS_TIMEOUT = 'notifyNoFriendsTimeout'


class PiggyBankConsts(object):
    CONFIG_NAME = 'ho_piggy_bank_config'
    ITEMS = 'items'
    ITEM = 'item'
    ID = 'id'
    DEPENDENCIES = 'dependencies'
    TOKEN = 'token'
    REWARDS = 'rewards'


class SackOwnerConsts(object):
    CONFIG_NAME = 'ho_sack_owner_config'
    TOKEN_NAME = 'tokenName'
    LEVELS = 'levels'
    LEVEL = 'level'
    LEVEL_PRICE = 'price'
    LEVEL_LOOTBOX = 'lootboxCategory'
    LEVEL_TOYS = 'toys'
    LEVEL_TOY = 'toy'
    LEVEL_TOY_ID = 'toyID'
    LEVEL_TOY_SLOT_ID = 'slotID'
    LEVEL_BONUSES = 'bonuses'


class MasteryChallengeRewardConsts(object):
    CONFIG_NAME = 'ho_mastery_challenge_reward'
    REWARD_INFO = 'reward_info'
    PRICE = 'price'
    PURCHASABLE = 'purchasable'
