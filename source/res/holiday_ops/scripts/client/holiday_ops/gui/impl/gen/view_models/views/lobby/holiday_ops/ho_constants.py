# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/ho_constants.py
from enum import Enum
from frameworks.wulf import ViewModel

class CollectionName(Enum):
    UNDEFINED = 'undefined'
    NEWYEAR = 'NewYear'
    CHRISTMAS = 'Christmas'
    FAIRYTALE = 'Fairytale'
    ORIENTAL = 'Oriental'
    SOVIET = 'soviet'
    TRADITIONALWESTERN = 'traditionalWestern'
    MODERNWESTERN = 'modernWestern'
    ASIAN = 'asian'
    MEGA = 'Mega'
    GIFTSYSTEM = 'GiftSystem'
    CAT = 'Cat'
    ATM = 'Atm'
    GIFT2 = 'Gift2'
    BRO = 'Bro'
    DOG = 'Dog'
    SURPRISE = 'Surprise'


class Resource(Enum):
    CRYSTAL = 'ny_crystal'
    EMERALD = 'ny_emerald'
    AMBER = 'ny_amber'
    IRON = 'ny_iron'
    ANYRESOURCE = 'anyResource'


class EconomicBonus(Enum):
    XP = 'xpFactor'
    TANKMENXP = 'tankmenXPFactor'
    FREEXP = 'freeXPFactor'
    CREDITS = 'creditsFactor'


class RewardKit(Enum):
    NEWYEAR = 'NewYear'
    CHRISTMAS = 'Christmas'
    FAIRYTALE = 'Fairytale'
    ORIENTAL = 'Oriental'


class BundleType(Enum):
    LEVEL1 = 'level1'
    LEVEL2 = 'level2'
    LEVEL3 = 'level3'
    LEVEL4 = 'level4'
    LEVEL5 = 'level5'


class LevelState(Enum):
    ZERO = 'zero'
    NUMBER = 'number'
    DEFAULT = 'default'


class ButtonActionType(Enum):
    UNDEFINED = 'undefined'
    TOEVENT = 'toEvent'
    TOSACKOWNER = 'toSackOwner'
    TOMARKERTPLACE = 'toMarkertplace'
    TOGIFTMACHINE = 'toGiftmachine'
    TOREWARDS = 'toRewards'


class LootboxSystemReward(Enum):
    HOTOYS = 'ho27Toys'


class PluginPath(Enum):
    BACKGROUND = 'coui://holiday_ops/gui/gameface/_dist/production/mono/plugins/holiday_ops/umg_winback_intro_background/umg_winback_intro_background.js'
    DAILYQUESTS = 'coui://holiday_ops/gui/gameface/_dist/production/mono/plugins/holiday_ops/umg_winback_intro_daily_quests/umg_winback_intro_daily_quests.js'
    INFOPAGE = 'coui://holiday_ops/gui/gameface/_dist/production/mono/plugins/holiday_ops/umg_info_page_standard_info_block/umg_info_page_standard_info_block.js'
    LOOTBOXSYSTEM = 'coui://holiday_ops/gui/gameface/_dist/production/mono/plugins/holiday_ops/lootbox_system/lootbox_system.js'


class HoConstants(ViewModel):
    __slots__ = ()

    def __init__(self, properties=0, commands=0):
        super(HoConstants, self).__init__(properties=properties, commands=commands)

    def _initialize(self):
        super(HoConstants, self)._initialize()
