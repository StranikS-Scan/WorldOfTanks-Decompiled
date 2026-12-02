# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: new_year/scripts/common/new_year_common/settings.py
import enum
from items.components.ny_constants import YEARS_INFO, ToySettings
NY_CONFIG_NAME = 'ny_config'
IS_ENABLED = 'isEnabled'

class NyFeaturesConsts(object):
    MACHINE = 'machine'
    CRAFT = 'craft'
    TOY_DESTROY = 'toy_destroy'
    TOY_BUYING = 'toy_buying'
    RAID = 'raid'
    ALL = (MACHINE,
     CRAFT,
     TOY_DESTROY,
     TOY_BUYING,
     RAID)


class NYGeneralConsts(object):
    CONFIG_NAME = 'general_config'
    ATMOSPHERE_LEVEL_LIMITS = 'atmosphereLevelLimits'
    ATMOSPHERE_POINTS_PER_RANK = 'atmospherePointsPerUsedToyRank'
    SMALL_LOOTBOX_ID = 'smallLootBoxId'
    FIRST_ENTRANCE_TOKEN = 'firstEntranceToken'
    PET_VISIBLE = 'petVisible'
    NEW_YEAR_START_DATE = 'newYearStartDate'
    NEW_YEAR_END_DATE = 'newYearEndDate'
    EMERGENCY_DEB = 'emergencyDEB'
    RACCOON_LEVEL_OPEN = 'raccoonLevelOpen'
    RACCOON_INDICATOR_LEVEL_OPEN = 'raccoonIndicatorLevelOpen'
    MAX_DYNAMIC_BONUS_VALUE = 'maxDynamicBonusValue'
    ENABLE_TAMAGOTCHI_SIMULATION = 'enableTamagotchiSimulation'


class MachineConsts(object):
    CONFIG_NAME = 'machine_config'
    ENABLED = IS_ENABLED
    COIN_LOOTBOX_ID = 'coinLootboxId'
    COIN_PRICE = 'coinPrice'


class CraftProbsConsts(object):
    CONFIG_NAME = 'craft_probabilities_config'
    RANK = 'rank'
    SETTING = 'setting'
    TYPE = 'type'
    PROBABILITY = 'probability'
    RANK_PROBABILITIES = 'rankProbabilities'
    SETTING_PROBABILITIES = 'settingProbabilities'
    TYPE_PROBABILITIES = 'typeProbabilities'


class SettingBonusConsts(object):
    CONFIG_NAME = 'settingBonus_config'
    TOY_RATINGS = 'toyRatingByRank'
    COLLECTION_LEVELS_RATING = 'collectionLevelsRating'
    UNIQUE_TOY_LEVELS_RATING = 'uniqueToysLevelsRating'
    ATMOSPHERE_MULTIPLIERS = 'multiplierByAtmosphereLevel'
    BATTLE_BONUSES = 'battleBonuses'
    COLLECTION_BONUSES = 'collectionBonuses'
    UNIQUE_TOYS_BONUSES = 'uniqueToysBonus'


class ToyDecayCostConsts(object):
    CONFIG_NAME = 'toy_decay_cost_config'
    RANKS = 'ranks'
    FRAGMENTS = 'fragments'
    TYPE = 'type'
    TOY_TYPE = 'toyType'
    TOY_TYPES = 'toyTypes'


class CraftCostConsts(object):
    CONFIG_NAME = 'craft_cost_config'
    FILLER_CONVERT_COST = 'fillerConvertCost'
    USUAL_TOYS_COST = 'usualToysCost'
    CRAFT_COST_SECTION = 'craftCost'
    CRAFT_COST_RANDOM_TYPE = 'randomType'
    CRAFT_COST_SPECIFIED_TYPE = 'specifiedType'
    CRAFT_COST_RANDOM_SETTING = 'randomSetting'
    CRAFT_COST_SPECIFIED_SETTING = 'specifiedSetting'
    CRAFT_COST_RANDOM_RANK = 'randomRank'
    CRAFT_COST_SPECIFIED_RANK = 'specifiedRank'
    CRAFT_COST_PAID_FILLER = 'paidFiller'
    CRAFT_COST_SETTINGS = (CRAFT_COST_RANDOM_TYPE,
     CRAFT_COST_SPECIFIED_TYPE,
     CRAFT_COST_RANDOM_SETTING,
     CRAFT_COST_SPECIFIED_SETTING,
     CRAFT_COST_RANDOM_RANK,
     CRAFT_COST_PAID_FILLER)
    USUAL_TOYS = {year:'ny{}costByRank'.format(year) for year in YEARS_INFO.yearsWithCraftDecreasingIter()}
    MEGA_TOYS_COST = 'megaToysCost'
    MEGA_COST_BY_COUNT = 'megaCostByCount'
    MEGA_TOYS = {year:'ny{}megaCost'.format(year) for year in YEARS_INFO.prevYearsDecreasingIter() if set(ToySettings.MEGA) & set(YEARS_INFO.getCollectionTypesByYear(year))}
    MEGA_TOYS_COSTS = ()
    QUEST_COUNT = 'questCount'


class NyObjectsConsts(object):
    CONFIG_NAME = 'objects_config'
    OBJECTS = 'objects'
    OBJECT_LEVELS = 'levels'
    OBJECT_LEVEL_ID = 'id'
    OBJECT_LEVEL_PRICE = 'price'
    OBJECT_LEVEL_BONUS = 'bonus'
    OBJECT_TOKEN = 'token'


class NyBuyToyConsts(object):
    CONFIG_NAME = 'buy_toy_config'
    TOY_COUNT_FOR_ONE_PURCHASE = 'toyCountForOnePurchase'


class NyRaidConsts(object):
    CONFIG_NAME = 'raid_config'
    COMPONENTS_CONFIG_NAME = 'receipt_components_config'
    RECEIPTS_CONFIG_NAME = 'receipts_config'


class RaidResponseText(object):
    SUCCESS = 'Success'
    FAILURE_NOT_ENOUGH_RESOURCES = 'Not enough resources'
    FAILURE_ALREADY_ACTIVE = 'Already active'
    FAILURE_SERVICE_VALIDATION = 'Service validation error'
    FAILURE_INVALID_REQUEST = 'Invalid request'
    FAILURE_PAYMENT_IS_NOT_PERFORMED = 'Payment is not performed'
    FAILURE_NO_SUCH_COMPONENTS = 'No such components'
    FAILURE_TAMAGOTCHI_NOT_UNLOCKED = 'Tamagotchi is not unlocked'
    FAILURE_NOT_ACTIVE = 'Not active'
    FAILURE_DAILY_LIMIT_REACHED = 'Daily limit reached'
    FAILURE_NOT_ENOUGH_GOLD = 'Not enough gold'
    FAILURE_HAS_UNRECEIVED_REWARD = 'Has unreceived reward'
    FAILURE_NOT_FINISHED_YET = 'Not finished'
    FAILURE_HAS_NO_BOOSTS = 'No boosts'
    FAILURE_CANNOT_PROCESS_REWARD = "Cannot't process reward"
    FAILURE_NOT_ENOUGH_RESOURCES_WHILE_PAYMENT = 'Not enough resources while payment'
    FAILURE_SERVICE_BAD_RESPONSE = 'Service bad response'
    FAILURE_ENTITY_NOT_ALIVE = 'Entity not alive'
    FAILURE_HAS_RAID_AFTER_RESPONSE = 'Has raid after response'


@enum.unique
class ReceiptType(enum.IntEnum):
    PUBLIC = 1
    SECRET = 2
    COMPONENT_RECEIPT = 3


class FirstEnterVideosConsts(object):
    CONFIG_NAME = 'first_enter_videos_config'
    VIDEOS = 'videos'
    VIDEO_ID = 'id'
    PRIORITY = 'priority'
    VIDEO_NAME = 'videoName'
    START_DATE = 'startDate'
    END_DATE = 'endDate'
    VISIBLE = 'visible'
    CAN_ESCAPE = 'canEscape'
    UTC = 'utc'
    PRIORITY_GREETING = 1
    PRIORITY_WEEKLY_REPORT = 3


CURRENT_PDATA_KEY = 'newYear{}'.format(YEARS_INFO.CURRENT_YEAR)
