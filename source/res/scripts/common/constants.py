# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/common/constants.py
from __future__ import absolute_import, division
import calendar
import enum
import time
import typing
from enum import IntEnum
from builtins import zip
from math import cos, radians
from time import time as timestamp
from collections import namedtuple
from itertools import chain
from functools import reduce
from future.utils import iteritems, lmap, lrange, viewitems
from past.builtins import xrange
from Math import Vector3, Vector2
from py2to3.patched_future import with_metaclass
from realm import CURRENT_REALM
if typing.TYPE_CHECKING:
    from typing import Sequence, Union
try:
    import BigWorld
except ImportError:

    class BigWorld:
        component = 'Unknown'


IS_VS_EDITOR = BigWorld.component == 'vs_editor'
IS_UE_EDITOR = BigWorld.component == 'editor'
IS_CLIENT = BigWorld.component == 'client'
IS_EDITOR = IS_VS_EDITOR or IS_UE_EDITOR
IS_BOT = BigWorld.component == 'bot'
IS_CELLAPP = BigWorld.component == 'cell'
IS_BASEAPP = BigWorld.component in ('base', 'service')
IS_WEB = BigWorld.component == 'web'
IS_DYNUPDATER = False
IS_LOAD_GLOSSARY = False
IS_CGF_DUMP = BigWorld.component == 'client_cgf_dump'
IS_PROCESS_REPLAY = BigWorld.component.endswith('process_replay')
IS_UNKNOWN = BigWorld.component == 'Unknown'
IS_COMMON_ENV = BigWorld.component == 'common'
DEFAULT_LANGUAGE = 'en'
AUTH_REALM = 'EU'
IS_DEVELOPMENT = CURRENT_REALM == 'DEV'
IS_CHINA = CURRENT_REALM == 'CN'
IS_KOREA = CURRENT_REALM == 'KR'
IS_SINGAPORE = CURRENT_REALM == 'ASIA'
IS_SANDBOX = CURRENT_REALM == 'SB'
IS_CT = CURRENT_REALM == 'CT'
REALMS = frozenset(['RU',
 'EU',
 'NA',
 'ASIA',
 'CN',
 'KR',
 'CT',
 'ST',
 'QA',
 'DEV',
 'SB'])
OVERRIDE_CODES = frozenset(['RU',
 'EU',
 'NA',
 'ASIA',
 'CN',
 'KR',
 'CT',
 'ST',
 'QA',
 'DEV',
 'SB',
 'PC'])
REGIONAL_REALMS = frozenset(['RU',
 'EU',
 'NA',
 'ASIA',
 'CN',
 'KR'])
CURRENT_REALM_IS_REGIONAL = CURRENT_REALM in REGIONAL_REALMS
NULL_CLUSTER_ID = BigWorld.NULL_CLUSTER_ID
STANDALONE_CLUSTER_ID = BigWorld.DEFAULT_CLUSTER_ID

class REALM_HELPER:

    @staticmethod
    def toRealm(override_code):
        return override_code

    @staticmethod
    def toOverride(realm):
        return realm


if CURRENT_REALM == 'NA':
    AUTH_REALM = 'NA'
elif CURRENT_REALM == 'ASIA':
    AUTH_REALM = 'ASIA'
elif CURRENT_REALM == 'CN':
    DEFAULT_LANGUAGE = 'cn'
    AUTH_REALM = 'CN'
elif CURRENT_REALM == 'KR':
    DEFAULT_LANGUAGE = 'ko'
    AUTH_REALM = 'KR'
elif CURRENT_REALM == 'CT':
    AUTH_REALM = 'CT'
elif CURRENT_REALM == 'SB':
    AUTH_REALM = 'SB'
elif CURRENT_REALM == 'RU':
    DEFAULT_LANGUAGE = 'ru'
    AUTH_REALM = 'RU'
elif CURRENT_REALM in ('EU', 'ST', 'QA', 'DEV'):
    pass
SPECIAL_OL_FILTER = IS_KOREA or IS_SINGAPORE
IS_RENTALS_ENABLED = True
IS_SHOW_SERVER_STATS = not IS_CHINA
LEAKS_DETECTOR_MAX_EXECUTION_TIME = 2.0
IS_IGR_ENABLED = IS_KOREA or IS_CHINA
SERVER_TICK_LENGTH = 0.1
HALF_SERVER_TICK = SERVER_TICK_LENGTH * 0.5
NULL_ENTITY_ID = 0
SHELL_TRAJECTORY_EPSILON_CLIENT = 0.03
SHELL_TRAJECTORY_EPSILON_SERVER = 0.1
SHELL_TRAJECTORY_EPSILON_AI = 1.0
ARENA_TYPE_XML_PATH = 'scripts/arena_defs/'
ITEM_DEFS_PATH = 'scripts/item_defs/'
VOICE_CHAT_INIT_TIMEOUT = 10
MAX_OPENED_ANOTHER_DOSSIERS = 4
ENABLE_DEBUG_DYNAMICS_INFO = False
if IS_CLIENT:
    import ResMgr
    IS_CLIENT_BUILD = not ResMgr.isFile('development.build')
else:
    IS_CLIENT_BUILD = False
ENABLE_TKILL_BANS = True
HAS_DEV_RESOURCES = IS_DEVELOPMENT and not IS_CLIENT_BUILD
IS_DEVELOPMENT_BUILD = IS_DEVELOPMENT and IS_CLIENT_BUILD
MODULE_NAME_SEPARATOR = ', '
MAX_LOG_EXT_INFO_LEN = 255
INT_POWERS_OF_2 = (1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192, 16384, 32768, 65536, 131072, 262144, 524288, 1048576, 2097152, 4194304, 8388608, 16777216, 33554432, 67108864, 134217728, 268435456, 536870912, 1073741824)

class BIN_FLAGS_META(type):

    def __init__(cls, name, bases, dct):
        super(BIN_FLAGS_META, cls).__init__(name, bases, dct)
        clsAttrsNamesByVals = {v:k for k, v in viewitems(dct)}
        cls._binFlagNamesByVals = []
        append = cls._binFlagNamesByVals.append
        if 0 in clsAttrsNamesByVals:
            append((0, clsAttrsNamesByVals[0]))
        for pow2 in INT_POWERS_OF_2:
            if pow2 not in clsAttrsNamesByVals:
                break
            append((pow2, clsAttrsNamesByVals[pow2]))


class BIN_FLAGS(with_metaclass(BIN_FLAGS_META, object)):

    @classmethod
    def getBinFlagNames(cls, binFlags, force=IS_DEVELOPMENT):
        if force:
            return [ name for flag, name in cls._binFlagNamesByVals if flag & binFlags ] or (None,)
        else:
            return (binFlags,)


class SPT_MATKIND:
    SOLID = 71
    LEAVES = 72


class DESTRUCTIBLE_MATKIND:
    MIN = 71
    MAX = 100
    NORMAL_MIN = 73
    NORMAL_MAX = 86
    DAMAGED_MIN = 87
    DAMAGED_MAX = 100


class DOSSIER_TYPE:
    ACCOUNT = 1
    VEHICLE = 2
    TANKMAN = 4
    FORTIFIED_REGIONS = 8
    RATED7X7 = 16
    CLUB = 32
    CLAN = 64


class DOSSIER_RECORD_COMBINATION_TYPE:
    ADD = 0
    MAX = 1


ARENA_GAMEPLAY_NAMES = ('ctf', 'domination', 'assault', 'nations', 'ctf2', 'domination2', 'assault2', 'fallout', 'fallout2', 'fallout3', 'fallout4', 'ctf30x30', 'domination30x30', 'sandbox', 'bootcamp', 'epic', 'maps_training', 'rts', 'rts_1x1', 'rts_bootcamp', 'comp7')
if IS_EDITOR:
    ARENA_GAMEPLAY_READABLE_NAMES = ('Capture The Flag', 'Domination', 'Assault', 'Nations', 'Capture The Flag 2', 'Domination 2', 'Assault 2', 'Fallout Bomb', 'Fallout 2 Flag', 'Fallout 3', 'Fallout 4', 'Capture The Flag 30 vs 30', 'Domination 30 vs 30', 'Sandbox', 'Bootcamp', 'Epic', 'Maps Training', 'RTS', 'RTS 1 vs 1', 'RTS Boot Camp', 'Comp7')
ARENA_GAMEPLAY_IDS = dict(((value, index) for index, value in enumerate(ARENA_GAMEPLAY_NAMES)))
ARENA_GAMEPLAY_MASK_DEFAULT = 1048575
VALID_TRAINING_ARENA_GAMEPLAY_IDS = frozenset((ARENA_GAMEPLAY_IDS[gameplayName] for gameplayName in ('ctf', 'domination', 'assault', 'nations', 'ctf2', 'domination2', 'assault2', 'epic', 'ctf30x30', 'domination30x30', 'rts', 'rts_1x1', 'rts_bootcamp', 'comp7')))
VALID_PREBATTLE_GAMEPLAY_IDS = VALID_TRAINING_ARENA_GAMEPLAY_IDS

class HANGAR_VISIBILITY_TAGS:
    LAYERS = ('1', '2', '3', '4', '5', '6', '7')
    FIRST_BIT_RANKED = len(LAYERS)
    RANKED_TAGS = ('R_ON', 'R_GAP', 'R_OFF')
    FIRST_BIT_REGIONS = 16
    REGIONS = ('NA', 'ASIA', 'EU', 'RU')
    IDS = dict(((value, index) for index, value in chain(enumerate(LAYERS), enumerate(RANKED_TAGS, FIRST_BIT_RANKED), enumerate(REGIONS, FIRST_BIT_REGIONS))))
    NAMES = dict(((index, value) for index, value in chain(enumerate(LAYERS), enumerate(RANKED_TAGS, FIRST_BIT_RANKED), enumerate(REGIONS, FIRST_BIT_REGIONS))))
    ALL_BITS_DEFAULT = (1 << len(LAYERS)) - 1 | sum((1 << key for key in NAMES))


class ARENA_GUI_TYPE:
    UNKNOWN = 0
    RANDOM = 1
    TRAINING = 2
    CYBERSPORT = 5
    FALLOUT = 6
    EVENT_BATTLES = 7
    FALLOUT_CLASSIC = 13
    FALLOUT_MULTITEAM = 14
    SORTIE_2 = 15
    FORT_BATTLE_2 = 16
    RANKED = 17
    EPIC_RANDOM = 19
    EPIC_RANDOM_TRAINING = 20
    EPIC_BATTLE = 21
    EPIC_TRAINING = 22
    BATTLE_ROYALE = 23
    MAPBOX = 24
    MAPS_TRAINING = 25
    RTS = 26
    RTS_TRAINING = 27
    RTS_BOOTCAMP = 28
    WINBACK = 31
    STORY_MODE_ONBOARDING = 100
    STORY_MODE_REGULAR = 104
    RANGE = (UNKNOWN,
     RANDOM,
     TRAINING,
     CYBERSPORT,
     FALLOUT,
     EVENT_BATTLES,
     FALLOUT_CLASSIC,
     FALLOUT_MULTITEAM,
     SORTIE_2,
     FORT_BATTLE_2,
     RANKED,
     EPIC_RANDOM,
     EPIC_RANDOM_TRAINING,
     EPIC_BATTLE,
     EPIC_TRAINING,
     BATTLE_ROYALE,
     MAPBOX,
     MAPS_TRAINING,
     RTS,
     RTS_TRAINING,
     RTS_BOOTCAMP,
     WINBACK,
     STORY_MODE_ONBOARDING,
     STORY_MODE_REGULAR)
    RANDOM_RANGE = (RANDOM, EPIC_RANDOM)
    FALLOUT_RANGE = (FALLOUT_CLASSIC, FALLOUT_MULTITEAM)
    EPIC_RANGE = (EPIC_BATTLE, EPIC_TRAINING)
    STRONGHOLD_RANGE = (SORTIE_2, FORT_BATTLE_2)
    VOIP_SUPPORTED = RANDOM_RANGE + EPIC_RANGE
    BATTLE_CHAT_SETTING_SUPPORTED = (RANDOM,
     RANKED,
     EPIC_RANDOM,
     EPIC_BATTLE,
     MAPBOX)
    NON_DESERTION_ARENAS = (TRAINING, MAPS_TRAINING, EPIC_RANDOM_TRAINING)
    REPLAY_DISABLE_RANGE = []


class ARENA_GUI_TYPE_LABEL:
    LABELS = {ARENA_GUI_TYPE.UNKNOWN: 'special',
     ARENA_GUI_TYPE.RANDOM: 'random',
     ARENA_GUI_TYPE.TRAINING: 'training',
     ARENA_GUI_TYPE.CYBERSPORT: 'team7x7',
     ARENA_GUI_TYPE.EVENT_BATTLES: 'event',
     ARENA_GUI_TYPE.FALLOUT_CLASSIC: 'fallout_classic',
     ARENA_GUI_TYPE.FALLOUT_MULTITEAM: 'fallout_multiteam',
     ARENA_GUI_TYPE.SORTIE_2: 'fortifications',
     ARENA_GUI_TYPE.FORT_BATTLE_2: 'fortifications',
     ARENA_GUI_TYPE.RANKED: 'ranked',
     ARENA_GUI_TYPE.EPIC_RANDOM: 'epic_random',
     ARENA_GUI_TYPE.EPIC_RANDOM_TRAINING: 'epic_random_training',
     ARENA_GUI_TYPE.EPIC_BATTLE: 'epicbattle',
     ARENA_GUI_TYPE.EPIC_TRAINING: 'epicbattle',
     ARENA_GUI_TYPE.BATTLE_ROYALE: 'battle_royale',
     ARENA_GUI_TYPE.MAPBOX: 'mapbox',
     ARENA_GUI_TYPE.MAPS_TRAINING: 'maps_training',
     ARENA_GUI_TYPE.WINBACK: 'winback'}


class ARENA_BONUS_TYPE:
    UNKNOWN = 0
    REGULAR = 1
    TRAINING = 2
    TOURNAMENT = 4
    CLAN = 5
    CYBERSPORT = 7
    EVENT_BATTLES = 9
    GLOBAL_MAP = 13
    TOURNAMENT_REGULAR = 14
    TOURNAMENT_CLAN = 15
    FALLOUT_CLASSIC = 18
    FALLOUT_MULTITEAM = 19
    SORTIE_2 = 20
    FORT_BATTLE_2 = 21
    RANKED = 22
    EPIC_RANDOM = 24
    EPIC_RANDOM_TRAINING = 25
    EVENT_BATTLES_2 = 26
    EPIC_BATTLE = 27
    EPIC_BATTLE_TRAINING = 28
    BATTLE_ROYALE_SOLO = 29
    BATTLE_ROYALE_SQUAD = 30
    TOURNAMENT_EVENT = 31
    BOB = 32
    EVENT_RANDOM = 33
    BATTLE_ROYALE_TRN_SOLO = 34
    BATTLE_ROYALE_TRN_SQUAD = 35
    WEEKEND_BRAWL = 36
    MAPBOX = 37
    MAPS_TRAINING = 38
    RTS = 39
    RTS_1x1 = 40
    RTS_BOOTCAMP = 41
    COMP7 = 43
    WINBACK = 44
    RANDOM_NP2 = 46
    TOURNAMENT_COMP7 = 47
    TRAINING_COMP7 = 48
    COMP7_LIGHT = 49
    STORY_MODE_ONBOARDING = 100
    STORY_MODE_REGULAR = 104
    RANGE = (UNKNOWN,
     REGULAR,
     TRAINING,
     TOURNAMENT,
     CLAN,
     CYBERSPORT,
     EVENT_BATTLES,
     EVENT_BATTLES_2,
     GLOBAL_MAP,
     TOURNAMENT_REGULAR,
     TOURNAMENT_CLAN,
     FALLOUT_CLASSIC,
     FALLOUT_MULTITEAM,
     SORTIE_2,
     FORT_BATTLE_2,
     RANKED,
     EPIC_RANDOM,
     EPIC_RANDOM_TRAINING,
     EPIC_BATTLE,
     EPIC_BATTLE_TRAINING,
     TOURNAMENT_EVENT,
     EVENT_RANDOM,
     BATTLE_ROYALE_SOLO,
     BATTLE_ROYALE_SQUAD,
     BOB,
     BATTLE_ROYALE_TRN_SOLO,
     BATTLE_ROYALE_TRN_SQUAD,
     MAPBOX,
     WEEKEND_BRAWL,
     MAPS_TRAINING,
     RTS,
     RTS_1x1,
     RTS_BOOTCAMP,
     COMP7,
     WINBACK,
     TOURNAMENT_COMP7,
     RANDOM_NP2,
     TRAINING_COMP7,
     COMP7_LIGHT,
     STORY_MODE_ONBOARDING,
     STORY_MODE_REGULAR)
    RANDOM_RANGE = (REGULAR, EPIC_RANDOM, RANDOM_NP2)
    FALLOUT_RANGE = (FALLOUT_CLASSIC, FALLOUT_MULTITEAM)
    TOURNAMENT_RANGE = (TOURNAMENT,
     TOURNAMENT_REGULAR,
     TOURNAMENT_CLAN,
     TOURNAMENT_EVENT,
     TOURNAMENT_COMP7)
    BATTLE_ROYALE_RANGE = (BATTLE_ROYALE_SOLO,
     BATTLE_ROYALE_SQUAD,
     BATTLE_ROYALE_TRN_SOLO,
     BATTLE_ROYALE_TRN_SQUAD)
    BATTLE_ROYALE_REGULAR_RANGE = (BATTLE_ROYALE_SOLO, BATTLE_ROYALE_SQUAD)
    BATTLE_ROYALE_SQUAD_RANGE = (BATTLE_ROYALE_SQUAD, BATTLE_ROYALE_TRN_SQUAD)
    RTS_RANGE = (RTS, RTS_1x1, RTS_BOOTCAMP)
    RTS_BATTLES = (RTS, RTS_1x1)
    EXTERNAL_RANGE = (SORTIE_2,
     FORT_BATTLE_2,
     GLOBAL_MAP,
     TOURNAMENT,
     TOURNAMENT_CLAN,
     TOURNAMENT_REGULAR,
     TOURNAMENT_EVENT,
     TOURNAMENT_COMP7)


ARENA_BONUS_TYPE_NAMES = {k:v for k, v in viewitems(ARENA_BONUS_TYPE.__dict__) if isinstance(v, int)}
ARENA_BONUS_TYPE_IDS = {v:k for k, v in viewitems(ARENA_BONUS_TYPE_NAMES)}

class ARENA_BONUS_MASK:
    TYPE_BITS = dict(((name, 2 ** id) for id, name in enumerate(ARENA_BONUS_TYPE.RANGE[1:])))
    ANY = sum((1 << index for index in xrange(len(TYPE_BITS))))

    @staticmethod
    def mask(*args):
        return reduce(lambda v, x: v | x, [ ARENA_BONUS_MASK.TYPE_BITS[arg] for arg in args ])

    @staticmethod
    def exclude(*args):
        return reduce(lambda v, x: v & ~x, [ ARENA_BONUS_MASK.TYPE_BITS[arg] for arg in args ], ARENA_BONUS_MASK.ANY)

    @classmethod
    def reInit(cls):
        cls.TYPE_BITS = dict(((name, 2 ** id) for id, name in enumerate(ARENA_BONUS_TYPE.RANGE[1:])))
        cls.ANY = sum((1 << index for index in xrange(len(cls.TYPE_BITS))))


class ARENA_PERIOD:
    IDLE = 0
    WAITING = 1
    PREBATTLE = 2
    BATTLE = 3
    AFTERBATTLE = 4


ARENA_PERIOD_NAMES = {v:k for k, v in ARENA_PERIOD.__dict__.items() if not k.startswith('_')}

class ARENA_UPDATE:
    VEHICLE_LIST = 1
    VEHICLE_ADDED = 2
    PERIOD = 3
    STATISTICS = 4
    VEHICLE_STATISTICS = 5
    VEHICLE_KILLED = 6
    AVATAR_READY = 7
    BASE_POINTS = 8
    BASE_CAPTURED = 9
    TEAM_KILLER = 10
    VEHICLE_UPDATED = 11
    COMBAT_EQUIPMENT_USED = 12
    FLAG_TEAMS = 16
    FLAG_STATE_CHANGED = 17
    INTERACTIVE_STATS = 19
    RESOURCE_POINT_STATE_CHANGED = 21
    OWN_VEHICLE_INSIDE_RP = 22
    OWN_VEHICLE_LOCKED_FOR_RP = 23
    SYNC_OBJECTS = 24
    SYNC_OBJECTS_DIFF = 25
    VIEW_POINTS = 26
    FOG_OF_WAR = 27
    VEHICLE_RECOVERED = 28
    RADAR_INFO_RECEIVED = 29
    SETTINGS = 30
    VEHICLE_DESCR = 31


class ARENA_SYNC_OBJECTS:
    PLAYER_GROUP = 1
    RESPAWN = 2
    PLAYER_RANK = 3
    FRONT_LINE = 4
    SECTOR = 5
    OVERTIME = 6
    SMOKE = 7
    BR_DEATH_ZONE = 8


ARENA_SYNC_OBJECT_NAMES = {v:k for k, v in ARENA_SYNC_OBJECTS.__dict__.items() if not k.startswith('_')}

class JOIN_FAILURE:
    TIME_OUT = 1
    NOT_FOUND = 2
    ACCOUNT_LOCK = 3
    WRONG_VEHICLE = 4
    TEAM_IS_FULL = 5
    WRONG_ARGS = 6
    WRONG_ARENA_STATE = 8
    CANNOT_CREATE = 9
    PRIVACY = 10
    WRONG_ACCOUNT_TYPE = 11
    COOLDOWN = 12
    FORBIDDEN_IN_THIS_REGION = 13
    EVENT_DISABLED = 14
    WRONG_PERIPHERY_ID = 15
    WRONG_VEHICLE_LVL = 16
    QUEUE_FULL = 17
    QUEUE_FAILURE = 18
    QUEUE_FORBIDDEN = 19
    NOT_ENOUGH_VEHICLES = 20


JOIN_FAILURE_NAMES = {v:k for k, v in JOIN_FAILURE.__dict__.items() if not k.startswith('_')}

class KICK_REASON:
    ARENA_CREATION_FAILURE = 1
    AVATAR_CREATION_FAILURE = 2
    VEHICLE_CREATION_FAILURE = 3
    PREBATTLE_CREATION_FAILURE = 4
    BASEAPP_CRASH = 5
    CELLAPP_CRASH = 6
    UNKNOWN_FAILURE = 7
    FINISHED = 8
    CREATOR_LEFT = 9
    PLAYERKICK = 10
    TIMEOUT = 11
    MODE_DISABLED = 12
    SERVER_SHUT_DOWN = 13


KICK_REASON_NAMES = {v:k for k, v in KICK_REASON.__dict__.items() if not k.startswith('_')}

class FINISH_REASON:
    UNKNOWN = 0
    EXTERMINATION = 1
    BASE = 2
    TIMEOUT = 3
    FAILURE = 4
    TECHNICAL = 5
    WIN_POINTS_CAP = 6
    WIN_POINTS = 7
    ALLY_KILLED = 8
    OWN_VEHICLE_DESTROYED = 9
    DESTROYED_OBJECTS = 10
    OBJECTIVES_COMPLETED = 11
    RIGGED_BATTLE = 12
    AFK = 101


FINISH_REASON_NAMES = {v:k for k, v in viewitems(FINISH_REASON.__dict__) if not k.startswith('_')}

class ARENA_EXT_MSG:
    UNKNOWN = 0
    ACCEPTED = 1
    CREATED = 2
    STARTED = 3
    FINISHED = 4
    FAILED = 5
    PLAYER_JOINED = 6
    PLAYER_LEFT = 7
    ALL_JOINED = STARTED


class PREBATTLE_TYPE:
    NONE = 0
    SQUAD = 1
    TRAINING = 2
    COMPANY = 3
    TOURNAMENT = 4
    CLAN = 5
    UNIT = 6
    CLUBS = 9
    FALLOUT = 10
    EVENT = 11
    STRONGHOLD = 12
    E_SPORT_COMMON = 14
    EPIC = 15
    EPIC_TRAINING = 16
    BATTLE_ROYALE = 17
    BATTLE_ROYALE_TOURNAMENT = 18
    MAPBOX = 19
    MAPS_TRAINING = 20
    RTS = 21
    RTS_TRAINING = 22
    FUN_RANDOM = 23
    STORY_MODE = 100
    RANGE = (SQUAD,
     TRAINING,
     COMPANY,
     TOURNAMENT,
     CLAN,
     UNIT,
     CLUBS,
     FALLOUT,
     EVENT,
     STRONGHOLD,
     E_SPORT_COMMON,
     EPIC,
     EPIC_TRAINING,
     BATTLE_ROYALE,
     BATTLE_ROYALE_TOURNAMENT,
     MAPBOX,
     MAPS_TRAINING,
     RTS,
     RTS_TRAINING,
     FUN_RANDOM,
     STORY_MODE)
    LEGACY_PREBATTLES = (TRAINING,
     TOURNAMENT,
     CLAN,
     EPIC_TRAINING,
     RTS_TRAINING)
    SQUAD_PREBATTLES = (SQUAD,
     FALLOUT,
     EVENT,
     EPIC,
     BATTLE_ROYALE,
     MAPBOX,
     FUN_RANDOM)
    UNIT_MGR_PREBATTLES = (UNIT,
     SQUAD,
     CLAN,
     FALLOUT,
     EVENT,
     STRONGHOLD,
     E_SPORT_COMMON,
     EPIC,
     BATTLE_ROYALE,
     BATTLE_ROYALE_TOURNAMENT,
     MAPBOX,
     FUN_RANDOM)
    CREATE_FROM_CLIENT = (NONE,
     UNIT,
     SQUAD,
     EPIC,
     FALLOUT,
     EVENT,
     BATTLE_ROYALE,
     BATTLE_ROYALE_TOURNAMENT,
     MAPBOX,
     FUN_RANDOM)
    CREATE_FROM_WEB = (UNIT, SQUAD, STRONGHOLD)
    TRAININGS = (TRAINING, EPIC_TRAINING, RTS_TRAINING)
    EXTERNAL_PREBATTLES = (STRONGHOLD, TOURNAMENT)
    CREATE_EX_FROM_SERVER = (SQUAD,
     CLAN,
     EPIC,
     BATTLE_ROYALE,
     EVENT,
     BATTLE_ROYALE_TOURNAMENT,
     MAPBOX,
     FUN_RANDOM)
    CREATE_EX_FROM_WEB = (SQUAD, CLAN)
    JOIN_EX = (SQUAD,
     EPIC,
     EVENT,
     MAPBOX,
     FUN_RANDOM)
    EPIC_PREBATTLES = (EPIC, EPIC_TRAINING)
    RTS_PREBATTLES = (RTS, RTS_TRAINING)
    REMOVED = (COMPANY, CLUBS)
    TRANSFER_PREBATTLES = (TRAINING,
     TOURNAMENT,
     CLAN,
     EPIC_TRAINING,
     RTS_TRAINING,
     STRONGHOLD)


PREBATTLE_TYPE_NAMES = {v:k for k, v in viewitems(PREBATTLE_TYPE.__dict__) if not k.startswith('_')}

class PREBATTLE_START_TYPE:
    DIRECT = 1
    SQUAD = 2
    RANGE = (DIRECT, SQUAD)


class PREBATTLE_ROLE:
    TEAM_READY_1 = 1
    TEAM_READY_2 = 2
    ASSIGNMENT_1 = 4
    ASSIGNMENT_2 = 8
    ASSIGNMENT_1_2 = 16
    SEE_1 = 32
    SEE_2 = 64
    SELF_ASSIGNMENT_1 = 128
    SELF_ASSIGNMENT_2 = 256
    KICK_1 = 512
    KICK_2 = 1024
    CHANGE_ARENA = 2048
    CHANGE_COMMENT = 4096
    OPEN_CLOSE = 8192
    INVITE = 16384
    CHANGE_ARENA_VOIP = 32768
    CHANGE_DIVISION = 65536
    CHANGE_GAMEPLAYSMASK = 131072
    TRAINING_DEFAULT = SEE_1 | SEE_2
    TRAINING_CREATOR = TRAINING_DEFAULT | TEAM_READY_1 | TEAM_READY_2 | ASSIGNMENT_1 | ASSIGNMENT_2 | ASSIGNMENT_1_2 | KICK_1 | KICK_2 | CHANGE_ARENA | CHANGE_COMMENT | OPEN_CLOSE | INVITE | CHANGE_ARENA_VOIP
    SQUAD_DEFAULT = SEE_1
    SQUAD_CREATOR = SQUAD_DEFAULT | TEAM_READY_1 | KICK_1 | INVITE | CHANGE_GAMEPLAYSMASK


class PREBATTLE_SEQUENCE_EVENT_NAMES:
    ON_ANIMATION = 'onAnimation'
    ON_START_PBH_STAGE = 'onStartPbhStage'
    ON_PBH_ENDS = 'onPbhEnds'
    ON_FOCUS_CAMERA_0 = 'onFocusCamera0'
    ON_FOCUS_CAMERA_1 = 'onFocusCamera1'
    ON_FOCUS_CAMERA_2 = 'onFocusCamera2'
    ON_PET_HIGHLIGHT_ANIM = 'onPetHighlightAnim'


class PREBATTLE_STATE:
    IDLE = 0
    IN_QUEUE = 1
    IN_BATTLE = 2


class PREBATTLE_TEAM_STATE:
    NOT_READY = 1
    READY = 2
    LOCKED = 3


class PREBATTLE_ACCOUNT_STATE:
    UNKNOWN = 0
    NOT_READY = 1
    AFK = 2 | NOT_READY
    READY = 4
    IN_BATTLE = 8
    OFFLINE = 16
    MAIN_STATE_MASK = NOT_READY | AFK | READY | IN_BATTLE


PREBATTLE_COMMENT_MAX_LENGTH = 400
PREBATTLE_MAX_OBSERVERS_IN_TEAM = 5
OBSERVERS_BONUS_TYPES = (ARENA_BONUS_TYPE.TRAINING,
 ARENA_BONUS_TYPE.TOURNAMENT,
 ARENA_BONUS_TYPE.TOURNAMENT_CLAN,
 ARENA_BONUS_TYPE.TOURNAMENT_REGULAR,
 ARENA_BONUS_TYPE.EPIC_RANDOM_TRAINING,
 ARENA_BONUS_TYPE.TOURNAMENT_EVENT,
 ARENA_BONUS_TYPE.TOURNAMENT_COMP7,
 ARENA_BONUS_TYPE.TRAINING_COMP7)

class PREBATTLE_ERRORS:
    ROSTER_LIMIT = 'ROSTER_LIMIT'
    ONSLAUGHT_ROSTER_LIMIT = 'ONSLAUGHT_ROSTER_LIMIT'
    INVALID_VEHICLE = 'INVALID_VEHICLE'
    OBSERVERS_LIMIT = 'OBSERVERS_LIMIT'
    PLAYERS_LIMIT = 'PLAYERS_LIMIT'
    INSUFFICIENT_ROLE = 'INSUFFICIENT_ROLE'
    PROHIBITED_ARENA_TYPE = 'PROHIBITED_ARENA_TYPE'


class PREBATTLE_UPDATE:
    ROSTER = 1
    PLAYER_ADDED = 2
    PLAYER_REMOVED = 3
    PLAYER_STATE = 4
    PLAYER_ROSTER = 5
    TEAM_STATES = 6
    SETTINGS = 7
    SETTING = 8
    KICKED_FROM_QUEUE = 9
    PROPERTIES = 10
    PROPERTY = 11
    PLAYER_GROUP = 12


class PREBATTLE_CACHE_KEY:
    TYPE = 1
    IS_OPENED = 2
    STATE = 3
    IS_FULL = 4
    PLAYER_COUNT = 5
    CREATOR = 6
    CREATE_TIME = 7
    START_TIME = 8
    COMMENT = 9
    DESCRIPTION = 10
    ARENA_TYPE_ID = 11
    ROUND_LENGTH = 12
    CREATOR_CLAN_DB_ID = 14
    CREATOR_CLAN_ABBREV = 15
    CREATOR_IGR_TYPE = 17
    CREATOR_DB_ID = 18
    CREATOR_BADGES = 19
    CLUSTER_ID = 20


class PREBATTLE_INVITE_STATE:
    ACTIVE = 1
    ACCEPTED = 2
    DECLINED = 3
    EXPIRED = 4


UNIT_COMMENT_MAX_LENGTH = 400
UNIT_MAX_SEND_INVITES = 100

class UNIT_FINDER:
    RESULTSET_SIZE = 20


class ACCOUNT_TYPE2:
    FIRST_FLAG = 1
    LAST_FLAG = 16384
    ACCOUNT_TYPE_DEFAULT = 16777216
    EXHIBITION = 67108864
    TOURNAMENT = 83886080
    DEMONSTRATOR = 100663296
    DEMONSTRATOR_EXP = 117440512
    EXHIBITION_CLAN = 134217728
    BOOTCAMP = 184549376
    PLAYER_ROAMING = 1677721600
    MODERATOR = 65536
    ADMIN = 131072
    ADMIN_MODERATOR = 196608
    MODERATOR_500 = 458752
    MODERATOR_250 = 524288
    MODERATOR_750 = 589824
    ADMIN_500 = 655360
    ADMIN_250 = 720896
    ADMIN_750 = 786432
    ADMIN_MODERATOR_500 = 851968
    ADMIN_MODERATOR_250 = 917504
    ADMIN_MODERATOR_750 = 983040
    AOGAS = 1114112

    @staticmethod
    def getPrimaryGroup(type):
        return type >> 24 & 255

    @staticmethod
    def getSecondaryGroup(type):
        return type >> 16 & 255

    @staticmethod
    def getFlags(type):
        return type & 65535

    @staticmethod
    def getAttrs(cache, type):
        attrsDct = cache['primary'].get(ACCOUNT_TYPE2.getPrimaryGroup(type), None)
        attrsPrimaryGroup = attrsDct['attributes']
        attrsDct = cache['secondary'].get(ACCOUNT_TYPE2.getSecondaryGroup(type), None)
        attrsSecondaryGroup = attrsDct and attrsDct['attributes'] or 0
        return attrsPrimaryGroup | attrsSecondaryGroup

    @staticmethod
    def makeAccountType(primary, secondary, flags):
        return (primary & 255) << 24 | (secondary & 255) << 16 | flags & 65535


class ACCOUNT_FLAGS:
    ALPHA = 1
    CBETA = 2
    OBETA = 4


class ACCOUNT_ATTR:
    RANDOM_BATTLES = 1
    CLAN = 4
    MERCENARY = 8
    RATING = 16
    USER_INFO = 32
    STATISTICS = 64
    ARENA_CHANGE = 128
    CHAT_ADMIN = 256
    ADMIN = 512
    ROAMING = 1024
    DAILY_MULTIPLIED_XP = 2048
    PAYMENTS = 4096
    OUT_OF_SESSION_WALLET = 8192
    EXCLUDED_FROM_FAIRPLAY = 16384
    BATTLE_TYPE_CHANGE = 32768
    DAILY_BONUS_1 = 2097152
    DAILY_BONUS_2 = 4194304
    ALPHA = 536870912
    CBETA = 1073741824
    OBETA = 2147483648L
    PREMIUM = 4294967296L
    AOGAS = 8589934592L
    IGR_BASE = 34359738368L
    IGR_PREMIUM = 68719476736L
    SUSPENDED = 137438953472L
    NEWBIE_FEATURES_DISABLED = 274877906944L


class PREMIUM_TYPE:
    NONE = 0
    BASIC = 1
    PLUS = 2
    VIP = 4
    TYPES_SORTED = (BASIC, PLUS, VIP)
    ANY = BASIC | PLUS | VIP
    AFFECTING_TYPES = PLUS | VIP
    AFFECTING_TYPES_SET = (PLUS, VIP)

    @classmethod
    def activePremium(cls, premMask):
        for premType in reversed(cls.TYPES_SORTED):
            if premMask & premType:
                return premType

        return cls.NONE

    @classmethod
    def initialData(cls):
        return {cls.BASIC: 0,
         cls.PLUS: 0,
         cls.VIP: 0,
         'premMask': 0}


class PREMIUM_ENTITLEMENTS:
    BASIC = 'premium'
    PLUS = 'premium_plus'
    VIP = 'premium_vip'
    ALL_TYPES = (BASIC, PLUS, VIP)


class RENEWABLE_SUBSCRIPTION_ENTITLEMENTS(object):
    CORE = 'premium_subs'
    PRO = 'premium_pro_subs'
    ALL_TYPES = (CORE, PRO)


PRIME_GAMING_SUBSCRIPTION_PRODUCT = 'prime_subscription'
ENTITLEMENT_TO_PREM_TYPE = {PREMIUM_ENTITLEMENTS.BASIC: PREMIUM_TYPE.BASIC,
 PREMIUM_ENTITLEMENTS.PLUS: PREMIUM_TYPE.PLUS,
 PREMIUM_ENTITLEMENTS.VIP: PREMIUM_TYPE.VIP}
PREM_TYPE_TO_ENTITLEMENT = {v:k for k, v in ENTITLEMENT_TO_PREM_TYPE.items()}

class ENTITLEMENT_OPS:
    GRANT = 'grant'
    FORCED_GRANT = 'forced_grant'
    CONSUME = 'consume'
    FORCED_CONSUME = 'forced_consume'
    ALL = (GRANT,
     FORCED_GRANT,
     CONSUME,
     FORCED_CONSUME)
    GRANT_ALL = (GRANT, FORCED_GRANT)
    CONSUME_ALL = (CONSUME, FORCED_CONSUME)


class PREM_BONUS_TYPES:
    CREDITS = 0
    XP = 1
    TMEN_XP = 2
    DYN_CURRENCIES = 3


class PremiumConfigs(object):
    DAILY_BONUS = 'additionalBonus_config'
    PREM_QUESTS = 'premQuests_config'
    PIGGY_BANK = 'piggyBank_config'
    IS_PREFERRED_MAPS_ENABLED = 'isPreferredMapsEnabled'
    PREFERRED_MAPS = 'preferredMaps_config'
    PREM_SQUAD = 'premSquad_config'


BASE_PREM_FACTOR = 1.0
DAILY_QUESTS_CONFIG = 'daily_quests_config'
DOG_TAGS_CONFIG = 'dog_tags_config'
OPTIONAL_DEVICES_USAGE_CONFIG = 'optional_devices_usage_config'
PLAYER_SUBSCRIPTIONS_CONFIG = 'player_subscriptions_config'
IS_LOOT_BOXES_ENABLED = 'isLootBoxesEnabled'
MAGNETIC_AUTO_AIM_CONFIG = 'magnetic_auto_aim_config'
BATTLE_NOTIFIER_CONFIG = 'battle_notifier_config'
BATTLE_ACHIEVEMENTS_CONFIG = 'battle_achievements_config'
ACTIVE_TEST_CONFIRMATION_CONFIG = 'active_test_confirmation_config'
TOURNAMENT_CONFIG = 'tournament_config'
MISC_GUI_SETTINGS = 'misc_gui_settings'
META_GAME_SETTINGS = 'meta_game_settings'
MAPS_TRAINING_ENABLED_KEY = 'isMapsTrainingEnabled'
OFFERS_ENABLED_KEY = 'isOffersEnabled'

class Configs(enum.Enum):
    BATTLE_ROYALE_CONFIG = 'battle_royale_config'
    EPIC_CONFIG = 'epic_config'
    MAPBOX_CONFIG = 'mapbox_config'
    GIFTS_CONFIG = 'gifts_config'
    CRYSTAL_REWARDS_CONFIG = 'crystal_rewards_config'
    CUSTOMIZATION_QUESTS = 'customizationQuests'
    UI_LOGGING = 'ui_logging_config'
    BATTLE_MATTERS_CONFIG = 'battle_matters_config'
    PERIPHERY_ROUTING_CONFIG = 'periphery_routing_config'
    PERSONAL_RESERVES_CONFIG = 'personal_reserves_config'
    PLAY_LIMITS_CONFIG = 'play_limits_config'
    PRE_MODERATION_CONFIG = 'pre_moderation_config'
    SPAM_PROTECTION_CONFIG = 'spam_protection_config'
    COLLECTIONS_CONFIG = 'collections_config'
    WINBACK_CONFIG = 'winback_config'
    ACHIEVEMENTS20_CONFIG = 'achievements20_config'
    AB_FEATURE_TEST = 'ab_feature_test'
    LIMITED_UI_CONFIG = 'limited_ui_config'
    MAPS_IN_DEVELOPMENT_CONFIG = 'maps_in_development'
    NOVICE_MATCHMAKING_SYSTEM = 'novice_matchmaking_system'
    TRIGGER_SYSTEM_CONFIG = 'trigger_system_config'
    PRESTIGE_CONFIG = 'prestige_config'
    PRESTIGE_MILESTONES_CONFIG = 'prestige_milestones_config'
    STEAM_SHADE_CONFIG = 'steam_shade_config'
    SYSTEM_CHANNELS = 'system_channels'
    REFERRAL_PROGRAM_CONFIG = 'referral_program_config'
    FAIRPLAY_CONFIG = 'fairplay_config'
    ARENA_DYN_OBSTACLES_CONFIG = 'arena_dyn_obstacles_config'
    POSTMORTEM_SETTINGS_CONFIG = 'postmortem_settings_config'
    LIVE_OPS_EVENTS_CONFIG = 'live_ops_events_config'
    ADVANCED_ACHIEVEMENTS_CONFIG = 'advanced_achievements_config'
    LOOTBOXES_TOOLTIP_CONFIG = 'lootboxes_tooltip_config'
    UNIT_ASSEMBLER_CONFIG = 'unit_assembler_config'
    EASY_TANK_EQUIP_CONFIG = 'easy_tank_equip_config'
    PLAYER_SATISFACTION_CONFIG = 'player_satisfaction_config'
    COMMENDATIONS_CONFIG = 'commendations_config'
    VEH_PLAYLISTS_CONFIG = 'veh_playlists_config'
    SENIORITY_AWARDS_CONFIG = 'seniority_awards_config'
    WTR_CONFIG = 'wtr_config'
    WEEKLY_QUESTS_CONFIG = 'weekly_quests_config'
    WEEKLY_QUESTS_CONFIGS = 'weekly_quests_configs'
    RENEWABLE_SUBSCRIPTION_CONFIG = 'renewable_subscription_config'
    INGAME_TOURNAMENT_CONFIG = 'ingame_tournament_config'
    W2GT_CONFIG = 'w2gt_config'
    CHALLENGES_CONFIG = 'challenges_config'
    PRE_BATTLE_HIGHLIGHTS_CONFIG = 'pbh_config'
    GAMEFACE_HUD_CONFIG = 'gameface_hud_config'


INBATTLE_CONFIGS = ['spgRedesignFeatures',
 'ranked_config',
 'battle_royale_config',
 'epic_config',
 'vehicle_post_progression_config']

class RESTRICTION_TYPE:
    NONE = 0
    BAN = 1
    CHAT_BAN = 3
    CLAN = 5
    MINORS_RESTRICTION = 6
    ARENA_BAN = 7
    RANGE = (BAN,
     CHAT_BAN,
     CLAN,
     MINORS_RESTRICTION,
     ARENA_BAN)


class RESTRICTION_SOURCE:
    UNKNOWN = 0
    SERVER = 1
    CLIENT = 2
    BACKYARD = 3
    MIGRATOR = 4
    FORUM = 5
    PAYMENT_SYSTEM = 6
    WARGAG = 7
    SUPPORT = 8
    WGRS = 9
    WGCOMMENTS = 10
    XMPPCS = 11
    WGPS = 12
    WGATS = 13
    ADIOS = 14
    PADRE = 15
    AUTOMAGIC_SCRIPTS = 16
    CSA = 17
    SPA = 18


SPA_RESTR_NAME_TO_RESTR_TYPE = {'game': RESTRICTION_TYPE.BAN,
 'chat': RESTRICTION_TYPE.CHAT_BAN,
 'clan': RESTRICTION_TYPE.CLAN,
 'all': RESTRICTION_TYPE.MINORS_RESTRICTION,
 'modes': RESTRICTION_TYPE.ARENA_BAN}
RESTR_TYPE_TO_SPA_NAME = {x[1]:x[0] for x in SPA_RESTR_NAME_TO_RESTR_TYPE.items()}

class SPA_ATTRS:
    ANONYM_RESTRICTED = '/wot/game/anonym_restricted/'
    GOLFISH_BONUS_APPLIED = '/common/goldfish_bonus_applied/'
    LOGGING_ENABLED = '/wot/game/logging_enabled/'
    STEAM_ALLOW = '/wot/steam/allow/'
    RSS = '/wot/game/service/rss/'
    USER_COUNTRY = 'user_stated_country'

    @staticmethod
    def toClientAttrs():
        return [SPA_ATTRS.LOGGING_ENABLED, SPA_ATTRS.USER_COUNTRY]


class CLAN_MEMBER_FLAGS(object):
    LEADER = 1
    VICE_LEADER = 2
    RECRUITER = 4
    TREASURER = 8
    DIPLOMAT = 16
    COMMANDER = 32
    PRIVATE = 64
    RECRUIT = 128
    STAFF = 256
    JUNIOR = 512
    RESERVIST = 1024
    MAY_CHANGE_SETTINGS = LEADER | VICE_LEADER
    MAY_EDIT_RECRUIT_PROFILE = LEADER | VICE_LEADER | STAFF | RECRUITER
    MAY_CHANGE_ROLE = LEADER | VICE_LEADER | STAFF | COMMANDER
    MAY_CHANGE_COMMANDER = LEADER
    MAY_HANDLE_INVITES = LEADER | VICE_LEADER | STAFF | RECRUITER
    MAY_INVITE = LEADER | VICE_LEADER | STAFF | RECRUITER
    MAY_REMOVE_MEMBERS = LEADER | VICE_LEADER | STAFF
    MAY_REMOVE_CLAN = LEADER
    MAY_ACTIVATE_ORDER = LEADER | VICE_LEADER | STAFF | COMMANDER
    MAY_EXCHANGE_MONEY = LEADER | VICE_LEADER | STAFF | COMMANDER | DIPLOMAT | TREASURER | RECRUITER | JUNIOR | PRIVATE


class BAN_TYPE(object):
    ACCESS_DENIED = 'access_denied'
    COMMUNICATION_DENIED = 'communication_denied'
    PUBLIC_COMMUNICATION_DENIED = 'public_communication_denied'
    PRIVATE_COMMUNICATION_DENIED = 'private_communication_denied'
    NONFRIEND_PRIVATE_COMMUNICATION_DENIED = 'nonfriend_private_communication_denied'
    ARENA_BAN_PREFIX = 'arena_ban_'
    _PRIVATE_MESSAGE_BANS = (COMMUNICATION_DENIED, PRIVATE_COMMUNICATION_DENIED, NONFRIEND_PRIVATE_COMMUNICATION_DENIED)
    _COMMUNICATION_BANS = _PRIVATE_MESSAGE_BANS + (PUBLIC_COMMUNICATION_DENIED,)
    _BATTLE_MESSAGES_BANS = (COMMUNICATION_DENIED, PUBLIC_COMMUNICATION_DENIED)

    @classmethod
    def isAnyCommunicationBan(cls, ban):
        return ban in cls._COMMUNICATION_BANS

    @classmethod
    def isPrivateMessagesBan(cls, ban):
        return ban in cls._PRIVATE_MESSAGE_BANS

    @classmethod
    def isBattleMessagesBan(cls, ban):
        return ban in cls._BATTLE_MESSAGES_BANS

    @classmethod
    def isArenaBan(cls, ban):
        return ban is not None and ban.startswith(cls.ARENA_BAN_PREFIX)

    @classmethod
    def makeArenaBanType(cls, bonusType):
        return cls.ARENA_BAN_PREFIX + bonusType.lower()


class BAN_REASON(object):
    PARENTAL_CONTROL = '#ban_reason:parental_control'
    COUNTRY = '#ban_reason:country'
    OTHER = '#ban_reason:other'


BAN_REASONS = [BAN_REASON.PARENTAL_CONTROL, BAN_REASON.COUNTRY, BAN_REASON.OTHER]
BAN_REASON_BY_ID = dict(enumerate(BAN_REASONS))
ID_BY_BAN_REASON = {value:index for index, value in BAN_REASON_BY_ID.items()}

class RESTRICTION_KEY(object):
    PRIVATE_CHAT = 'privateChat'
    PUBLIC_CHAT = 'publicChat'
    SETTINGS = 'settings'
    SESSION = 'session'
    PAYMENT = 'payment'


class CLAN_ROLES(object):
    LEADER = 'commander'
    VICE_LEADER = 'executive_officer'
    RECRUITER = 'recruitment_officer'
    TREASURER = 'quartermaster'
    DIPLOMAT = 'intelligence_officer'
    COMMANDER = 'combat_officer'
    PRIVATE = 'private'
    RECRUIT = 'recruit'
    STAFF = 'personnel_officer'
    JUNIOR = 'junior_officer'
    RESERVIST = 'reservist'
    FLAGS_TO_ROLES = {CLAN_MEMBER_FLAGS.LEADER: LEADER,
     CLAN_MEMBER_FLAGS.VICE_LEADER: VICE_LEADER,
     CLAN_MEMBER_FLAGS.RECRUITER: RECRUITER,
     CLAN_MEMBER_FLAGS.TREASURER: TREASURER,
     CLAN_MEMBER_FLAGS.DIPLOMAT: DIPLOMAT,
     CLAN_MEMBER_FLAGS.COMMANDER: COMMANDER,
     CLAN_MEMBER_FLAGS.PRIVATE: PRIVATE,
     CLAN_MEMBER_FLAGS.RECRUIT: RECRUIT,
     CLAN_MEMBER_FLAGS.STAFF: STAFF,
     CLAN_MEMBER_FLAGS.JUNIOR: JUNIOR,
     CLAN_MEMBER_FLAGS.RESERVIST: RESERVIST}

    @classmethod
    def getRole(cls, memberFlags):
        for i in range(len(cls.FLAGS_TO_ROLES)):
            flag = memberFlags & 1 << i
            if flag:
                return cls.FLAGS_TO_ROLES[flag]

    @classmethod
    def getFlagByRole(cls, memberRole):
        for flag, role in viewitems(cls.FLAGS_TO_ROLES):
            if role == memberRole:
                return flag

        return None


class AIMING_MODE:
    SHOOTING = 1
    TARGET_LOCK = 16
    USER_DISABLED = 256


class VEHICLE_SETTING:
    CURRENT_SHELLS = 0
    NEXT_SHELLS = 1
    AUTOROTATION_ENABLED = 2
    SIEGE_MODE_ENABLED = 3
    ACTIVATE_EQUIPMENT = 16
    RELOAD_PARTIAL_CLIP = 17
    RESET_FULL_CLIP = 18


class VEHICLE_TTC_ASPECTS:
    DEFAULT = 0
    WHEN_MOVING = 1
    WHEN_STILL = 2
    WHEN_SIEGE = 3
    RANGE = (DEFAULT,
     WHEN_MOVING,
     WHEN_STILL,
     WHEN_SIEGE)


class VEHICLE_MISC_STATUS:
    OTHER_VEHICLE_DAMAGED_DEVICES_VISIBLE = 0
    IS_OBSERVED_BY_ENEMY = 1
    _NOT_USED = 2
    VEHICLE_IS_OVERTURNED = 3
    VEHICLE_DROWN_WARNING = 4
    IN_DEATH_ZONE = 5
    DESTROYED_DEVICE_IS_REPAIRING = 7
    SIEGE_MODE_STATE_CHANGED = 9
    BURNOUT_WARNING = 10
    BURNOUT_UNAVAILABLE_DUE_TO_BROKEN_ENGINE = 11
    DUALGUN_CHARGER_STATE = 14


class DUALGUN_CHARGER_STATUS:
    BEFORE_PREPARING = -1
    APPLIED = 0
    CANCELED = 1
    PREPARING = 2
    UNAVAILABLE = 3


class DUALGUN_CHARGER_ACTION_TYPE:
    CANCEL = 0
    START_WITH_DELAY = 1
    START_IMMEDIATELY = 2


class EQUIPMENT_STAGES:
    NOT_RUNNING = 0
    DEPLOYING = 1
    UNAVAILABLE = 2
    READY = 3
    PREPARING = 4
    ACTIVE = 5
    COOLDOWN = 6
    SHARED_COOLDOWN = 7
    STARTUP_COOLDOWN = 8
    WAIT_FOR_CHOICE = 9
    INTERRUPTED = 10
    EXHAUSTED = 255
    ALL = (NOT_RUNNING,
     DEPLOYING,
     UNAVAILABLE,
     READY,
     PREPARING,
     WAIT_FOR_CHOICE,
     ACTIVE,
     COOLDOWN,
     SHARED_COOLDOWN,
     STARTUP_COOLDOWN,
     INTERRUPTED,
     EXHAUSTED)

    @classmethod
    def toString(cls, value):
        return {0: 'notrunning',
         cls.DEPLOYING: 'deploying',
         cls.UNAVAILABLE: 'unavailable',
         cls.READY: 'ready',
         cls.PREPARING: 'preparing',
         cls.ACTIVE: 'active',
         cls.COOLDOWN: 'cooldown',
         cls.SHARED_COOLDOWN: 'sharedCooldown',
         cls.STARTUP_COOLDOWN: 'startupCooldown',
         cls.WAIT_FOR_CHOICE: 'waitForChoice',
         cls.INTERRUPTED: 'interrupted',
         cls.EXHAUSTED: 'exhausted'}.get(value)


class TEAM_BASE_STAGES:
    NONE = 0
    CAPTURING = 1
    BLOCKED = 2
    CAPTURED = 3


class VEHICLE_SPECIAL_DEATH:
    NONE = 0
    AMMO_BAY_EXPLOSION = 1


class DEVELOPMENT_INFO:
    ATTACK_RESULT = 1
    FIRE_RESULT = 2
    BONUSES = 3
    VISIBILITY = 4
    VEHICLE_ATTRS = 5
    QUERY_RESULT = 6
    EXPLOSION_RAY = 7
    FRONTLINE = 9
    SERVER_DEBUG = 10
    ENABLE_SENDING_VEH_ATTRS_TO_CLIENT = False


class AMMOBAY_DESTRUCTION_MODE:
    POWDER_BURN_OFF = 0
    POWDER_EXPLOSION = 1
    HE_DETONATION = 2


class SPECIAL_VEHICLE_HEALTH:
    DESTR_BY_FALL_RAMMING = -2
    FUEL_EXPLODED = -3
    AMMO_BAY_DESTROYED = -5
    AMMO_BAY_EXPLODED = -1 ^ 12
    TURRET_DETACHED = -1 ^ 28

    @staticmethod
    def IS_DESTR_BY_FALL_RAMMING(health):
        return health < 0 and health | SPECIAL_VEHICLE_HEALTH.DESTR_BY_FALL_RAMMING == SPECIAL_VEHICLE_HEALTH.DESTR_BY_FALL_RAMMING

    @staticmethod
    def IS_FUEL_EXPLODED(health):
        return health < 0 and health | SPECIAL_VEHICLE_HEALTH.FUEL_EXPLODED == SPECIAL_VEHICLE_HEALTH.FUEL_EXPLODED

    @staticmethod
    def IS_AMMO_BAY_DESTROYED(health):
        return health < 0 and health | SPECIAL_VEHICLE_HEALTH.AMMO_BAY_DESTROYED == SPECIAL_VEHICLE_HEALTH.AMMO_BAY_DESTROYED

    @staticmethod
    def IS_AMMO_BAY_EXPLODED(health):
        return health < 0 and health | SPECIAL_VEHICLE_HEALTH.AMMO_BAY_EXPLODED == SPECIAL_VEHICLE_HEALTH.AMMO_BAY_EXPLODED

    @staticmethod
    def IS_TURRET_DETACHED(health):
        return health < 0 and health | SPECIAL_VEHICLE_HEALTH.TURRET_DETACHED == SPECIAL_VEHICLE_HEALTH.TURRET_DETACHED


class AOI:
    ENABLE_MANUAL_RULES = True
    VEHICLE_CIRCULAR_AOI_RADIUS = 565.0
    CIRCULAR_AOI_MARGIN = 5.0
    VEHICLE_CIRCULAR_AOI_RADIUS_HYSTERESIS_MARGIN = VEHICLE_CIRCULAR_AOI_RADIUS + CIRCULAR_AOI_MARGIN
    UPDATE_INTERVAL = 1


class ATTACK_REASON(object):
    SHOT = 'shot'
    FIRE = 'fire'
    RAM = 'ramming'
    WORLD_COLLISION = 'world_collision'
    DEATH_ZONE = 'death_zone'
    DROWNING = 'drowning'
    GAS_ATTACK = 'gas_attack'
    OVERTURN = 'overturn'
    MANUAL = 'manual'
    ARTILLERY_PROTECTION = 'artillery_protection'
    ARTILLERY_SECTOR = 'artillery_sector'
    BOMBERS = 'bombers'
    RECOVERY = 'recovery'
    ARTILLERY_EQ = 'artillery_eq'
    BOMBER_EQ = 'bomber_eq'
    MINEFIELD_EQ = 'minefield_eq'
    SPAWNED_BOT_EXPLOSION = 'spawned_bot_explosion'
    BERSERKER = 'berserker_eq'
    SMOKE = 'smoke'
    CORRODING_SHOT = 'corrodingShot'
    ADAPTATION_HEALTH_RESTORE = 'AdaptationHealthRestore'
    THUNDER_STRIKE = 'thunderStrike'
    FIRE_CIRCLE = 'fireCircle'
    CLING_BRANDER = 'clingBrander'
    CLING_BRANDER_RAM = 'ram_cling_brander'
    BRANDER_RAM = 'ram_brander'
    FORT_ARTILLERY_EQ = 'fort_artillery_eq'
    STATIC_DEATH_ZONE = 'static_deathzone'
    CGF_WORLD = 'cgf_world'
    VEHICLE_EXPLOSION = 'vehicle_explosion'
    BUNKER_DESTROYED = 'bunker_destroyed'
    MINEFIELD_ZONE = 'minefield_zone'
    BATTLESHIP = 'battleship'
    DESTROYER = 'destroyer'
    DAMAGE_ZONE = 'damage_zone'
    ULTIMATE = 'ultimate'
    OVERHEAT_EXECUTE = 'overheat_execute'
    HE_ROCKET = 'he_rocket'
    NONE = 'none'

    @classmethod
    def getIndex(cls, attackReason):
        return ATTACK_REASON_INDICES[attackReason]

    @classmethod
    def getValue(cls, index):
        return ATTACK_REASONS[index]


ATTACK_REASONS = [ATTACK_REASON.SHOT,
 ATTACK_REASON.FIRE,
 ATTACK_REASON.RAM,
 ATTACK_REASON.WORLD_COLLISION,
 ATTACK_REASON.DEATH_ZONE,
 ATTACK_REASON.DROWNING,
 ATTACK_REASON.GAS_ATTACK,
 ATTACK_REASON.OVERTURN,
 ATTACK_REASON.MANUAL,
 ATTACK_REASON.ARTILLERY_PROTECTION,
 ATTACK_REASON.ARTILLERY_SECTOR,
 ATTACK_REASON.BOMBERS,
 ATTACK_REASON.RECOVERY,
 ATTACK_REASON.ARTILLERY_EQ,
 ATTACK_REASON.BOMBER_EQ,
 ATTACK_REASON.MINEFIELD_EQ,
 ATTACK_REASON.NONE,
 ATTACK_REASON.SPAWNED_BOT_EXPLOSION,
 ATTACK_REASON.BERSERKER,
 ATTACK_REASON.SMOKE,
 ATTACK_REASON.CORRODING_SHOT,
 ATTACK_REASON.ADAPTATION_HEALTH_RESTORE,
 ATTACK_REASON.THUNDER_STRIKE,
 ATTACK_REASON.FIRE_CIRCLE,
 ATTACK_REASON.CLING_BRANDER,
 ATTACK_REASON.CLING_BRANDER_RAM,
 ATTACK_REASON.BRANDER_RAM,
 ATTACK_REASON.FORT_ARTILLERY_EQ,
 ATTACK_REASON.STATIC_DEATH_ZONE,
 ATTACK_REASON.CGF_WORLD,
 ATTACK_REASON.VEHICLE_EXPLOSION,
 ATTACK_REASON.BUNKER_DESTROYED,
 ATTACK_REASON.MINEFIELD_ZONE,
 ATTACK_REASON.BATTLESHIP,
 ATTACK_REASON.DESTROYER,
 ATTACK_REASON.DAMAGE_ZONE,
 ATTACK_REASON.ULTIMATE,
 ATTACK_REASON.OVERHEAT_EXECUTE,
 ATTACK_REASON.HE_ROCKET]
ATTACK_REASON_INDICES = {value:index for index, value in enumerate(ATTACK_REASONS)}
BOT_RAM_REASONS = (ATTACK_REASON.BRANDER_RAM, ATTACK_REASON.CLING_BRANDER_RAM)
WORLD_ATTACK_REASONS = (ATTACK_REASON.WORLD_COLLISION, ATTACK_REASON.CGF_WORLD)
BATTLE_FEEDBACK_REASONS_AFTER_DEATH = {ATTACK_REASON.SHOT,
 ATTACK_REASON.FIRE,
 ATTACK_REASON.RAM,
 ATTACK_REASON.WORLD_COLLISION,
 ATTACK_REASON.DROWNING,
 ATTACK_REASON.OVERTURN,
 ATTACK_REASON.SPAWNED_BOT_EXPLOSION,
 ATTACK_REASON.BRANDER_RAM,
 ATTACK_REASON.CLING_BRANDER_RAM}
DEATH_REASON_ALIVE = -1

class REPAIR_TYPE:
    AUTO = 0
    KIT = 1


class VEHICLE_HIT_EFFECT:
    ARMOR_PIERCED_NO_DAMAGE = 0
    INTERMEDIATE_RICOCHET = 1
    FINAL_RICOCHET = 2
    ARMOR_NOT_PIERCED = 3
    ARMOR_PIERCED = 4
    CRITICAL_HIT = 5
    ARMOR_PIERCED_DEVICE_DAMAGED = 6
    MAX_CODE = ARMOR_PIERCED_DEVICE_DAMAGED
    RICOCHETS = (INTERMEDIATE_RICOCHET, FINAL_RICOCHET)
    PIERCED_HITS = (ARMOR_PIERCED_NO_DAMAGE,
     ARMOR_PIERCED,
     CRITICAL_HIT,
     ARMOR_PIERCED_DEVICE_DAMAGED)
    PIERCED_DAMAGED_HITS = (ARMOR_PIERCED, CRITICAL_HIT, ARMOR_PIERCED_DEVICE_DAMAGED)
    INVALID = 15
    _GROUP_MAPPING = {INTERMEDIATE_RICOCHET: 'armorBasicRicochet',
     FINAL_RICOCHET: 'armorRicochet',
     ARMOR_NOT_PIERCED: 'armorResisted',
     ARMOR_PIERCED_NO_DAMAGE: 'armorResisted',
     ARMOR_PIERCED: 'armorHit',
     CRITICAL_HIT: 'armorCriticalHit',
     ARMOR_PIERCED_DEVICE_DAMAGED: 'armorCriticalHit'}

    @classmethod
    def getEffectGroup(cls, hitEffect):
        return cls._GROUP_MAPPING[hitEffect]


class VEHICLE_HIT_FLAGS(BIN_FLAGS):
    VEHICLE_KILLED = 1
    VEHICLE_WAS_DEAD_BEFORE_ATTACK = 2
    FIRE_STARTED = 4
    RICOCHET = 8
    MATERIAL_WITH_POSITIVE_DF_PIERCED_BY_PROJECTILE = 16
    MATERIAL_WITH_POSITIVE_DF_NOT_PIERCED_BY_PROJECTILE = 32
    ARMOR_WITH_ZERO_DF_PIERCED_BY_PROJECTILE = 64
    ARMOR_WITH_ZERO_DF_NOT_PIERCED_BY_PROJECTILE = 128
    DEVICE_PIERCED_BY_PROJECTILE = 256
    DEVICE_NOT_PIERCED_BY_PROJECTILE = 512
    DEVICE_DAMAGED_BY_PROJECTILE = 1024
    CHASSIS_DAMAGED_BY_PROJECTILE = 2048
    GUN_DAMAGED_BY_PROJECTILE = 4096
    MATERIAL_WITH_POSITIVE_DF_PIERCED_BY_EXPLOSION = 8192
    ARMOR_WITH_ZERO_DF_PIERCED_BY_EXPLOSION = 16384
    DEVICE_PIERCED_BY_EXPLOSION = 32768
    DEVICE_DAMAGED_BY_EXPLOSION = 65536
    CHASSIS_DAMAGED_BY_EXPLOSION = 131072
    GUN_DAMAGED_BY_EXPLOSION = 262144
    CHASSIS_DAMAGED_BY_RAMMING = 524288
    ATTACK_IS_DIRECT_PROJECTILE = 1048576
    ATTACK_IS_EXTERNAL_EXPLOSION = 2097152
    STUN_STARTED = 4194304
    ATTACK_IS_RICOCHET_PROJECTILE = 8388608
    ATTACK_IS_COMPRESSION = 16777216
    MATERIAL_WITH_POSITIVE_DF_NOT_PIERCED_WITH_DAMAGE_BY_PROJECTILE = 33554432
    HAS_DESTRUCTIBLE_TARGET = 67108864
    IS_ANY_DAMAGE_MASK = MATERIAL_WITH_POSITIVE_DF_PIERCED_BY_PROJECTILE | MATERIAL_WITH_POSITIVE_DF_PIERCED_BY_EXPLOSION | DEVICE_PIERCED_BY_PROJECTILE | DEVICE_PIERCED_BY_EXPLOSION | MATERIAL_WITH_POSITIVE_DF_NOT_PIERCED_WITH_DAMAGE_BY_PROJECTILE
    IS_ANY_PIERCING_MASK = MATERIAL_WITH_POSITIVE_DF_PIERCED_BY_PROJECTILE | MATERIAL_WITH_POSITIVE_DF_PIERCED_BY_EXPLOSION | DEVICE_PIERCED_BY_PROJECTILE | DEVICE_PIERCED_BY_EXPLOSION | ARMOR_WITH_ZERO_DF_PIERCED_BY_PROJECTILE | ARMOR_WITH_ZERO_DF_PIERCED_BY_EXPLOSION
    IS_ANY_IMPACT_MASK = IS_ANY_DAMAGE_MASK | IS_ANY_PIERCING_MASK
    IS_ANY_PIERCING_BY_PROJECTILE_MASK = MATERIAL_WITH_POSITIVE_DF_PIERCED_BY_PROJECTILE | DEVICE_PIERCED_BY_PROJECTILE | ARMOR_WITH_ZERO_DF_PIERCED_BY_PROJECTILE
    IS_SHELL_HIT_TO_VEHICLE_MASK = ATTACK_IS_DIRECT_PROJECTILE | ATTACK_IS_EXTERNAL_EXPLOSION
    IS_ANY_PIERCING_DAMAGE_PROJECTILE_MASK = MATERIAL_WITH_POSITIVE_DF_PIERCED_BY_PROJECTILE | DEVICE_PIERCED_BY_PROJECTILE


VEHICLE_HIT_FLAGS_BY_NAME = {k:v for k, v in viewitems(VEHICLE_HIT_FLAGS.__dict__) if not k.startswith('_')}
FIRE_NOTIFICATION_CODES = ('DEVICE_STARTED_FIRE_AT_SHOT', 'DEVICE_STARTED_FIRE_AT_RAMMING', 'FIRE_STOPPED')
FIRE_NOTIFICATION_INDICES = dict(((x[1], x[0]) for x in enumerate(FIRE_NOTIFICATION_CODES)))
DAMAGE_INFO_CODES = ['DEVICE_CRITICAL',
 'DEVICE_DESTROYED',
 'TANKMAN_HIT',
 'DEVICE_CRITICAL_AT_SHOT',
 'DEVICE_DESTROYED_AT_SHOT',
 'DEVICE_CRITICAL_AT_RAMMING',
 'DEVICE_DESTROYED_AT_RAMMING',
 'TANKMAN_HIT_AT_SHOT',
 'DEATH_FROM_DEVICE_EXPLOSION_AT_SHOT',
 'DEVICE_CRITICAL_AT_FIRE',
 'DEVICE_DESTROYED_AT_FIRE',
 'DEVICE_CRITICAL_AT_WORLD_COLLISION',
 'DEVICE_DESTROYED_AT_WORLD_COLLISION',
 'DEVICE_CRITICAL_AT_DROWNING',
 'DEVICE_DESTROYED_AT_DROWNING',
 'DEVICE_REPAIRED_TO_CRITICAL',
 'DEVICE_REPAIRED',
 'TANKMAN_HIT_AT_WORLD_COLLISION',
 'TANKMAN_HIT_AT_DROWNING',
 'TANKMAN_RESTORED',
 'DEATH_FROM_DEVICE_EXPLOSION_AT_FIRE',
 'ENGINE_CRITICAL_AT_UNLIMITED_RPM',
 'ENGINE_DESTROYED_AT_UNLIMITED_RPM',
 'ENGINE_CRITICAL_AT_BURNOUT',
 'ENGINE_DESTROYED_AT_BURNOUT',
 'DEATH_FROM_SHOT',
 'DEATH_FROM_INACTIVE_CREW_AT_SHOT',
 'DEATH_FROM_RAMMING',
 'DEATH_FROM_MINE_EXPLOSION',
 'DEATH_FROM_FIRE',
 'DEATH_FROM_INACTIVE_CREW',
 'DEATH_FROM_DROWNING',
 'DEATH_FROM_WORLD_COLLISION',
 'DEATH_FROM_INACTIVE_CREW_AT_WORLD_COLLISION',
 'DEATH_FROM_DEATH_ZONE',
 'DEATH_FROM_STATIC_DEATH_ZONE',
 'DEATH_FROM_MINEFIELD_ZONE',
 'DEATH_FROM_GAS_ATTACK',
 'DEATH_FROM_OVERTURN',
 'DEATH_FROM_ARTILLERY_PROTECTION',
 'DEATH_FROM_ARTILLERY_SECTOR',
 'DEATH_FROM_BOMBER',
 'DEATH_FROM_RECOVERY',
 'DEATH_FROM_KAMIKAZE',
 'DEATH_FROM_FIRE_CIRCLE',
 'DEATH_FROM_THUNDER_STRIKE',
 'DEATH_FROM_CORRODING_SHOT',
 'DEATH_FROM_CLING_BRANDER',
 'DEVICE_DESTROYED_AT_MINEFIELD_ZONE',
 'DEATH_FROM_DAMAGE_ZONE']

class IGR_TYPE:
    NONE = 0
    BASE = 1
    PREMIUM = 2
    RANGE = (BASE, PREMIUM)


class EVENT_TYPE:
    ACTION = 1
    BATTLE_QUEST = 2
    TOKEN_QUEST = 3
    PERSONAL_QUEST = 6
    REF_SYSTEM_QUEST_DEPRECATED = 7
    POTAPOV_QUEST = 8
    PERSONAL_MISSION = 8
    GROUP = 9
    TUTORIAL = 11
    MOTIVE_QUEST = 12
    RANKED_QUEST = 13
    ELEN_QUEST = 14
    HANGAR_QUEST = 15
    NT_QUEST = 16
    C11N_PROGRESSION = 17
    LAST = 17
    NAME_TO_TYPE = {'battleQuest': BATTLE_QUEST,
     'tokenQuest': TOKEN_QUEST,
     'personalQuest': PERSONAL_QUEST,
     'potapovQuest': POTAPOV_QUEST,
     'group': GROUP,
     'tutorial': TUTORIAL,
     'motiveQuest': MOTIVE_QUEST,
     'rankedQuest': RANKED_QUEST,
     'elenQuest': ELEN_QUEST,
     'hangarQuest': HANGAR_QUEST,
     'NTQuest': NT_QUEST,
     'c11nProgression': C11N_PROGRESSION}
    TYPE_TO_NAME = dict(zip(NAME_TO_TYPE.values(), NAME_TO_TYPE.keys()))
    QUEST_RANGE = (BATTLE_QUEST,
     TOKEN_QUEST,
     PERSONAL_QUEST,
     POTAPOV_QUEST,
     PERSONAL_MISSION,
     GROUP,
     MOTIVE_QUEST,
     RANKED_QUEST,
     HANGAR_QUEST,
     NT_QUEST)
    LIKE_BATTLE_QUESTS = (BATTLE_QUEST,
     PERSONAL_QUEST,
     POTAPOV_QUEST,
     PERSONAL_MISSION,
     MOTIVE_QUEST,
     RANKED_QUEST,
     NT_QUEST)
    LIKE_TOKEN_QUESTS = (TOKEN_QUEST,)
    ONE_BONUS_QUEST = (TOKEN_QUEST,
     POTAPOV_QUEST,
     PERSONAL_MISSION,
     RANKED_QUEST)
    QUEST_WITH_DYNAMIC_CLIENT_DATA = (PERSONAL_QUEST,)
    SHARED_QUESTS = (POTAPOV_QUEST, PERSONAL_MISSION, MOTIVE_QUEST)
    QUESTS_WITH_SHOP_BUTTON = (BATTLE_QUEST, TOKEN_QUEST, PERSONAL_QUEST)
    QUEST_WITHOUT_DYNAMIC_UPDATE = (POTAPOV_QUEST, NT_QUEST)
    QUEST_USE_FOR_C11N_PROGRESS = (TOKEN_QUEST, BATTLE_QUEST)
    MISC_DATA_RANGE = (BATTLE_QUEST, TOKEN_QUEST)


class BATTLE_PROGRESS_CATEGORY:
    DAILY_QUESTS = 0
    WEEKLY_QUESTS = 1
    BATTLE_MATTERS = 2
    BATTLE_PASS = 3
    PERSONAL_MISSONS_3 = 4
    PRESTIGE = 5
    RESEARCH_NEW_MODULES_AND_VEHICLES = 6
    COMMON_QUESTS = 7
    CHALLENGES_MISSIONS = 10


class QUEST_DATA_IDX:
    QUESTS = 0
    IN_VARS = 1
    OUT_VARS = 2
    ALIASES = 3
    KILLED_CLAN_SETS = 4
    VEHICLE_SETS = 5
    ACHIEVEMENT_SETS = 6
    IN_CLAN_SETS = 7
    CLAN_CAMOUFLAGES = 8
    MISC = 9
    TOKEN2IDXS = 10
    INVENTORY_SETS = 11


class QUEST_SOURCE:
    DYNAMIC = 1
    STATIC = 2
    AUTO_GENERATED = 3
    BATTLE_AND_TOKEN = 4
    ALIAS_PREFIXES = {DYNAMIC: 'd',
     STATIC: 's',
     AUTO_GENERATED: 'g',
     BATTLE_AND_TOKEN: 'b'}


class QUEST_RUN_FLAGS:
    POSTBATTLE = 1
    LOGIN = 2
    CLICK = 3
    POSTRANKED = 4
    RANGE = (POSTBATTLE,
     LOGIN,
     CLICK,
     POSTRANKED)
    NAME_TO_TYPE = {'postbattle': POSTBATTLE,
     'login': LOGIN,
     'click': CLICK,
     'postranked': POSTRANKED}
    TYPE_TO_NAME = {x[1]:x[0] for x in NAME_TO_TYPE.items()}


DEFAULT_QUEST_START_TIME = 1
DEFAULT_QUEST_FINISH_TIME = 4102444800L
PERSONAL_MISSION_FREE_TOKEN_NAME = 'free_award_list'
PERSONAL_MISSION_2_FREE_TOKEN_NAME = 'free_award_list_2'
PERSONAL_MISSION_FREE_TOKEN_EXPIRE = 4104777660L
PERSONAL_MISSION_PAWN_COST = 1
PERSONAL_MISSION_FINAL_PAWN_COST = 4
PERSONAL_MISSION_2_FINAL_PAWN_COST = 3
PERSONAL_MISSION_FREE_TOKENS_LIMIT = 21
RESOURCE_TOKEN_PREFIX = 'resource:'
CURRENCY_TOKEN_PREFIX = 'currency:'
PREMIUM_TOKEN_PREFIX = 'prem_acc'
EPIC_ABILITY_PTS_NAME = 'abilityPts'
OFFER_TOKEN_PREFIX = 'offer:'
ENDLESS_TOKEN_TIME_STRING = '28.01.2100 00:01'
ENDLESS_TOKEN_TIME = int(calendar.timegm(time.strptime(ENDLESS_TOKEN_TIME_STRING, '%d.%m.%Y %H:%M')))
END_OF_GAME_DAY = {'endOfGameDay': True}
LOOTBOX_TOKEN_PREFIX = 'lootBox:'
REROLL_STOP_TOKEN_PREFIX = 'reroll_stop:'
TWITCH_TOKEN_PREFIX = 'token:twitch'
CUSTOMIZATION_PROGRESS_PREFIX = 'cust_progress_'
STYLE_3D_PROGRESS_PREFIX = 'style_3D_progress'
EMAIL_CONFIRMATION_QUEST_ID = 'email_confirmation'
EMAIL_CONFIRMATION_TOKEN_NAME = 'acc_completion:email_confirm'
DEMO_ACCOUNT_ATTR = 'isDemoAccount'
HAS_PM1_COMPLETED_TOKEN = 'has_completed_pm1'
HAS_PM2_COMPLETED_TOKEN = 'has_completed_pm2'
HAS_PM3_COMPLETED_TOKEN = 'has_completed_pm3'
HAS_PM4_COMPLETED_TOKEN = 'has_completed_pm4'
HAS_PM_BRANCH_COMPLETED_TOKEN = 'has_completed_pm_branch'
PM_FINISHED_OPERATION_TEMPLATE = 'token:pt:s{}:t{}:finished:base'
PM_FINISHED_WITH_HONOR_OPERATION_TEMPLATE = 'token:pt:s{}:t{}:finished:honor'
PM_FINISHED_WITH_HONOR_SEASON_TEMPLATE = 'token:pt:s{}:finished:honor'
LINKED_SET_UNFINISHED_TOKEN = 'linkedset_unfinished'
FREE_PREMIUM_CREW_LOG_EXT_PREFIX = 'free_premium_crew:level:'
ATTACHMENTS_SET_TOKEN_PREFIX = 'attachments_set'

def personalMissionFreeTokenName(branch):
    return PERSONAL_MISSION_FREE_TOKEN_NAME if branch <= 1 else '_'.join([PERSONAL_MISSION_FREE_TOKEN_NAME, str(branch)])


class QUEST_CODE_TYPE:
    XMLAUTOGENERATED = 0
    HANDCODED = 1


DAMAGE_INFO_INDICES = {code:index for index, code in enumerate(DAMAGE_INFO_CODES)}
DAMAGE_INFO_CODES_PER_ATTACK_REASON = {}
CLIENT_INACTIVITY_TIMEOUT = 40

class CHAT_LOG:
    NONE = 0
    MESSAGES = 1
    ACTIONS = 2


CHAT_MESSAGE_MAX_LENGTH = 1024
CHAT_MESSAGE_MAX_LENGTH_IN_BATTLE = 140

class PROMO_CUTOUT:
    OFF = 0
    ON = 1


class VEHICLE_CLASS:
    LIGHT_TANK = 'lightTank'
    MEDIUM_TANK = 'mediumTank'
    HEAVY_TANK = 'heavyTank'
    SPG = 'SPG'
    AT_SPG = 'AT-SPG'


VEHICLE_CLASSES = ('lightTank', 'mediumTank', 'heavyTank', 'SPG', 'AT-SPG')
VEHICLE_CLASS_INDICES = dict(((x[1], x[0]) for x in enumerate(VEHICLE_CLASSES)))
VEHICLE_CLASSES_DETECTED_BY_ENEMY_SHOT_PREDICTOR = {'SPG'}
MIN_VEHICLE_LEVEL = 1
MAX_VEHICLE_LEVEL = 11
VEHICLE_NO_INV_ID = -1

class TEAMS_IN_ARENA:
    MAX_TEAMS = 40
    MIN_TEAMS = 2
    ANY_TEAM = 0


class QUEUE_TYPE:
    UNKNOWN = 0
    RANDOMS = 1
    COMPANIES = 2
    VOLUNTEERS = 3
    UNITS = 5
    EVENT_BATTLES = 7
    UNIT_ASSEMBLER = 8
    SPEC_BATTLE = 13
    FALLOUT_CLASSIC = 14
    FALLOUT_MULTITEAM = 15
    STRONGHOLD_UNITS = 16
    RANKED = 17
    EPIC = 19
    TOURNAMENT_UNITS = 20
    BATTLE_ROYALE = 21
    BATTLE_ROYALE_TOURNAMENT = 22
    MAPBOX = 23
    MAPS_TRAINING = 24
    RTS = 25
    RTS_1x1 = 26
    RTS_BOOTCAMP = 27
    FUN_RANDOM = 28
    COMP7 = 29
    WINBACK = 30
    RANDOM_NP2 = 32
    COMP7_LIGHT = 33
    STORY_MODE = 100
    FALLOUT = (FALLOUT_CLASSIC, FALLOUT_MULTITEAM)
    FUN_RANDOM_RANGE = (FUN_RANDOM,)
    ALL = (RANDOMS,
     COMPANIES,
     VOLUNTEERS,
     UNITS,
     EVENT_BATTLES,
     UNIT_ASSEMBLER,
     SPEC_BATTLE,
     FALLOUT,
     FALLOUT_CLASSIC,
     FALLOUT_MULTITEAM,
     STRONGHOLD_UNITS,
     RANKED,
     EPIC,
     TOURNAMENT_UNITS,
     BATTLE_ROYALE,
     BATTLE_ROYALE_TOURNAMENT,
     MAPBOX,
     MAPS_TRAINING,
     RTS,
     RTS_1x1,
     RTS_BOOTCAMP,
     FUN_RANDOM,
     COMP7,
     WINBACK,
     RANDOM_NP2,
     COMP7_LIGHT,
     STORY_MODE)
    REMOVED = (COMPANIES,)
    BASE_ON_DEQUEUE = (RANDOMS,
     EVENT_BATTLES,
     UNITS,
     EPIC,
     BATTLE_ROYALE,
     MAPBOX,
     FUN_RANDOM,
     COMP7,
     RANDOM_NP2,
     COMP7_LIGHT)


QUEUE_TYPE_NAMES = {v:k for k, v in viewitems(QUEUE_TYPE.__dict__) if isinstance(v, int)}
QUEUE_TYPE_IDS = {v.lower():k for k, v in viewitems(QUEUE_TYPE_NAMES)}
ARENA_BONUS_TYPE_TO_QUEUE_TYPE = {ARENA_BONUS_TYPE.UNKNOWN: QUEUE_TYPE.UNKNOWN,
 ARENA_BONUS_TYPE.REGULAR: QUEUE_TYPE.RANDOMS,
 ARENA_BONUS_TYPE.TRAINING: QUEUE_TYPE.UNKNOWN,
 ARENA_BONUS_TYPE.TOURNAMENT: QUEUE_TYPE.TOURNAMENT_UNITS,
 ARENA_BONUS_TYPE.CLAN: QUEUE_TYPE.UNKNOWN,
 ARENA_BONUS_TYPE.CYBERSPORT: QUEUE_TYPE.UNITS,
 ARENA_BONUS_TYPE.EVENT_BATTLES: QUEUE_TYPE.EVENT_BATTLES,
 ARENA_BONUS_TYPE.GLOBAL_MAP: QUEUE_TYPE.UNKNOWN,
 ARENA_BONUS_TYPE.TOURNAMENT_REGULAR: QUEUE_TYPE.TOURNAMENT_UNITS,
 ARENA_BONUS_TYPE.TOURNAMENT_CLAN: QUEUE_TYPE.TOURNAMENT_UNITS,
 ARENA_BONUS_TYPE.FALLOUT_CLASSIC: QUEUE_TYPE.FALLOUT_CLASSIC,
 ARENA_BONUS_TYPE.FALLOUT_MULTITEAM: QUEUE_TYPE.FALLOUT_MULTITEAM,
 ARENA_BONUS_TYPE.SORTIE_2: QUEUE_TYPE.STRONGHOLD_UNITS,
 ARENA_BONUS_TYPE.FORT_BATTLE_2: QUEUE_TYPE.STRONGHOLD_UNITS,
 ARENA_BONUS_TYPE.RANKED: QUEUE_TYPE.RANKED,
 ARENA_BONUS_TYPE.EPIC_RANDOM: QUEUE_TYPE.RANDOMS,
 ARENA_BONUS_TYPE.EPIC_RANDOM_TRAINING: QUEUE_TYPE.UNKNOWN,
 ARENA_BONUS_TYPE.EVENT_BATTLES_2: QUEUE_TYPE.UNKNOWN,
 ARENA_BONUS_TYPE.EPIC_BATTLE: QUEUE_TYPE.EPIC,
 ARENA_BONUS_TYPE.EPIC_BATTLE_TRAINING: QUEUE_TYPE.UNKNOWN,
 ARENA_BONUS_TYPE.BATTLE_ROYALE_SOLO: QUEUE_TYPE.BATTLE_ROYALE,
 ARENA_BONUS_TYPE.BATTLE_ROYALE_SQUAD: QUEUE_TYPE.BATTLE_ROYALE,
 ARENA_BONUS_TYPE.TOURNAMENT_EVENT: QUEUE_TYPE.TOURNAMENT_UNITS,
 ARENA_BONUS_TYPE.BOB: QUEUE_TYPE.UNKNOWN,
 ARENA_BONUS_TYPE.EVENT_RANDOM: QUEUE_TYPE.RANDOMS,
 ARENA_BONUS_TYPE.BATTLE_ROYALE_TRN_SOLO: QUEUE_TYPE.BATTLE_ROYALE_TOURNAMENT,
 ARENA_BONUS_TYPE.BATTLE_ROYALE_TRN_SQUAD: QUEUE_TYPE.BATTLE_ROYALE_TOURNAMENT,
 ARENA_BONUS_TYPE.WEEKEND_BRAWL: QUEUE_TYPE.UNKNOWN,
 ARENA_BONUS_TYPE.MAPBOX: QUEUE_TYPE.MAPBOX,
 ARENA_BONUS_TYPE.MAPS_TRAINING: QUEUE_TYPE.MAPS_TRAINING,
 ARENA_BONUS_TYPE.RTS: QUEUE_TYPE.RTS,
 ARENA_BONUS_TYPE.RTS_1x1: QUEUE_TYPE.RTS_1x1,
 ARENA_BONUS_TYPE.RTS_BOOTCAMP: QUEUE_TYPE.RTS_BOOTCAMP,
 ARENA_BONUS_TYPE.TRAINING_COMP7: QUEUE_TYPE.COMP7,
 ARENA_BONUS_TYPE.WINBACK: QUEUE_TYPE.WINBACK,
 ARENA_BONUS_TYPE.RANDOM_NP2: QUEUE_TYPE.RANDOM_NP2}
USER_ACTIVE_CHANNELS_LIMIT = 100

class INVOICE_EMITTER:
    PAYMENT_SYSTEM = 1
    BACKYARD = 2
    COMMUNITY = 3
    PORTAL = 4
    DEVELOPMENT = 5
    CN_GIFT = 6
    CN_BUY = 7
    ACTION_APPLIER = 9
    WG = 10
    WGCW = 11
    PSS = 12
    WOTRP = 13
    NEGATIVE = (BACKYARD,
     COMMUNITY,
     PORTAL,
     DEVELOPMENT,
     CN_GIFT,
     CN_BUY,
     WG,
     WGCW,
     PSS,
     WOTRP)
    RANGE = (PAYMENT_SYSTEM,
     BACKYARD,
     COMMUNITY,
     PORTAL,
     DEVELOPMENT,
     CN_GIFT,
     CN_BUY,
     ACTION_APPLIER,
     WG,
     WGCW,
     PSS,
     WOTRP)


class INVOICE_ASSET:
    GOLD = 1
    CREDITS = 2
    PREMIUM = 3
    DATA = 4
    FREE_XP = 5
    FORT_RESOURCE = 6
    CRYSTAL = 7
    EVENT_COIN = 8
    BPCOIN = 9
    PURCHASE = 10
    EQUIP_COIN = 11


class INVOICE_LIMITS:
    GOLD_MAX = 1000000
    CRYSTAL_MAX = 1000000
    CREDITS_MAX = 100000000
    FORT_RESOURCE_MAX = 100000000
    FREEXP_MAX = 100000000
    EVENT_COIN_MAX = 1000000
    BPCOIN_MAX = 1000000
    SLOTS_MAX = 1000
    BERTHS_MAX = 1000
    TOKENS_MAX = 10000
    GOODIES_MAX = 1000
    PERMANENT_CUST_MAX = 100
    NON_PERMANENT_CUST_MAX = 365
    TMAN_FREEXP_MAX = 100000000
    TMAN_SKILLS_MAX = 5
    CREW_SKINS = 100
    BLUEPRINTS_MAX = 1000
    PREMIUM_DAYS_MAX = 1830
    BATTLE_PASS_POINTS = 100000
    ENTITLEMENTS_MAX = 10000
    RANKED_DAILY_BATTLES_MAX = 1000
    RANKED_BONUS_BATTLES_MAX = 1000
    EQUIP_COIN_MAX = 1000000


class RentType(object):
    NO_RENT = 0
    TIME_RENT = 1
    BATTLES_RENT = 2
    WINS_RENT = 3
    SEASON_RENT = 4
    SEASON_CYCLE_RENT = 5
    WOTPLUS_RENT = 6
    TELECOM_RENT = 7


class GameSeasonType(object):
    NONE = 0
    RANKED = 1
    EPIC = 2
    BATTLE_ROYALE = 3
    MAPBOX = 4
    EVENT_BATTLES = 5


SEASON_TYPE_BY_NAME = {'ranked': GameSeasonType.RANKED,
 'epic': GameSeasonType.EPIC,
 'battle_royale': GameSeasonType.BATTLE_ROYALE,
 'mapbox': GameSeasonType.MAPBOX,
 'event_battles': GameSeasonType.EVENT_BATTLES}
SEASON_NAME_BY_TYPE = {val:key for key, val in SEASON_TYPE_BY_NAME.items()}
CHANNEL_SEARCH_RESULTS_LIMIT = 50
USER_SEARCH_RESULTS_LIMIT = 50

class USER_SEARCH_MODE:
    ALL = 0
    ONLINE = 1
    OFFLINE = 2


class AOGAS_TIME:
    REDUCED_GAIN = 10200
    NO_GAIN = 17400
    RESET = 18000


USE_SERVER_BAD_WORDS_FILTER = IS_CHINA

class SERVER_BAD_WORDS_FILTER_MODE:
    ACCOUNT = 1
    CHANNEL = 2


CURRENT_SERVER_BAD_WORDS_FILTER_MODE = SERVER_BAD_WORDS_FILTER_MODE.CHANNEL

class CREDENTIALS_RESTRICTION:
    BASIC = 0
    CHINESE = 1
    KOREA = 3
    SANDBOX = 4
    CT = 5


if IS_CHINA:
    CREDENTIALS_RESTRICTION_SET = CREDENTIALS_RESTRICTION.CHINESE
elif IS_KOREA:
    CREDENTIALS_RESTRICTION_SET = CREDENTIALS_RESTRICTION.KOREA
elif IS_SANDBOX:
    CREDENTIALS_RESTRICTION_SET = CREDENTIALS_RESTRICTION.SANDBOX
elif IS_CT:
    CREDENTIALS_RESTRICTION_SET = CREDENTIALS_RESTRICTION.CT
else:
    CREDENTIALS_RESTRICTION_SET = CREDENTIALS_RESTRICTION.BASIC

class AUTO_MAINTENANCE_TYPE:
    REPAIR = 1
    LOAD_AMMO = 2
    EQUIP = 3
    EQUIP_BOOSTER = 4
    CUSTOMIZATION = 5


class AUTO_MAINTENANCE_RESULT:
    OK = 0
    NOT_ENOUGH_ASSETS = 1
    NOT_PERFORMED = 2
    DISABLED_OPTION = 3
    RENT_IS_OVER = 5
    RENT_IS_ALMOST_OVER = 6
    BUY_NOT_AUTO_EQUIP = 7


class REQUEST_COOLDOWN:
    PLAYER_DOSSIER = 1.0
    PLAYER_CLAN_INFO = 1.0
    PLAYER_GLOBAL_RATING = 1.0
    PLAYERS_GLOBAL_RATING = 1.0
    PREBATTLE_CREATION = 4.0
    PREBATTLE_NOT_READY = 2.0
    PREBATTLE_TEAM_NOT_READY = 1.0
    PREBATTLE_JOIN = 1.0
    PREBATTLE_INVITES = 8.0
    REQUEST_CHAT_TOKEN = 10.0
    REQUEST_WEB_TOKEN = 4.0
    REQUEST_TOKEN = 10.0
    UNIT_CHANGE_FLAGS = 4.0
    UNIT_SET_READY = 2.0
    UNIT_BROWSER_REFRESH = 4.0
    CLIENT_LOG_UX_DATA_COOLDOWN = 2.0
    CLIENT_LOG_XMPP_DATA_COOLDOWN = 10.0
    CALL_GM_METHOD = 0.5
    GM_KEEP_ALIVE = 60.0
    SEND_INVITATION_COOLDOWN = 1.0
    RUN_QUEST = 1.0
    PAWN_FREE_AWARD_LIST = 1.0
    LOOTBOX = 1.0
    LOOTBOX_REROLL = 1.0
    BADGES = 2.0
    CREW_SKINS = 0.3
    BPF_COMMAND = 1.0
    BPF_SEEN = 0.2
    FL_REWARD = 5.0
    NATION_CHANGE = 5.0
    MAKE_DENUNCIATION = 1.0
    PREFERRED_MAPS = 1.0
    APPLY_ADDITIONAL_XP = 2.0
    SINGLE_TOKEN = 5.0
    CMD_BUY_VEHICLE = 5.0
    ANONYMIZER = 1.0
    UPDATE_IN_BATTLE_PLAYER_RELATIONS = 1.0
    FLUSH_RELATIONS = 1.0
    EQUIP_ENHANCEMENT = 1.0
    DISMOUNT_ENHANCEMENT = 1.0
    BUY_BATTLE_PASS = 1.0
    BUY_BATTLE_PASS_LEVELS = 1.0
    ABILITIES = 1.0
    CREW_BOOKS = 0.5
    REPAIR_VEHICLE = 0.5
    RECEIVE_OFFER_GIFT = 1.0
    RECEIVE_OFFER_GIFT_MULTIPLE = 1.0
    SET_OFFER_BANNER_SEEN = 0.3
    EQUIP_OPTDEV = 1.0
    CHANGE_EVENT_ENQUEUE_DATA = 1.0
    CMD_EQUIP_OPT_DEVS_SEQUENCE = 1.0
    MAPS_TRAINING_INITIAL_CONFIGURATION = 2.5
    BLUEPRINTS_CONVERT_SALE = 1.0
    TANKMAN_RESPECIALIZE = 1.0
    POST_PROGRESSION_BASE = 1.0
    POST_PROGRESSION_CELL = 0.5
    SYNC_GIFTS = 0.5
    WATCH_REPLAY = 5.0
    VEHICLE_IN_BATTLE_SWITCH = 2.0
    VEHICLE_BAN_SELECTION = 0.5
    SET_VIVOX_PRESENCE = 0.5
    UNIT_UPDATE_EXTRAS = 2.0
    SET_ACHIEVEMENTS20_LAYOUT = 1.0
    COMPLEX_OPERATION = 10.0
    CMD_EQUIP_TMAN = 0.5
    CMD_TMAN_RESTORE = 1.0
    CMD_REMOVE_ONBOARDING = 10
    CMD_EXCHANGE = 1.0
    CMD_FREE_XP_CONV = 1.0
    RESET_ALL_TANKMEN_SKILLS = 60.0
    FILL_ALL_TANKMEN_SKILLS = 60.0
    CMD_EASY_TANK_EQUIP_APPLY = 1.0
    CMD_SELLING = 3.0
    CMD_PET_SYSTEM_BUY_PET = 1.0
    CMD_PET_SYSTEM_SELECT_ACTIVE_PET = 1.0
    CMD_PET_SYSTEM_INTERACT_WITH_EVENT = 0.5
    CMD_PET_SYSTEM_SELECT_PET_STATE_BEHAVIOR = 1.0
    CMD_PET_SYSTEM_SELECT_PET_NAME = 1.0
    CMD_PET_SYSTEM_SELECT_ACTIVE_PET_BONUS = 0.5
    CMD_PET_SYSTEM_ADD_SYNERGY = 1.0
    CMD_CHALLENGE_ACTIVATE = 5.0
    CMD_CHALLENGE_RESTART = 5.0
    CMD_CHALLENGE_SURRENDER = 5.0
    CMD_CHALLENGES_CHEAT = 1.0


class REQUEST_RATE_LIMIT:
    RESET_NOVELTY_MARKERS = (4, 2.0)


IS_SHOW_INGAME_HELP_FIRST_TIME = False

class DENUNCIATION:
    NOT_FAIR_PLAY = 1
    FORBIDDEN_NICK = 2
    BOT = 3
    INCORRECT_BEHAVIOR = 7


DENUNCIATIONS_PER_DAY = 10

class VIOLATOR_KIND:
    UNKNOWN = 0
    ENEMY = 1
    ALLY = 2


GROUND_TYPE_BY_NAME = {'none': 0,
 'firm': 1,
 'medium': 2,
 'soft': 3,
 'slope': 4,
 'death_zone': 5}
GROUND_TYPE_NAME_BY_INDEX = {v:k for k, v in GROUND_TYPE_BY_NAME.items()}

class DROWN_WARNING_LEVEL:
    SAFE = 0
    CAUTION = 1
    DANGER = 2

    @classmethod
    def isDrowning(cls, warningLevel):
        return warningLevel == cls.DANGER


class OVERTURN_WARNING_LEVEL:
    SAFE = 0
    CAUTION = 1
    DANGER = 2
    BLOCKED = 3

    @classmethod
    def isOverturned(cls, warningLevel):
        return warningLevel in (cls.CAUTION, cls.DANGER, cls.BLOCKED)


class OVERTURN_CONDITION:
    IGNORING_DELAY = 0.3
    ONBOARD_COSINE = cos(radians(70))
    OVERTURN_COSINE = cos(radians(120))
    HULL_PRESSURE = 0.1


class ARTILLERY_STRIKE_ZONE_STATUS:
    OUTSIDE_ZONE = 0
    INSIDE_ZONE = 1


TREE_TAG = 'tree'
CUSTOM_DESTRUCTIBLE_TAGS = ('monument',)
DESTR_CODES_BY_TAGS = {tag:code for code, tag in enumerate(CUSTOM_DESTRUCTIBLE_TAGS)}
DESTR_CODES_BY_TAGS[TREE_TAG] = len(CUSTOM_DESTRUCTIBLE_TAGS)
DESTR_TAGS_BY_CODES = {code:tag for tag, code in DESTR_CODES_BY_TAGS.items()}

class SYS_MESSAGE_CLAN_EVENT:
    LEFT_CLAN = 1


SYS_MESSAGE_CLAN_EVENT_NAMES = {v:k for k, v in SYS_MESSAGE_CLAN_EVENT.__dict__.items() if not k.startswith('_')}

class SYS_MESSAGE_FORT_EVENT:
    FORT_READY = 1
    RESERVE_ACTIVATED = 2
    RESERVE_EXPIRED = 3
    RESERVE_PRODUCED = 4
    STORAGE_OVERFLOW = 5
    ORDER_CANCELED = 6
    REATTACHED_TO_BASE = 7
    DEF_HOUR_ACTIVATED = 8
    OFF_DAY_ACTIVATED = 9
    VACATION_STARTED = 10
    VACATION_FINISHED = 11
    DEF_HOUR_SHUTDOWN = 12
    DEF_HOUR_CHANGED = 13
    PERIPHERY_CHANGED = 14
    BUILDING_DAMAGED = 15
    BASE_DESTROYED = 16
    SPECIAL_ORDER_EXPIRED = 17
    ORDER_COMPENSATED = 18
    ATTACK_PLANNED = 19
    DEFENCE_PLANNED = 20
    BATTLE_DELETED = 21
    RESOURCE_SET = 22
    RESERVE_SET = 23
    FORT_GOT_8_LEVEL = 24
    BATTLE_DELETED_LEVEL = 25


SYS_MESSAGE_FORT_EVENT_NAMES = {v:k for k, v in SYS_MESSAGE_FORT_EVENT.__dict__.items() if not k.startswith('_')}

class FORT_BUILDING_TYPE:
    MILITARY_BASE = 1
    FINANCIAL_DEPT = 2
    TANKODROME = 3
    TRAINING_DEPT = 4
    MILITARY_ACADEMY = 5
    TRANSPORT_DEPT = 6
    INTENDANT_SERVICE = 7
    TROPHY_BRIGADE = 8
    OFFICE = 9
    MILITARY_SHOP = 10
    ARTILLERY_SHOP = 11
    BOMBER_SHOP = 12
    _ALL = (MILITARY_BASE,
     FINANCIAL_DEPT,
     TANKODROME,
     TRAINING_DEPT,
     MILITARY_ACADEMY,
     TRANSPORT_DEPT,
     INTENDANT_SERVICE,
     TROPHY_BRIGADE,
     OFFICE,
     MILITARY_SHOP,
     ARTILLERY_SHOP,
     BOMBER_SHOP)


FORT_BUILDING_TYPE_NAMES = {v:k for k, v in FORT_BUILDING_TYPE.__dict__.items() if not k.startswith('_')}

class FORT_ORDER_TYPE:
    COMBAT_PAYMENTS = 1
    TACTICAL_TRAINING = 2
    ADDITIONAL_BRIEFING = 3
    MILITARY_EXERCISES = 4
    HEAVY_TRANSPORT = 5
    EVACUATION = 6
    REQUISITION = 7
    SPECIAL_MISSION = 8
    EVACUATION_EXPIRE = 9
    REQUISITION_EXPIRE = 10
    ARTILLERY = 11
    BOMBER = 12
    COMBAT_PAYMENTS_2_0 = 13
    MILITARY_EXERCISES_2_0 = 14
    TACTICAL_TRAINING_2_0 = 15
    ADDITIONAL_BRIEFING_2_0 = 16
    HEAVY_TRANSPORT_2_0 = 17
    REQUISITION_2_0 = 18
    ALL = (COMBAT_PAYMENTS,
     TACTICAL_TRAINING,
     ADDITIONAL_BRIEFING,
     MILITARY_EXERCISES,
     HEAVY_TRANSPORT,
     EVACUATION,
     REQUISITION,
     SPECIAL_MISSION,
     EVACUATION_EXPIRE,
     REQUISITION_EXPIRE,
     ARTILLERY,
     BOMBER,
     COMBAT_PAYMENTS_2_0,
     MILITARY_EXERCISES_2_0,
     TACTICAL_TRAINING_2_0,
     ADDITIONAL_BRIEFING_2_0,
     HEAVY_TRANSPORT_2_0,
     REQUISITION_2_0)
    ACTIVATED = (COMBAT_PAYMENTS,
     TACTICAL_TRAINING,
     ADDITIONAL_BRIEFING,
     MILITARY_EXERCISES,
     HEAVY_TRANSPORT,
     EVACUATION,
     REQUISITION,
     SPECIAL_MISSION,
     COMBAT_PAYMENTS_2_0,
     MILITARY_EXERCISES_2_0,
     TACTICAL_TRAINING_2_0,
     ADDITIONAL_BRIEFING_2_0,
     HEAVY_TRANSPORT_2_0,
     REQUISITION_2_0)
    CONSUMABLES = (BOMBER, ARTILLERY)
    _EXPIRATION_TO_SOURCE = {EVACUATION_EXPIRE: EVACUATION,
     REQUISITION_EXPIRE: REQUISITION}
    COMPATIBLES = (EVACUATION, REQUISITION, SPECIAL_MISSION)

    @staticmethod
    def isOrderPermanent(orderID):
        return orderID in (FORT_ORDER_TYPE.EVACUATION, FORT_ORDER_TYPE.REQUISITION)

    @staticmethod
    def isOrderCompatible(orderID):
        return orderID in FORT_ORDER_TYPE.COMPATIBLES


FORT_ORDER_TYPE_NAMES = {v:k for k, v in FORT_ORDER_TYPE.__dict__.items() if v in FORT_ORDER_TYPE.ALL}

class USER_SERVER_SETTINGS:
    VERSION = 0
    GAME = 1
    HIDE_MARKS_ON_GUN = 500
    GAME_EXTENDED = 59
    GAME_EXTENDED_2 = 102
    EULA_VERSION = 54
    ARCADE_AIM_1 = 43
    ARCADE_AIM_2 = 44
    ARCADE_AIM_3 = 45
    ARCADE_AIM_4 = 63
    SNIPER_AIM_1 = 46
    SNIPER_AIM_2 = 47
    SNIPER_AIM_3 = 48
    SNIPER_AIM_4 = 64
    SPG_AIM = 65
    DOG_TAGS = 68
    BATTLE_COMM = 69
    BATTLE_HUD = 71
    BATTLE_EVENTS = 84
    BATTLE_MATTERS_QUESTS = 89
    QUESTS_PROGRESS = 90
    SESSION_STATS = 96
    CONTOUR = 106
    UI_STORAGE_2 = 109
    SENIORITY_AWARDS = 113
    REFERRAL_PROGRAM = 114
    ADVANCED_ACHIEVEMENTS_STORAGE = 115
    PERSONAL_MISSION_3 = 124
    PERSONAL_MISSION_4 = 129
    _ALL = (GAME,
     HIDE_MARKS_ON_GUN,
     EULA_VERSION,
     GAME_EXTENDED,
     BATTLE_MATTERS_QUESTS,
     SESSION_STATS,
     DOG_TAGS,
     GAME_EXTENDED_2,
     BATTLE_HUD,
     CONTOUR,
     UI_STORAGE_2,
     BATTLE_EVENTS,
     SENIORITY_AWARDS,
     ADVANCED_ACHIEVEMENTS_STORAGE,
     BATTLE_COMM,
     PERSONAL_MISSION_3,
     PERSONAL_MISSION_4)

    @classmethod
    def isBattleInvitesForbidden(cls, settings):
        return not settings[cls.GAME_EXTENDED] >> 2 & 1 if settings and cls.GAME_EXTENDED in settings else False


INT_USER_SETTINGS_KEYS = {USER_SERVER_SETTINGS.VERSION: 'Settings version',
 USER_SERVER_SETTINGS.GAME: 'Game section settings',
 2: 'Graphics section settings',
 3: 'Sound section settings',
 4: 'Controls section settings',
 5: 'Keyboard section settings',
 6: 'Keyboard section settings',
 7: 'Keyboard section settings',
 8: 'Keyboard section settings',
 9: 'Keyboard section settings',
 10: 'Keyboard section settings',
 11: 'Keyboard section settings',
 12: 'Keyboard section settings',
 13: 'Keyboard section settings',
 14: 'Keyboard section settings',
 15: 'Keyboard section settings',
 16: 'Keyboard section settings',
 17: 'Keyboard section settings',
 18: 'Keyboard section settings',
 19: 'Keyboard section settings',
 20: 'Keyboard section settings',
 21: 'Keyboard section settings',
 22: 'Keyboard section settings',
 23: 'Keyboard section settings',
 24: 'Keyboard section settings',
 25: 'Keyboard section settings',
 26: 'Keyboard section settings',
 27: 'Keyboard section settings',
 28: 'Keyboard section settings',
 29: 'Keyboard section settings',
 30: 'Keyboard section settings',
 31: 'Keyboard section settings',
 32: 'Keyboard section settings',
 33: 'Keyboard section settings',
 34: 'Keyboard section settings',
 35: 'Keyboard section settings',
 36: 'Keyboard section settings',
 37: 'Keyboard section settings',
 38: 'Keyboard section settings',
 39: 'Keyboard section settings',
 40: 'Keyboard section settings',
 41: 'Keyboard section settings',
 42: 'Keyboard section settings',
 USER_SERVER_SETTINGS.ARCADE_AIM_1: 'Arcade aim setting',
 USER_SERVER_SETTINGS.ARCADE_AIM_2: 'Arcade aim setting',
 USER_SERVER_SETTINGS.ARCADE_AIM_3: 'Arcade aim setting',
 USER_SERVER_SETTINGS.SNIPER_AIM_1: 'Sniper aim setting',
 USER_SERVER_SETTINGS.SNIPER_AIM_2: 'Sniper aim setting',
 USER_SERVER_SETTINGS.SNIPER_AIM_3: 'Sniper aim setting',
 49: 'Enemy marker setting',
 50: 'Dead marker setting',
 51: 'Ally marker setting',
 52: 'GuiStartBehavior',
 53: '[Free]',
 USER_SERVER_SETTINGS.EULA_VERSION: 'EULAVersion',
 55: 'Gameplay settings',
 56: '[Free]',
 57: 'Users storage revision',
 58: 'Contacts',
 USER_SERVER_SETTINGS.GAME_EXTENDED: 'Game extended section settings',
 60: 'Fallout',
 61: 'Limited UI 1',
 62: 'Limited UI 2',
 USER_SERVER_SETTINGS.ARCADE_AIM_4: 'Arcade aim setting',
 USER_SERVER_SETTINGS.SNIPER_AIM_4: 'Sniper aim setting',
 USER_SERVER_SETTINGS.SPG_AIM: 'SPG aim setting',
 66: '[Free]',
 67: '[Free]',
 USER_SERVER_SETTINGS.DOG_TAGS: 'Dog tags',
 USER_SERVER_SETTINGS.BATTLE_COMM: 'Battle communication',
 70: 'Once only hints',
 71: 'Keyboard section settings',
 73: 'Carousel filter',
 74: 'Carousel filter',
 75: '[Free]',
 76: '[Free]',
 77: 'Unit filter',
 78: '[Free]',
 79: '[Free]',
 80: 'Ranked carousel filter',
 81: 'Ranked carousel filter',
 82: 'feedback damage indicator',
 83: 'feedback damage log',
 84: 'feedback battle events',
 85: 'feedback border map',
 86: 'ui storage, used for preserving first entry flags etc',
 87: 'Frontline carousel filter 1',
 88: 'Frontline carousel filter 2',
 USER_SERVER_SETTINGS.HIDE_MARKS_ON_GUN: 'Hide marks on gun',
 USER_SERVER_SETTINGS.BATTLE_MATTERS_QUESTS: 'battle matters quests show reward info',
 USER_SERVER_SETTINGS.QUESTS_PROGRESS: 'feedback quests progress',
 91: 'Loot box last viewed count',
 USER_SERVER_SETTINGS.SESSION_STATS: 'sessiong statistics settings',
 97: 'BattlePass carouse filter 1',
 98: 'Battle Pass Storage',
 99: 'Once only hints',
 100: 'Battle Royale carousel filter 1',
 101: 'Battle Royale carousel filter 2',
 USER_SERVER_SETTINGS.GAME_EXTENDED_2: 'Game extended section settings 2',
 103: 'Mapbox carousel filter 1',
 104: 'Mapbox carousel filter 2',
 105: 'New Year settings storage',
 USER_SERVER_SETTINGS.CONTOUR: 'Contour settings',
 107: 'Fun Random carousel filter 1',
 108: 'Fun Random carousel filter 2',
 USER_SERVER_SETTINGS.UI_STORAGE_2: 'ui storage 2, used for preserving first entry flags etc',
 110: 'Competitive7x7 carousel filter 1',
 111: 'Competitive7x7 carousel filter 2',
 USER_SERVER_SETTINGS.SENIORITY_AWARDS: 'seniority awards settings',
 USER_SERVER_SETTINGS.REFERRAL_PROGRAM: 'referral program settings',
 USER_SERVER_SETTINGS.ADVANCED_ACHIEVEMENTS_STORAGE: 'advanced achievements storage',
 116: 'Once only hints',
 118: 'Ranked carousel filter 3',
 119: 'Frontline carousel filter 3',
 120: 'Mapbox carousel filter 3',
 121: 'Competitive7x7 carousel filter 3',
 122: 'Fun Random carousel filter 3',
 123: 'Carousel filter 3',
 USER_SERVER_SETTINGS.PERSONAL_MISSION_3: 'prsonal mission 3 settings',
 125: 'Competitive7x7 Light carousel filter 1',
 126: 'Competitive7x7 Light carousel filter 2',
 127: 'Competitive7x7 Light carousel filter 3',
 128: 'Situational perks',
 USER_SERVER_SETTINGS.PERSONAL_MISSION_4: 'personal mission 4 settings'}

class WG_GAMES:
    TANKS = 'wot'
    WARPLANES = 'wowp'
    WARSHIPS = 'wows'
    GENERALS = 'wotg'
    BLITZ = 'wotb'
    WEB = 'web'
    MOB = 'mob'
    ALL = (TANKS,
     WARPLANES,
     WARSHIPS,
     GENERALS,
     BLITZ,
     WEB,
     MOB)


class TOKEN_TYPE:
    XMPPCS = 1
    WGNI = 2
    WOTG = 3
    WOTB = 4
    WGNI_JWT = 5
    SERVICE_NAMES = {XMPPCS: 'xmppcs',
     WGNI: 'wgni',
     WOTG: 'wotg',
     WOTB: 'wotb',
     WGNI_JWT: 'wgni'}
    COOLDOWNS = {XMPPCS: 'REQUEST_CHAT_TOKEN',
     WGNI: 'REQUEST_WEB_TOKEN',
     WOTG: 'REQUEST_TOKEN',
     WOTB: 'REQUEST_TOKEN',
     WGNI_JWT: 'REQUEST_TOKEN'}


AUTH_TOKEN_REQUEST_TIMEOUT = 35.0

class NC_MESSAGE_TYPE:
    INFO = 1
    GOLD = 2
    PREMIUM = 3
    BACKYARD = 4
    POLL = 5
    REFERRAL = 6
    DEFAULT = INFO
    RANGE = (INFO,
     GOLD,
     PREMIUM,
     BACKYARD,
     POLL,
     REFERRAL)


class NC_MESSAGE_PRIORITY:
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    DEFAULT = MEDIUM
    ORDER = (LOW, MEDIUM, HIGH)


class NC_CONTEXT_ITEM_TYPE:
    GOLD = 1
    INTEGRAL = 2
    FRACTIONAL = 3
    NICE_NUMBER = 4
    SHORT_TIME = 5
    LONG_TIME = 6
    SHORT_DATE = 7
    LONG_DATE = 8
    DATETIME = 9
    STRING = 10


class WIN_XP_FACTOR_MODE:
    DAILY = 0
    ALWAYS = 1


OBSERVER_VEH_INVENTORY_ID = -5000
OBSERVER_VEH_NAME = 'ussr:Observer'

class PREBATTLE_INVITE_STATUS:
    OK = 0
    WRONG_CLAN = 1
    LEGIONARIES_NOT_ALLOWED = 2


PREBATTLE_INVITE_STATUS_NAMES = {v:k for k, v in PREBATTLE_INVITE_STATUS.__dict__.items() if not k.startswith('_')}

class INVALID_CLIENT_STATS:
    OK = 0
    CLIENT_DEATH = 1
    CLIENT_FOCUS_LOST = 2
    CLIENT_STRAIGHT_INTO_BATTLE = 4
    CLIENT_GS_MAJOR_CHANGED = 8
    CLIENT_GS_MINOR_CHANGED = 16
    CLIENT_RESOLUTION_CHANGED = 32
    CLIENT_WM_CHANGED = 64
    CLIENT_DRR_SCALE_CHANGED = 128


class EQUIP_TMAN_CODE:
    OK = 0
    NO_VEHICLE = 1
    VEHICLE_LOCKED = 2
    NO_FREE_SLOT = 3


class CustomizationInvData(object):
    ITEMS = 1
    OUTFITS = 2
    NOVELTY_DATA = 3
    DRESSED = 4
    PROGRESSION = 5
    OUTFITS_POOL = 6
    SERIAL_NUMBERS = 7


class SkinInvData(object):
    ITEMS = 1
    OUTFITS = 2


class EVENT_CLIENT_DATA:
    ACTION = 1
    ACTION_REV = 2
    QUEST = 3
    QUEST_REV = 4
    INGAME_EVENTS = 7
    INGAME_EVENTS_REV = 8
    NOTIFICATIONS = 9
    NOTIFICATIONS_REV = 10
    PERSONAL_QUEST = 11
    PERSONAL_QUEST_REV = 12
    FALLOUT = 15
    FALLOUT_REV = 16
    SQUAD_BONUSES = 17
    SQUAD_BONUSES_REV = 18
    FEATURES_SWITCH = 19
    FEATURES_SWITCH_REV = 20
    ACTION_ENTITIES = 21
    ACTION_ENTITIES_REV = 22
    ANNOUNCED_ACTION_DATA = 23
    ANNOUNCED_ACTION_DATA_REV = 24
    DAILY_QUESTS = 25
    DAILY_QUESTS_REV = 26
    OFFER = 27
    OFFER_REV = 28
    WEEKLY_QUESTS = 29
    WEEKLY_QUESTS_REV = 30
    NUMBER_OF_ANNOUNCED_ACTIONS_STEPS = 1

    @staticmethod
    def REVISION(id):
        return id + 1


class FLAG_TYPES:
    BIG = 0
    MEDIUM = 1
    SMALL = 2
    RANGE = (BIG, MEDIUM, SMALL)


class FLAG_SPAWN_COOLDOWN:
    ABSORB = 10.0
    SOLO_ABSORB = 10.0
    DROP = 15.0


class FLAG_STATE:
    UNKNOWN = 0
    ON_SPAWN = 1
    ON_GROUND = 2
    ON_VEHICLE = 3
    ABSORBED = 4
    WAITING_FIRST_SPAWN = 5


class FLAG_ACTION:
    PICKED_UP_FROM_BASE = 0
    PICKED_UP_FROM_GROUND = 1
    CAPTURED = 2
    LOST = 3
    RANGE = (PICKED_UP_FROM_BASE,
     PICKED_UP_FROM_GROUND,
     CAPTURED,
     LOST)


FLAG_VOLUME_RADIUS = 10.0

class INVITATION_STATUS:
    ERROR = -1
    PENDING = 0
    ACCEPTED = 1
    DECLINED = 2
    REVOKED = 3
    CANCELED = 4
    POSTPONED = 5


class INVITATION_TYPE:
    SQUAD = PREBATTLE_TYPE.SQUAD
    EPIC = PREBATTLE_TYPE.EPIC
    EVENT = PREBATTLE_TYPE.EVENT
    BATTLE_ROYALE = PREBATTLE_TYPE.BATTLE_ROYALE
    MAPBOX = PREBATTLE_TYPE.MAPBOX
    RANGE = (SQUAD,
     EVENT,
     EPIC,
     BATTLE_ROYALE,
     MAPBOX)
    TYPES_WITH_EXTRA_DATA = ()
    INVITATION_TYPE_FROM_ARENA_BONUS_TYPE_MAPPING = {ARENA_BONUS_TYPE.REGULAR: SQUAD,
     ARENA_BONUS_TYPE.EPIC_RANDOM: SQUAD,
     ARENA_BONUS_TYPE.EPIC_BATTLE: EPIC,
     ARENA_BONUS_TYPE.EVENT_BATTLES: EVENT,
     ARENA_BONUS_TYPE.MAPBOX: MAPBOX,
     ARENA_BONUS_TYPE.RANDOM_NP2: SQUAD}

    @staticmethod
    def invitationTypeFromArenaBonusType(arenaBonusType):
        return INVITATION_TYPE.INVITATION_TYPE_FROM_ARENA_BONUS_TYPE_MAPPING.get(arenaBonusType)


class REPAIR_FLAGS:
    STOP_FIRE = 1
    HEAL_VEHICLE = 2
    HEAL_CREW = 4
    HEAL_DEVICES = 8
    REPLENISH_AMMO = 16
    REPLENISH_EQUIP = 32
    RELOAD_GUN = 64
    ALL = STOP_FIRE | HEAL_VEHICLE | HEAL_CREW | HEAL_DEVICES | REPLENISH_AMMO | REPLENISH_EQUIP | RELOAD_GUN


class REPAIR_POINT_STATE:
    READY = 0
    REPAIRING = 1
    COOLDOWN_VEH_INSIDE = 2
    COOLDOWN_VEH_OUTSIDE = 3
    DISABLED = 4
    FULL = 5


class REPAIR_POINT_ACTION:
    START_REPAIR = 0
    RESTART_REPAIR = 1
    CANCEL_REPAIR = 2
    COMPLETE_REPAIR = 3
    ENTER_WHILE_CD = 4
    LEAVE_WHILE_CD = 5
    BECOME_READY = 6
    BECOME_DISABLED = 7
    REPAIR_STEP = 8
    ENTER_WHILE_FULL = 9
    COOLDOWN = 10
    COOLDOWN_AFTER_COMPLETE = 11


class GLOBAL_MAP_DIVISION(object):
    MIDDLE = 0
    CHAMPION = 1
    ABSOLUTE = 2
    _ORDER = (MIDDLE, CHAMPION, ABSOLUTE)


GLOBAL_MAP_DIVISION_NAMES = {v:k for k, v in GLOBAL_MAP_DIVISION.__dict__.items() if not k.startswith('_')}

class RESOURCE_POINT_STATE:
    UNKNOWN = 0
    FREE = 1
    COOLDOWN = 2
    CAPTURED = 3
    CAPTURED_LOCKED = 4
    BLOCKED = 5


DEFAULT_EXTERNAL_UNIT_DIVISION = 10

class VEHICLE_PHYSICS_MODE:
    STANDARD = 0
    DETAILED = 1


class VEHICLE_MODE:
    DEFAULT = 0
    SIEGE = 1


VEHICLE_MODES = (VEHICLE_MODE.DEFAULT, VEHICLE_MODE.SIEGE)
VEHICLE_MODE_INDICES = dict(((value, index) for index, value in enumerate(VEHICLE_MODES)))

class VEHICLE_SIEGE_STATE:
    DISABLED = 0
    SWITCHING_ON = 1
    ENABLED = 2
    SWITCHING_OFF = 3
    PILLBOX_ENABLED = 4
    SWITCHING = {SWITCHING_ON, SWITCHING_OFF}
    PERSISTENT = {DISABLED, ENABLED, PILLBOX_ENABLED}
    DEFAULT_MODE = {DISABLED, SWITCHING_ON}
    SIEGE_MODE = {ENABLED, SWITCHING_OFF, PILLBOX_ENABLED}

    @classmethod
    def getMode(cls, siegeState):
        if siegeState in cls.DEFAULT_MODE:
            return VEHICLE_MODE.DEFAULT
        return VEHICLE_MODE.SIEGE if siegeState in cls.SIEGE_MODE else VEHICLE_MODE.DEFAULT

    @classmethod
    def isEnabled(cls, siegeState):
        return siegeState in (VEHICLE_SIEGE_STATE.ENABLED, VEHICLE_SIEGE_STATE.PILLBOX_ENABLED)

    @classmethod
    def toString(cls, siegeState):
        return {cls.DISABLED: 'disabled',
         cls.SWITCHING_ON: 'switching_on',
         cls.ENABLED: 'siege_enabled',
         cls.SWITCHING_OFF: 'switching_off',
         cls.PILLBOX_ENABLED: 'pillbox_enabled'}.get(siegeState, '')


class ROCKET_ACCELERATION_STATE:
    NOT_RUNNING = 0
    DEPLOYING = 1
    PREPARING = 2
    READY = 3
    ACTIVE = 4
    DISABLED = 5
    EMPTY = 6

    @classmethod
    def toString(cls, value):
        return {cls.NOT_RUNNING: 'not running',
         cls.DEPLOYING: 'deploying',
         cls.PREPARING: 'preparing',
         cls.READY: 'ready',
         cls.ACTIVE: 'active',
         cls.DISABLED: 'disabled',
         cls.EMPTY: 'empty'}.get(value)


class DUAL_ACCURACY_STATE:
    NONE = 0
    ACTIVE = 1
    NOT_ACTIVE = 2

    @classmethod
    def toString(cls, value):
        return {cls.ACTIVE: 'active',
         cls.NOT_ACTIVE: 'not active',
         cls.NONE: 'none'}.get(value)


class SIGHT_POINTER_STATE(enum.IntEnum):
    DISABLED = 0
    PREPARING = 1
    READY = 2
    ACTIVE = 3
    COOLDOWN = 4


class SIGHT_POINTER_COMMON_CONSTANTS(object):
    ANIMATION_DELAY = 3
    MIN_ACTIVE_DURATION = 1.5


class CONTENT_TYPE:
    DEFAULT = 0
    SD_TEXTURES = 1
    HD_TEXTURES = 2
    INCOMPLETE = 3
    TUTORIAL = 4
    SANDBOX = 5
    CEF = 6


class DEATH_ZONES:
    STATIC = 0
    SECTOR_BOMBING = 1
    SECTOR_AIRSTRIKE = 2
    SECTOR_AIRSUPPORT = 3


class FALLOUT_ARENA_TYPE:
    GAMEPLAY_NAMES = {'multiteam': ('fallout', 'fallout2', 'fallout3'),
     'classic': ('fallout4', 'fallout5', 'fallout6')}

    @staticmethod
    def fromGameplayName(gameplayName):
        for type, names in viewitems(FALLOUT_ARENA_TYPE.GAMEPLAY_NAMES):
            if gameplayName in names:
                return type

        return None


class RespawnState(object):
    VEHICLE_ALIVE = 0
    VEHICLE_DEAD = 1
    RESPAWNING = 2


class VISIBILITY:
    MAX_RADIUS = 445.0
    MIN_RADIUS = 50.0


VEHICLE_ATTRS_TO_SYNC = frozenset(['circularVisionRadius', 'gun/piercing', 'gun/shots/speed'])
VEHICLE_ATTRS_TO_SYNC_ALIASES = {'gun/piercing': 'gunPiercing',
 'gun/shots/speed': 'gunShotsSpeed'}

class OBSTACLE_KIND:
    CHUNK_DESTRUCTIBLE = 1
    ENTITY_DESTRUCTIBLE = 2
    SMOKE = 3
    STATIC_GAME_OBJECT = 4


class SHELL_TYPES(object):
    HOLLOW_CHARGE = 'HOLLOW_CHARGE'
    HIGH_EXPLOSIVE = 'HIGH_EXPLOSIVE'
    ARMOR_PIERCING = 'ARMOR_PIERCING'
    ARMOR_PIERCING_HE = 'ARMOR_PIERCING_HE'
    ARMOR_PIERCING_CR = 'ARMOR_PIERCING_CR'
    SMOKE = 'SMOKE'
    HIGH_EXPLOSIVE_MODERN = 'HIGH_EXPLOSIVE_MODERN'
    HIGH_EXPLOSIVE_LEGACY_STUN = 'HIGH_EXPLOSIVE_LEGACY_STUN'
    HIGH_EXPLOSIVE_LEGACY_NO_STUN = 'HIGH_EXPLOSIVE_LEGACY_NO_STUN'
    IMPROVED_POSTFIX = '_GOLD'


SHELL_TYPES_LIST = (SHELL_TYPES.HOLLOW_CHARGE,
 SHELL_TYPES.HIGH_EXPLOSIVE,
 SHELL_TYPES.ARMOR_PIERCING,
 SHELL_TYPES.ARMOR_PIERCING_HE,
 SHELL_TYPES.ARMOR_PIERCING_CR,
 SHELL_TYPES.SMOKE)
BATTLE_RESULT_WAITING_TIMEOUT = 0.1
SHELL_TYPES_INDICES = dict(((value, index) for index, value in enumerate(SHELL_TYPES_LIST)))

class SHELL_MECHANICS_TYPE:
    LEGACY = 'LEGACY'
    MODERN = 'MODERN'
    NON_PIERCING_DAMAGE = 'NON_PIERCING_DAMAGE'


BATTLE_LOG_SHELL_TYPES_MAP = (SHELL_TYPES.HOLLOW_CHARGE,
 SHELL_TYPES.ARMOR_PIERCING,
 SHELL_TYPES.ARMOR_PIERCING_HE,
 SHELL_TYPES.ARMOR_PIERCING_CR,
 SHELL_TYPES.SMOKE,
 SHELL_TYPES.HIGH_EXPLOSIVE_MODERN,
 SHELL_TYPES.HIGH_EXPLOSIVE_LEGACY_STUN,
 SHELL_TYPES.HIGH_EXPLOSIVE_LEGACY_NO_STUN)

class BATTLE_LOG_SHELL_TYPES(enum.IntEnum):
    HOLLOW_CHARGE = 0
    ARMOR_PIERCING = 1
    ARMOR_PIERCING_HE = 2
    ARMOR_PIERCING_CR = 3
    SMOKE = 4
    HE_MODERN = 5
    HE_LEGACY_STUN = 6
    HE_LEGACY_NO_STUN = 7

    @classmethod
    def getType(cls, shellDescr):
        if shellDescr.kind != SHELL_TYPES.HIGH_EXPLOSIVE:
            return cls[shellDescr.kind]
        if shellDescr.type.mechanics == SHELL_MECHANICS_TYPE.MODERN:
            return cls.HE_MODERN
        return cls.HE_LEGACY_STUN if shellDescr.hasStun else cls.HE_LEGACY_NO_STUN

    @classmethod
    def getIndex(cls, shellDescr):
        return int(cls.getType(shellDescr))

    @classmethod
    def getShellType(cls, shellDescr, withGold=True):
        shellType = BATTLE_LOG_SHELL_TYPES_MAP[cls.getIndex(shellDescr)]
        if withGold and shellDescr.isGold:
            shellType += SHELL_TYPES.IMPROVED_POSTFIX
        return shellType


class BATTLE_LOG_MECHANIC_SHOT(enum.IntEnum):
    NOT_DEFINED = 0
    SHELL_SWITCHER_NOT_CHARGED = 1
    SHELL_SWITCHER_CHARGED = 2
    BUSTLE_FEED_ACTIVE = 3


class HIT_INDIRECTION:
    DIRECT_HIT = 0
    HIT_BY_EXTERNAL_EXPLOSION = 1
    HIT_BY_RICOCHET = 2
    MISS = 3
    CEILING_HIT = 4


class VEHICLE_FRICTION_STATE(object):
    VFS_START = 1
    VFS_UPDATE = 2
    VFS_FINISHED = 3
    _ALL = (VFS_START, VFS_UPDATE, VFS_FINISHED)


def getArenaStartTime(arenaUniqueID):
    return arenaUniqueID & 4294967295L


def getTimeOnArena(arenaUniqueID):
    return int(timestamp() - getArenaStartTime(arenaUniqueID))


PIERCING_POWER_INTERPOLATION_DIST_FIRST = 50.0
PIERCING_POWER_INTERPOLATION_DIST_LAST = 500.0
DAMAGE_INTERPOLATION_DIST_FIRST = 50.0
DAMAGE_INTERPOLATION_DIST_LAST = 500.0
EPIC_RANDOM_GROUPS = 3
EPIC_RANDOM_GAMEPLAY_NAMES = ('ctf30x30', 'domination30x30')
EPIC_RANDOM_GAMEPLAY_IDS = tuple((ARENA_GAMEPLAY_IDS[name] for name in EPIC_RANDOM_GAMEPLAY_NAMES))
EPIC_RANDOM_GAMEPLAY_MASK = reduce(lambda a, b: a | b, lmap(lambda x: 1 << x, EPIC_RANDOM_GAMEPLAY_IDS))

class WGC_STATE:
    OFF = 0
    READY_TO_LOGIN = 1
    LOGIN_IN_PROGRESS = 2
    WAITING_TOKEN_1 = 3
    DISABLED = 4
    ERROR = 5
    LOGGEDIN = 6


class WGC_PUBLICATION:
    WGC_UNKNOWN = -1
    WGC_PC = 0
    WGC_360 = 1
    WGC_STEAM = 2
    NAMES = {WGC_UNKNOWN: 'Unknown',
     WGC_PC: 'PC',
     WGC_360: '360',
     WGC_STEAM: 'Steam'}


class DISTRIBUTION_PLATFORM(enum.Enum):
    WG = 'wg_platform'
    CHINA_360 = 'china_360'
    STEAM = 'steam'
    WIN_STORE = 'winstore'
    EPIC = 'epic'


WGC_PUBLICATION_TO_DISTRIBUTION_PLATFORM = {WGC_PUBLICATION.WGC_UNKNOWN: DISTRIBUTION_PLATFORM.WG,
 WGC_PUBLICATION.WGC_PC: DISTRIBUTION_PLATFORM.WG,
 WGC_PUBLICATION.WGC_360: DISTRIBUTION_PLATFORM.CHINA_360,
 WGC_PUBLICATION.WGC_STEAM: DISTRIBUTION_PLATFORM.STEAM}

class TARGET_LOST_FLAGS:
    INVALID = 1
    KILLED_BY_ME = 2
    KILLED_BY_OTHERS = 4
    UNREACHABLE = 8


GIFT_TANKMAN_TOKEN_NAME = 'WOTD-95479_gift_tankman'
GRACE_PERIOD_RESET_PERK = 'grace_period_reset_perk'
ENABLE_FREE_PREMIUM_CREW = False
GAMEPLAY_NAMES_WITH_DISABLED_QUESTS = ('bootcamp',)

class BASE_TYPE:
    TEAM_BASE = 1
    SECTOR_BASE = 2


class SECTOR_STATE:
    CLOSED = 0
    OPEN = 1
    TRANSITION = 2
    CAPTURED = 3
    BOMBING = 4


class SECTOR_BASE_ACTION:
    ENTER = 0
    ENTER_WHILE_CD = 1
    COOLDOWN = 2
    LEAVE = 3
    LEAVE_WHILE_CD = 4
    RESUME = 5
    CAPTURED = 6


class PLAYER_RANK:
    NO_RANK = 0
    PRIVATE = 1
    SERGEANT = 2
    LIEUTENANT = 3
    CAPTAIN = 4
    MAJOR = 5
    GENERAL = 6
    DEFAULT_RANK = NO_RANK
    MAX_RANK = GENERAL
    NAMES = {NO_RANK: 'norank',
     PRIVATE: 'private',
     SERGEANT: 'sergeant',
     LIEUTENANT: 'lieutenant',
     CAPTAIN: 'captain',
     MAJOR: 'major',
     GENERAL: 'general'}
    RANK_BY_NAME = {d:k for k, d in NAMES.items()}

    @staticmethod
    def getPlayerRankByName(name):
        return PLAYER_RANK.RANK_BY_NAME[name]


class CHAT_COMMAND_FLAGS:
    EPIC_BATTLE_COMMANDS = 1
    NAMES = {EPIC_BATTLE_COMMANDS: 'EPIC_BATTLE_COMMANDS'}
    FLAG_BY_NAME = {d:k for k, d in NAMES.items()}


class RM_STATE:
    NOT_RECOVERING = 0
    RECOVERING = 1
    TEMPORARILY_BLOCKED_FROM_RECOVERING = 2
    PERMANENTLY_BLOCKED_FROM_RECOVERING = 3
    RECOVERING_RESPAWNING = 4
    TEMPORARILY_BLOCKED_RECOVER_TRY = 5
    NAMES = {NOT_RECOVERING: 'NOT_RECOVERING',
     RECOVERING: 'RECOVERING',
     TEMPORARILY_BLOCKED_FROM_RECOVERING: 'TEMPORARILY_BLOCKED_FROM_RECOVERING',
     PERMANENTLY_BLOCKED_FROM_RECOVERING: 'PERMANENTLY_BLOCKED_FROM_RECOVERING',
     RECOVERING_RESPAWNING: 'RECOVERING_RESPAWNING',
     TEMPORARILY_BLOCKED_RECOVER_TRY: 'TEMPORARILY_BLOCKED_RECOVER_TRY'}


class RM_TEMPORARY_BLOCKING_REASON:
    HAS_SHOT = 0
    HAS_RECEIVED_DAMAGE = 1
    NAMES = {HAS_SHOT: 'HAS_SHOT',
     HAS_RECEIVED_DAMAGE: 'HAS_RECEIVED_DAMAGE'}


class QUEST_PROGRESS_STATE:
    NOT_STARTED = 1
    IN_PROGRESS = 2
    FAILED = 3
    PRELIMINARY_FAILED = 4
    COMPLETED = 5
    PRELIMINARY_COMPLETED = 6
    COMPLETED_STATES = (COMPLETED, PRELIMINARY_COMPLETED)
    FINISHED_STATES = (FAILED,
     PRELIMINARY_FAILED,
     COMPLETED,
     PRELIMINARY_COMPLETED)


class QUEST_TYPE_OPERATION_FOR_KAFKA:
    START = 1
    STOP = 2
    COMPLETED = 3
    FAILED = 4
    START_PAUSE = 5
    STOP_PAUSE = 6
    RESET = 7
    COMPLETED_AFTER_REBALANCE = 8


class BRANCH_TYPE_OPERATION_FOR_KAFKA:
    ACTIVATE = 1
    DEACTIVATE = 2


class BotNamingType(object):
    CREW_MEMBER = 1
    VEHICLE_MODEL = 2
    CUSTOM = 3
    MASTER = 4
    DEFAULT = CREW_MEMBER
    CONFIG_TYPE = ('BotNamingTypeEnumType', 'py::BotNamingTypeEnum')
    _parseDict = {'crew': CREW_MEMBER,
     'vehicle': VEHICLE_MODEL,
     'custom': CUSTOM,
     'master': MASTER,
     'default': DEFAULT}
    _descriptions = {}

    @classmethod
    def parse(cls, typeString):
        return cls._parseDict[typeString] if typeString in cls._parseDict else None


BotNamingConfig = namedtuple('BotNamingConfig', ('prefix', 'argTypes', 'argSeparator'))

class LocalizableBotName(object):
    CONFIGS = {BotNamingType.CREW_MEMBER: BotNamingConfig('BotCrew_', (int, int, int), '_'),
     BotNamingType.VEHICLE_MODEL: BotNamingConfig('BotVeh_', (int, int, int), '_'),
     BotNamingType.CUSTOM: BotNamingConfig('BotLoc_', (int, str), ' '),
     BotNamingType.MASTER: BotNamingConfig('BotMas_', (int,
                            str,
                            str,
                            int), ' ')}

    @staticmethod
    def create(namingType, *args):
        cfg = LocalizableBotName.CONFIGS[namingType]
        return cfg.prefix + cfg.argSeparator.join(map(str, args))

    @staticmethod
    def parse(name):
        if name:
            for namingType, cfg in viewitems(LocalizableBotName.CONFIGS):
                if name.startswith(cfg.prefix):
                    argsStr = name[len(cfg.prefix):]
                    if namingType == BotNamingType.MASTER:
                        botIndex, localizableStringKey, masterNameAndID = argsStr.split(cfg.argSeparator, 2)
                        masterName, id_ = masterNameAndID.rsplit(cfg.argSeparator, len(cfg.argTypes) - 3)
                        argTokens = (botIndex,
                         localizableStringKey,
                         masterName,
                         id_)
                    else:
                        argTokens = argsStr.split(cfg.argSeparator) if cfg.argSeparator else [argsStr]
                    args = tuple((t(v) for t, v in zip(cfg.argTypes, argTokens)))
                    return (namingType, args)

        return (None, None)


class LOOT_TYPE(object):
    NONE = 0
    BASIC = 1
    ADVANCED = 2
    AIRDROP = 3
    CORPSE = 4


class AirdropType(object):
    LOOT = 1
    BOT = 2
    BOT_CLING = 3


class LootAction(object):
    PICKUP_STARTED = 0
    PICKUP_FAILED = 1
    PICKUP_SUCCEEDED = 2


class BattleRoyaleMode(object):
    SOLO = 'solo'
    SQUAD = 'squad'
    ALL = (SOLO, SQUAD)


class CLIENT_COMMAND_SOURCES:
    UNDEFINED = 0
    RENTED_STYLE_RADIAL_MENU = 1
    RANGE = (UNDEFINED, RENTED_STYLE_RADIAL_MENU)


EMPTY_GEOMETRY_ID = 0
ROLE_LEVELS = lrange(6, MAX_VEHICLE_LEVEL + 1)

class ROLE_TYPE:
    NOT_DEFINED = 0
    SPG = 1
    HT_ASSAULT = 2
    HT_BREAK = 3
    HT_UNIVERSAL = 4
    HT_SUPPORT = 5
    MT_ASSAULT = 6
    MT_SUPPORT = 7
    MT_UNIVERSAL = 8
    MT_SNIPER = 9
    ATSPG_ASSAULT = 10
    ATSPG_UNIVERSAL = 11
    ATSPG_SNIPER = 12
    ATSPG_SUPPORT = 13
    LT_UNIVERSAL = 14
    LT_SCOUT = 16
    LT_SUPPORT = 17


ROLE_LABEL_TO_TYPE = {'NotDefined': ROLE_TYPE.NOT_DEFINED,
 'role_SPG': ROLE_TYPE.SPG,
 'role_HT_assault': ROLE_TYPE.HT_ASSAULT,
 'role_HT_break': ROLE_TYPE.HT_BREAK,
 'role_HT_universal': ROLE_TYPE.HT_UNIVERSAL,
 'role_HT_support': ROLE_TYPE.HT_SUPPORT,
 'role_MT_assault': ROLE_TYPE.MT_ASSAULT,
 'role_MT_universal': ROLE_TYPE.MT_UNIVERSAL,
 'role_MT_sniper': ROLE_TYPE.MT_SNIPER,
 'role_MT_support': ROLE_TYPE.MT_SUPPORT,
 'role_ATSPG_assault': ROLE_TYPE.ATSPG_ASSAULT,
 'role_ATSPG_universal': ROLE_TYPE.ATSPG_UNIVERSAL,
 'role_ATSPG_sniper': ROLE_TYPE.ATSPG_SNIPER,
 'role_ATSPG_support': ROLE_TYPE.ATSPG_SUPPORT,
 'role_LT_universal': ROLE_TYPE.LT_UNIVERSAL,
 'role_LT_scout': ROLE_TYPE.LT_SCOUT,
 'role_LT_support': ROLE_TYPE.LT_SUPPORT}
ROLE_TYPE_TO_LABEL = dict(((index, label) for label, index in ROLE_LABEL_TO_TYPE.items()))

class COMMON_ROLE:
    ASSAULT = 'Assault'
    SNIPER = 'Sniper'
    SUPPORT = 'Support'
    ALL_ORDER = (ASSAULT, SNIPER, SUPPORT)
    ALL = frozenset(ALL_ORDER)


COMMON_ROLE_TO_ROLE_TYPE = {COMMON_ROLE.ASSAULT: frozenset((ROLE_TYPE.HT_ASSAULT,
                       ROLE_TYPE.HT_BREAK,
                       ROLE_TYPE.HT_UNIVERSAL,
                       ROLE_TYPE.MT_ASSAULT,
                       ROLE_TYPE.MT_UNIVERSAL,
                       ROLE_TYPE.ATSPG_ASSAULT,
                       ROLE_TYPE.ATSPG_UNIVERSAL)),
 COMMON_ROLE.SNIPER: frozenset((ROLE_TYPE.HT_SUPPORT,
                      ROLE_TYPE.MT_SUPPORT,
                      ROLE_TYPE.MT_SNIPER,
                      ROLE_TYPE.ATSPG_SNIPER,
                      ROLE_TYPE.ATSPG_SUPPORT)),
 COMMON_ROLE.SUPPORT: frozenset((ROLE_TYPE.LT_UNIVERSAL,
                       ROLE_TYPE.LT_SCOUT,
                       ROLE_TYPE.LT_SUPPORT,
                       ROLE_TYPE.SPG))}
ROLE_TYPE_TO_COMMON_ROLE = {role:common_role for common_role, roles in COMMON_ROLE_TO_ROLE_TYPE.items() for role in roles}

class ACTION_TYPE:
    BLOCK_AND_TAKE_DAMAGE = 1
    DO_NEAR_DAMAGE = 2
    DO_OWN_DAMAGE = 3
    BLOCK_DAMAGE = 4
    SEARCH_ENEMY = 5
    DO_FAR_DAMAGE = 6
    FRAG_ASSIST = 7
    DO_STUN = 8
    DO_SPG_DAMAGE = 9
    DO_NEAR_DAMAGE_SQ = 10
    DO_GROUP_STUN = 11
    DO_INVIS_ASSIST = 12
    DO_RADIO_ASSIST = 13
    DO_TRACK_ASSIST = 14
    DO_CRIT = 15
    DO_KILL = 16
    BASE_CAPTURE_POINTS = 17
    BASE_CAPTURE_DROPPED = 18
    DO_ARTILLERY_EQ = 19
    DO_HEAL_ALLY = 20
    DO_CAPTURE_ENTITY = 21
    DO_VISIBLE_ALL_ENEMIES = 22
    DO_INSPIRE_ASSIST = 23


ACTION_LABEL_TO_TYPE = {'blockAndTakeDamage': ACTION_TYPE.BLOCK_AND_TAKE_DAMAGE,
 'doNearDamage': ACTION_TYPE.DO_NEAR_DAMAGE,
 'doOwnDamage': ACTION_TYPE.DO_OWN_DAMAGE,
 'blockDamage': ACTION_TYPE.BLOCK_DAMAGE,
 'searchEnemy': ACTION_TYPE.SEARCH_ENEMY,
 'doFarDamage': ACTION_TYPE.DO_FAR_DAMAGE,
 'fragAssist': ACTION_TYPE.FRAG_ASSIST,
 'doStun': ACTION_TYPE.DO_STUN,
 'doSpgDamage': ACTION_TYPE.DO_SPG_DAMAGE,
 'doNearDamageSq': ACTION_TYPE.DO_NEAR_DAMAGE_SQ,
 'doGroupStun': ACTION_TYPE.DO_GROUP_STUN,
 'doInvisAssist': ACTION_TYPE.DO_INVIS_ASSIST,
 'doTrackAssist': ACTION_TYPE.DO_TRACK_ASSIST,
 'doRadioAssist': ACTION_TYPE.DO_RADIO_ASSIST,
 'doCrit': ACTION_TYPE.DO_CRIT,
 'doKill': ACTION_TYPE.DO_KILL,
 'baseCapturePoints': ACTION_TYPE.BASE_CAPTURE_POINTS,
 'baseCaptureDropped': ACTION_TYPE.BASE_CAPTURE_DROPPED,
 'doArtilleryEq': ACTION_TYPE.DO_ARTILLERY_EQ,
 'doHealAlly': ACTION_TYPE.DO_HEAL_ALLY,
 'doCaptureEntity': ACTION_TYPE.DO_CAPTURE_ENTITY,
 'doVisibleAllEnemies': ACTION_TYPE.DO_VISIBLE_ALL_ENEMIES,
 'doInspireAssist': ACTION_TYPE.DO_INSPIRE_ASSIST}
ACTION_TYPE_TO_LABEL = dict(((index, label) for label, index in ACTION_LABEL_TO_TYPE.items()))
ROLES_COLLAPSE = 'rolesSectionCollapsed'

class ASSIST_TYPES(object):
    TRACK = 0
    RADIO = 1
    STUN = 2
    SMOKE = 3
    INSPIRE = 4


class DUAL_GUN:

    class ACTIVE_GUN:
        LEFT = 0
        RIGHT = 1

    class GUN_STATE:
        EMPTY = 0
        RELOADING = 1
        READY = 2

    class RELOAD_ORDER:
        FIRST = 0
        SECOND = 1

    class COOLDOWNS:
        LEFT = 0
        RIGHT = 1
        SWITCH = 2
        DEBUFF = 3
        COUNT = 4


UNKNOWN_VEHICLE_ID = 0
UNKNOWN_RESPAWN_ID = -1
UNKNOWN_GUN_INDEX = -1
DEFAULT_GUN_INDEX = 0
DUPLET_GUN_INDEXES = [DUAL_GUN.ACTIVE_GUN.LEFT, DUAL_GUN.ACTIVE_GUN.RIGHT]
DUPLET_GUN_INDEXES_TUPLE = tuple(DUPLET_GUN_INDEXES)
UNKNOWN_GUN_INSTALLATION_INDEX = -1
DEFAULT_GUN_INSTALLATION_INDEX = 0

class MarathonConfig(object):
    EMPTY_PATH = ''
    URL = 'marathonUrl'
    REWARD_VEHICLE_URL = 'rewardVehicleUrl'
    REWARD_VEHICLE_URL_IGB = 'rewardVehicleUrlIgb'
    REWARD_STYLE_URL_IGB = 'rewardStyleUrlIgb'
    FINISH_SALE_TIME = 'finishSaleTime'


class ClansConfig(object):
    SECTION_NAME = 'clans_config'
    NOTIFICATION_ENABLED = 'isClanNotificationEnabled'
    QUEST_URL = 'clanQuestUrl'
    CRAFT_MACHINE_URL = 'craftMachineUrl'
    STRONGHOLD_EVENT_URL = 'strongholdEventUrl'
    NOTIFICATION_START_TIME = 'notificationStartTime'
    ON_ENTER_CLAN_BONUS = 'onEnterClanBonus'
    STRONGHOLD_EVENT_ENABLED = 'strongholdEventEnabled'
    STRONGHOLD_EVENT_BATTLE_MODE = 'strongholdEventBattleMode'
    CLAN_SUPPLY_ENABLED = 'clanSupplyEnabled'


class EnhancementsConfig(object):
    SECTION_NAME = 'enhancements_config'
    ENABLED = 'enabled'


SECONDS_IN_DAY = 86400

class BattleUserActions(object):
    ADD_FRIEND = 1
    REMOVE_FRIEND = 2
    ADD_IGNORED = 4
    REMOVE_IGNORED = 8


class DailyQuestsDecorations(object):
    WIN = 'win'
    DEAL_DAMAGE = 'hurt_vehicles'
    GET_EXPERIENCE = 'experience'
    DESTROY_TANK = 'kill_vehicles'
    DAMAGE_TANK = 'damage'
    FINISH_TOP1 = 'top1'
    FINISH_TOP3 = 'top3'
    FINISH_TOP5 = 'top5'
    FINISH_TOP7 = 'top7'
    DAMAGE_A_MODULE = 'module_crit'
    SPOT = 'discover'
    BATTLES = 'battles'
    ALL = (WIN,
     DEAL_DAMAGE,
     GET_EXPERIENCE,
     DESTROY_TANK,
     DAMAGE_TANK,
     FINISH_TOP1,
     FINISH_TOP3,
     FINISH_TOP5,
     FINISH_TOP7,
     DAMAGE_A_MODULE,
     SPOT,
     BATTLES)


class DailyQuestsLevels(object):
    NONE = ''
    EASY = 'easy'
    MEDIUM = 'medium'
    HARD = 'hard'
    BONUS = 'bonus'
    EPIC = 'epic'
    ALL = (EASY,
     MEDIUM,
     HARD,
     BONUS,
     EPIC)
    DAILY = (EASY,
     MEDIUM,
     HARD,
     BONUS)
    DAILY_SIMPLE = (EASY, MEDIUM, HARD)


DailyQuestDecorationMap = {1: DailyQuestsDecorations.WIN,
 2: DailyQuestsDecorations.DEAL_DAMAGE,
 3: DailyQuestsDecorations.GET_EXPERIENCE,
 4: DailyQuestsDecorations.DESTROY_TANK,
 5: DailyQuestsDecorations.DAMAGE_TANK,
 6: DailyQuestsDecorations.FINISH_TOP1,
 7: DailyQuestsDecorations.FINISH_TOP3,
 8: DailyQuestsDecorations.FINISH_TOP5,
 9: DailyQuestsDecorations.FINISH_TOP7,
 10: DailyQuestsDecorations.DAMAGE_A_MODULE,
 11: DailyQuestsDecorations.SPOT,
 12: DailyQuestsDecorations.BATTLES}

class DailyQuestsTokensPrefixes(object):
    QUEST_TOKEN = 'dq:'
    QUEST_TICKET = 'dqt:'


class OVERRIDDEN_BADGE(object):
    NONE = 0
    ENHANCEMENTS_LEVEL_1 = 1


DEFAULT_VECTOR_3 = (0.0, 0.0, 0.0)

class BonusTypes(object):
    SKILL = 'skill'
    ROLE = 'role'
    EXTRA = 'extra'
    PERK = 'perk'
    OPTIONAL_DEVICE = 'optionalDevice'
    EQUIPMENT = 'equipment'
    BATTLE_BOOSTER = 'battleBooster'
    PAIR_MODIFICATION = 'postProgressionPairModifications'
    BASE_MODIFICATION = 'postProgressionBaseModifications'
    POSSIBLE = (SKILL,
     ROLE,
     EXTRA,
     PERK)


class TTC_TOOLTIP_SECTIONS(object):
    EQUIPMENT = 'equipment'
    SKILLS = 'skills'
    CREW_MASTERY = 'crew_mastery'
    ALL = (EQUIPMENT, SKILLS, CREW_MASTERY)


class GF_RES_PROTOCOL(object):
    IMG = 'img://'
    CAMO = 'camo://'
    PNUM = 'pnum://'
    SWF = 'swf://'
    CACHED_IMG = 'imgc://'


class CollisionFlags(object):
    TRIANGLE_NOT_IN_BSP = 255
    TRIANGLE_CAMERANOCOLLIDE = 1
    TRIANGLE_TRANSPARENT = 2
    TRIANGLE_BLENDED = 4
    TRIANGLE_TERRAIN = 8
    TRIANGLE_NOCOLLIDE = 16
    TRIANGLE_DOUBLESIDED = 32
    TRIANGLE_WATER = 64
    TRIANGLE_PROJECTILENOCOLLIDE = 128
    TRIANGLE_COLLISIONFLAG_MASK = 255
    TRIANGLE_MATERIALKIND_MASK = 65280
    TRIANGLE_MATERIALKIND_SHIFT = 8


class UpgradeProhibitionReason(object):
    UNDEFINED = 0
    COMBATING = 1
    DROWNING = 2
    OVERTURNED = 3
    SETTLING = 4
    NOT_DROWN = 5


class AreaTriggerActionType(enum.IntEnum):
    ENTER = 0
    LEAVE = 1


class EPlatoonButtonState(enum.Enum):
    SEARCHING_STATE = 'SEARCHING'
    IN_PLATOON_STATE = 'IN_PLATOON'
    CREATE_STATE = 'CREATE'


class HighExplosiveImpact(object):
    BLAST_WAVE = 'blastWave'
    SHELL_FRAGMENTS = 'shellFragments'
    ARMOR_SPALLS = 'armorSpalls'
    ALL = (BLAST_WAVE, SHELL_FRAGMENTS, ARMOR_SPALLS)


class DamageAbsorptionTypes(object):
    FRAGMENTS = 0
    BLAST = 1
    SPALLS = 2


DamageAbsorptionLabelToType = {'FRAGMENTS': DamageAbsorptionTypes.FRAGMENTS,
 'BLAST': DamageAbsorptionTypes.BLAST,
 'SPALLS': DamageAbsorptionTypes.SPALLS}
DamageAbsorptionTypeToLabel = dict(((type, label) for label, type in DamageAbsorptionLabelToType.items()))
EQUIPMENT_COOLDOWN_MOD_SUFFIX = 'CooldownMod'
CHANCE_TO_HIT_SUFFIX_FACTOR = 'ChanceToHitDeviceMod'

class AbilitySystemScopeNames(object):
    DETACHMENT = 'detachment'
    CREW = 'crew'


class PerkData(namedtuple('PerkData', ['level', 'args'])):
    pass


class CrewContextArgs(namedtuple('CrewContextArgs', ['skillData'])):
    pass


class SkillProcessorArgs(object):
    __slots__ = ('level', 'levelIncrease', 'skillsEfficiency', 'isActive', 'isFire', 'skillConfig', 'hasActiveTankmanForBooster', 'tankmenSkillConfig', 'isBoostedSkill')

    def __init__(self, level, levelIncrease, skillsEfficiency, isActive, isFire, skillConfig, hasActiveTankmanForBooster, isBoostedSkill=False):
        self.level = level
        self.levelIncrease = levelIncrease
        self.skillsEfficiency = skillsEfficiency
        self.isActive = isActive
        self.isFire = isFire
        self.skillConfig = skillConfig
        self.tankmenSkillConfig = self.skillConfig
        self.hasActiveTankmanForBooster = hasActiveTankmanForBooster
        self.isBoostedSkill = isBoostedSkill

    def isSkillActive(self):
        return self.isActive and not self.isFire and self._isZeroLevelActive()

    def isBoosterApplicable(self):
        return (self.isActive or self.hasActiveTankmanForBooster) and not self.isFire

    def _isZeroLevelActive(self):
        return self.level or self.isBoostedSkill


class GroupSkillProcessorArgs(object):
    __slots__ = ('factor', 'baseAvgLevel', 'skillEfficiency')

    def __init__(self, factor, baseAvgLevel, skillEfficiency=1.0):
        self.factor = factor
        self.baseAvgLevel = baseAvgLevel
        self.skillEfficiency = skillEfficiency


class ReloadRestriction(object):
    CYCLE_RELOAD = 1.0
    OTHER_RELOAD = 2.5
    NON_CYCLIC_TAGS = frozenset(('clip', 'autoreload', 'autoShoot', 'twinGun', 'dualGun'))

    @classmethod
    def getBy(cls, vehTypeDescr):
        return cls.CYCLE_RELOAD if vehTypeDescr.gun.tags.isdisjoint(cls.NON_CYCLIC_TAGS) else cls.OTHER_RELOAD


class MapsTrainingParameters(enum.IntEnum):
    MAPS = 0
    VEHICLES = 1
    VISUAL_SCRIPT = 2
    SCENARIOS = 3
    MAP_SCENARIOS = 4
    MATCHMAKER = 5
    BOTS = 6
    MAP_REWARDS = 7


MAPS_REWARDS_INDEX = {'scenarioComplete': 0,
 'mapComplete': 1}

class EquipSideEffect(enum.IntEnum):
    AMMO_AUTO_LOADED = 1
    AMMO_AUTO_LOAD_FAILED = 2


class TrackBreakMode(enum.IntEnum):
    STOP = 0
    SLOW = 1


class VehicleSide(enum.IntEnum):
    FRONT = 0
    BACK = 1
    LEFT = 2
    RIGHT = 3


class SwitchState(enum.Enum):
    ENABLED = 'enabled'
    DISABLED = 'disabled'
    INACTIVE = 'inactive'


class DeviceRepairMode(enum.IntEnum):
    NORMAL = 0
    SLOWED = 1
    SUSPENDED = 2


class LoadoutParams(object):
    groupId = 'groupId'
    sectionName = 'sectionName'
    slotIndex = 'slotIndex'


BATTLE_MODE_VEHICLE_TAGS = {'regular_battles',
 'event_battles',
 'fallout',
 'epic_battles',
 'bob',
 'battle_royale',
 'clanWarsBattles',
 'fun_random',
 'comp7',
 'comp7_light'}
BATTLE_MODE_VEH_TAGS_EXCEPT_REGULAR = BATTLE_MODE_VEHICLE_TAGS - {'regular_battles'}
BATTLE_MODE_VEH_TAGS_EXCEPT_EVENT = BATTLE_MODE_VEHICLE_TAGS - {'event_battles'}
BATTLE_MODE_VEH_TAGS_EXCEPT_EPIC = BATTLE_MODE_VEHICLE_TAGS - {'epic_battles'}
BATTLE_MODE_VEH_TAGS_EXCEPT_CLAN = BATTLE_MODE_VEHICLE_TAGS - {'clanWarsBattles'}

@enum.unique
class EventPhase(enum.Enum):
    NOT_STARTED = 0
    IN_PROGRESS = 1
    FINISHED = 2


class ACCOUNT_KICK_REASONS(object):
    UNAVAILABLE_PERIPHERY = -4
    VERSION_MISMATCH = -3
    NO_CONNECTION = -2
    UNKNOWN = 0
    LOGIN_TO_OTHER_GAME = 1
    SESSION_TRACKER_KICK = 2
    CLIENT_INACTIVE = 4
    SYSTEM_FAILURE = 5
    SERVER_SHUT_DOWN = 7
    BAN = 8
    STEAM_LOGIN_NOT_ALLOWED = 9
    DOSSIERS_UNAVAILABLE = 10
    PRIVATE_CHANNEL_NAME_PROTECTION = 11
    PRIVATE_CHANNEL_IS_DISABLED = 12
    ACCOUNT_WAS_RESTORED = 13
    SPAM_PROTECTION_PDATA = 14
    SPAM_PROTECTION_SHOP = 15
    SPAM_PROTECTION_DOSSIER = 16
    CURFEW_BAN = 17
    DEMO_ACCOUNT_BOOTCAMP_FAILURE = 18
    BAN_RANGE = (BAN, CURFEW_BAN)


class BATTLE_MODE_LOCK_MASKS(object):
    _COMMON_FIRST_BIT = 0
    _CLAN_RENTED_VEHICLE_FIRST_BIT = 4
    _COMMON = 15 << _COMMON_FIRST_BIT
    _CLAN_RENTED_VEHICLE = 15 << _CLAN_RENTED_VEHICLE_FIRST_BIT

    @staticmethod
    def getCommonVehLockMode(vehLockMode):
        return (vehLockMode & BATTLE_MODE_LOCK_MASKS._COMMON) >> BATTLE_MODE_LOCK_MASKS._COMMON_FIRST_BIT

    @staticmethod
    def getClanRentedVehLockMode(vehLockMode):
        return (vehLockMode & BATTLE_MODE_LOCK_MASKS._CLAN_RENTED_VEHICLE) >> BATTLE_MODE_LOCK_MASKS._CLAN_RENTED_VEHICLE_FIRST_BIT

    @staticmethod
    def makeCompactVehLockMode(commonVehLockMode, clanRentedVehLockMode):
        return commonVehLockMode << BATTLE_MODE_LOCK_MASKS._COMMON_FIRST_BIT & BATTLE_MODE_LOCK_MASKS._COMMON | clanRentedVehLockMode << BATTLE_MODE_LOCK_MASKS._CLAN_RENTED_VEHICLE_FIRST_BIT & BATTLE_MODE_LOCK_MASKS._CLAN_RENTED_VEHICLE

    @staticmethod
    def getUnpackedVehLockMode(vehLockMode, vehType):
        return BATTLE_MODE_LOCK_MASKS.getClanRentedVehLockMode(vehLockMode) if 'clanWarsBattles' in vehType.tags else BATTLE_MODE_LOCK_MASKS.getCommonVehLockMode(vehLockMode)


class POSTMORTEM_MODIFIERS(object):
    ENABLED_IF_NO_ALLY = 'enabledIfNoAlly'
    DISABLE_TANK_TARGET_FOLLOW = 'disableTankFollow'
    DISABLE_TANK_CYCLE = 'disableTankCycle'
    FORCED_IF_NO_LIVES = 'forcedIfNoLives'
    POSTMORTEM = {DISABLE_TANK_TARGET_FOLLOW, DISABLE_TANK_CYCLE}
    KILLCAM = {ENABLED_IF_NO_ALLY}
    DEATHFREECAM = {FORCED_IF_NO_LIVES}
    ALL = {ENABLED_IF_NO_ALLY,
     DISABLE_TANK_TARGET_FOLLOW,
     DISABLE_TANK_CYCLE,
     FORCED_IF_NO_LIVES}


DEFAULT_POSTMORTEM_SETTINGS = {'deathfreecam': False,
 'killcam': False,
 'lookAtKiller': False}

class KILL_CAM_STATUS_CODE(enum.IntEnum):
    SUCCESS = 0
    NO_SHOT = 1
    INCORRECT_SERVER_DATA = 2
    ALLY_SHOT = 3
    FOW_NOT_SUPPORTED = 4


class KillCamVehicleRole(enum.IntEnum):
    ATTACKER = 0
    VICTIM = 1


class IMPACT_TYPES:
    PENETRATION = 0
    LEGACY_HE = 1
    MODERN_HE = 2
    NON_PENETRATION_DAMAGE = 3


QUESTS_SUPPORTED_EXCLUDE_TAGS = {'collectorVehicle',
 'special',
 'secret',
 'testTank',
 'premium',
 'event_battles'}
VEHICLE_HEALTH_DECIMALS = 1

class VehicleDirection(object):
    FORWARD = Vector3(0.0, 0.0, 1.0)
    SIDE = Vector3(1.0, 0.0, 0.0)
    UP = Vector3(0.0, 1.0, 0.0)


class Progress(object):
    DEFAULT = 0
    START = 1
    STOP = 2
    FAILED = 3
    SUCCEED = 4


class EQUIPMENT_ERROR_STATES(object):
    CAN_BE_ACTIVATED = 0
    CANNOT_BE_ACTIVATED = 1
    VEHICLE_IS_NOT_DAMAGED = 2
    NO_DAMAGED_ENEMY_VEHICLES = 4
    ALREADY_ACTIVATED = 8
    NOT_SUITABLE_LOADING_STATE = 16
    GUN_TEMPERATURE_LOW = 32
    ALL = (CAN_BE_ACTIVATED,
     CANNOT_BE_ACTIVATED,
     VEHICLE_IS_NOT_DAMAGED,
     NO_DAMAGED_ENEMY_VEHICLES,
     ALREADY_ACTIVATED,
     NOT_SUITABLE_LOADING_STATE,
     GUN_TEMPERATURE_LOW)


class BuffDisplayedState(enum.IntEnum):
    EMPTY = 0
    AOE_INSPIRE = 1
    AOE_HEAL = 2
    RISKY_ATTACK_BUFF = 3
    RISKY_ATTACK_HEAL = 4
    BERSERK = 5
    SNIPER = 6
    HUNTER = 7
    FAST_RECHARGE = 8
    ALLY_SUPPORT = 9
    JUGGERNAUT = 10
    SURE_SHOT = 11
    CONCENTRATION = 12
    MARCH = 13
    AGGRESSIVE_DETECTION = 14


class EntityCaptured(object):
    POI_CAPTURABLE = 'poiCapturable'


class VehicleSelectionPlayerStatus(object):
    NOT_CONFIRMED = 0
    CONFIRMED = 1


INVALID_TIMESTAMP = -1
DEFAULT_HANGAR_SCENE = 'DEFAULT'
BATTLE_ROYALE_SCENE = 'BATTLE_ROYALE'
FESTIVAL_SCENE = 'FESTIVAL'
COMP7_SCENE = 'COMP7'
COMP7_LIGHT_SCENE = 'COMP7_LIGHT'
VEHICLE_SELECTION_BLOCK_DELAY = 2
CURFEW_PLAY_LIMIT = 'curfew'
WEEKLY_PLAY_LIMIT = 'weeklyPlayLimit'
DAILY_PLAY_LIMIT = 'dailyPlayLimit'
SESSION_PLAY_LIMIT = 'sessionLimit'
PLAY_LIMITS = (CURFEW_PLAY_LIMIT,
 WEEKLY_PLAY_LIMIT,
 DAILY_PLAY_LIMIT,
 SESSION_PLAY_LIMIT)

class WoTPlusBonusType(object):
    GOLD_BANK = 'gold_bank'
    IDLE_CREW_XP = 'idle_crew_xp'
    EXCLUDED_MAP = 'excluded_map'
    FREE_EQUIPMENT_DEMOUNTING = 'free_equipment_demounting'
    EXCLUSIVE_VEHICLE = 'exclusive_vehicle'
    ATTENDANCE_REWARD = 'attendance_reward'
    BATTLE_BONUSES = 'battle_bonuses'
    BADGES = 'badges'
    ADDITIONAL_BONUSES = 'additional_bonuses'
    OPTIONAL_DEVICES_ASSISTANT = 'optional_devices_assistant'
    PRO_BOOST = 'pro_boost'
    SERVICE_RECORD_CUSTOMIZATION = 'service_record_customization'
    BATTLE_PASS_PLUS = 'battle_pass_plus'


class WoTPlusDailyAttendance(object):
    INITIAL_CYCLE_STEP = 1
    MAXIMUM_DISPLAYED_REWARDS = 3
    CYCLE_STEPS = 5


VEHICLE_NO_CREW_TRANSFER_PENALTY_TAG = 'noCrewTransferPenalty'
VEHICLE_PREMIUM_TAG = 'premium'
VEHICLE_WOT_PLUS_TAG = 'wotPlus'
VEHICLE_SECRET_TAG = 'secret'

class InitialVehsAdditionStrategy(object):
    REALM_AND_COUNTRY = 0
    COUNTRY = 1


class WINBACK_BATTLE_TOKEN_DRAW_REASON(enum.IntEnum):
    REGULAR = 0
    MANUAL = 1
    SQUAD = 2


class BOT_DISPLAY_CLASS_NAMES(enum.Enum):
    LIGHT_TANK_ELITE = 'lightTank_elite'
    MEDIUM_TANK_ELITE = 'mediumTank_elite'
    HEAVY_TANK_ELITE = 'heavyTank_elite'
    SPG_ELITE = 'SPG_elite'
    AT_SPG_ELITE = 'AT-SPG_elite'
    BOSS = 'boss'


class BOT_DISPLAY_STATUS(enum.IntEnum):
    REGULAR = 0
    ELITE = 1
    BOSS = 2


class TEAM_PANEL_MODE(enum.IntEnum):
    SHOW = 0
    SHOW_WITH_HP = 1
    HIDE = 2


class AchievementsLayoutStates(enum.IntEnum):
    AUTO = 0
    MANUAL = 1


DEATH_ZONE_MASK_PATTERN = 'deathzone_mask_'

class DamageResistanceReason(object):
    NONE = 0
    NITRO = 1


class ShootImpulseApplicationPoint(object):
    VEHICLE_COM = 'vehicleCOM'
    SHOOT_POINT = 'shootPoint'
    ALL = {VEHICLE_COM, SHOOT_POINT}


class MinimapLayerType(object):
    BASE = 'base'
    ALERT = 'alert'
    ALL = (BASE, ALERT)


class RandomizationType(object):
    NORMAL = 'NORMAL'
    UNIFORM = 'UNIFORM'


class PENALTY_TYPES(enum.Enum):
    WARNING = 'warning'
    PENALTY = 'penalty'
    BAN = 'ban'


class FAIRPLAY_VIOLATION_SYS_MSG_SAVED_DATA:
    ARENA_BONUS_TYPE = 'arenaBonusType'
    PENALTY_TYPE = 'penaltyType'
    ARENA_TYPE_ID = 'arenaTypeID'
    ARENA_TIME = 'arenaTime'
    PUNISHMENT_REASON = 'punishmentReason'
    BAN_DURATION = 'banDuration'
    IS_AFK_VIOLATION = 'isAfkViolation'
    COMP7_PENALTY = 'comp7Penalty'
    COMP7_IS_QUALIFICATION = 'comp7IsQualification'


class FairplayViolationType(object):
    DESERTER = 1
    SUICIDE = 2
    AFK = 4
    PRIORITY = [DESERTER, SUICIDE, AFK]


class LivesOperationalFlag(enum.Enum):
    ADD_LIFE = 'addLife'
    ON_DEATH = 'onDeath'


PVE_MINIMAP_DEFAULT_ZOOM = 1.0
PVE_MINIMAP_DEFAULT_BORDERS = (Vector2(), Vector2())
INFINITE_SHELL_TAG = 'infinite'
INFINITE_SHELL_COUNT = 9
FORCE_FINITE_SHELL_TAG = 'forceFinite'

class SCENARIO_RESULT:
    LOSE = -1
    PARTIAL = 0
    WIN = 1


class NEW_PERK_SYSTEM:
    MAX_MAJOR_PERKS = 6
    MAX_BONUS_SKILLS_PER_ROLE = 3
    BONUS_SKILL_ENABLING_FREQUENCY = float(MAX_MAJOR_PERKS) / MAX_BONUS_SKILLS_PER_ROLE


PICKLER_PROTOCOL_METHODS = frozenset(('__getinitargs__', '__getstate__', '__setstate__', '__getnewargs__'))

class DIRECT_DETECTION_TYPE:
    RAYTRACE = 0
    RECON = 1
    FORCED = 2
    STEALTH_RADAR = 3
    SPECIAL_RECON = 4
    UNSPOTTED = 5
    SIGHT_POINTER_IN_SECTOR = 6
    SIGHT_POINTER_DETECTION = 7
    ILLUMINATION_FLARE = 8
    SPECIAL_SIXTH_SENSE_TYPES = (SPECIAL_RECON, ILLUMINATION_FLARE)


class PlayerSatisfactionRatingInterface(IntEnum):
    POST_BATTLE_RESULTS = 0
    POST_MORTEM = 1


class PlayerSatisfactionRating(IntEnum):
    NONE = -500
    USUAL = 0
    BETTER = 1
    WORSE = -1


class SquadManStates(enum.Enum):
    IN_BATTLE = 'inBattle'
    READY = 'ready'
    NOT_READY = 'notReady'
    NOT_READY_PLAYER = 'notReadyPlayer'
    SEARCHING = 'searching'
    EMPTY = 'empty'


class SPAWN_POINT_MODE:
    SPAWN = 0
    RESPAWN = 1
    SPAWN_AND_RESPAWN = 2


class CommendationsState(IntEnum):
    UNSENT = 0
    SENT = 1
    RECEIVED = 2
    MUTUAL = 3

    @property
    def isSent(self):
        return self in {CommendationsState.SENT, CommendationsState.MUTUAL}

    @property
    def isReceived(self):
        return self in {CommendationsState.RECEIVED, CommendationsState.MUTUAL}

    def canSend(self):
        return not self.isSent

    def transition(self, isSender):
        return self._transitionStateOnSend() if isSender else self._transitionStateOnReceive()

    def _transitionStateOnSend(self):
        if self.value == CommendationsState.UNSENT:
            return CommendationsState.SENT
        return CommendationsState.MUTUAL if self.value == CommendationsState.RECEIVED else None

    def _transitionStateOnReceive(self):
        if self.value == CommendationsState.UNSENT:
            return CommendationsState.RECEIVED
        return CommendationsState.MUTUAL if self.value == CommendationsState.SENT else None


DEFAULT_VEHICLE_BOUNDING_RADIUS = 11.2

class VehiclePartName(object):
    CHASSIS = 'chassis'
    HULL = 'hull'
    TURRET = 'turret'
    GUN = 'gun'
    ALL = (CHASSIS,
     HULL,
     TURRET,
     GUN)
    _NAME_TO_IDX = {name:idx for idx, name in enumerate(ALL)}
    _IDX_TO_NAME = dict(enumerate(ALL))

    @classmethod
    def getIdx(cls, name):
        return cls._NAME_TO_IDX.get(name)

    @classmethod
    def getName(cls, idx):
        return cls._IDX_TO_NAME.get(idx)


class VehicleArmorTags(str, enum.Enum):
    HULL = 'hull'
    TURRET = 'turret'
    CHASSIS = 'chassis'
    SCREEN = 'screen'
    GUN = 'gun'
    WHEELS = 'wheels'
    SURVEYING = 'surveying'
    GUN_MASK = 'gunMask'


class VehicleTurretTags(str, enum.Enum):
    CANNOT_DETACH = 'cannotDetach'
    GUN_CARRIAGE = 'gunCarriage'
    TURRETLESS = 'turretless'
    OSCILLATING = 'oscillating'


class DGVehicleRepairReason(object):
    BASIC_REPAIR = 1


class ModuleKind(object):
    INTERNAL = 'internal'
    EXTERNAL = 'external'
    TANKMEN = 'tankmen'
    ALL = (INTERNAL, EXTERNAL, TANKMEN)


class CONCENTRATION_MODE_STATE:
    IDLE = 0
    DEPLOYING = 1
    READY = 2
    ACTIVE = 3
    COOLDOWN = 4
    DISABLED = 5

    @classmethod
    def toString(cls, value):
        return {cls.ACTIVE: 'active',
         cls.READY: 'ready',
         cls.COOLDOWN: 'cooldown',
         cls.IDLE: 'idle',
         cls.DEPLOYING: 'deploying',
         cls.DISABLED: 'disabled'}.get(value)


class TEMPERATURE_MECHANIC_STATE(object):
    IDLE = 0
    HEATING = 1
    COOLING = 2


class TEMPERATURE_GUN_STATE(TEMPERATURE_MECHANIC_STATE):
    COOLING_DELAY = 3
    COOLING_STATES = (TEMPERATURE_MECHANIC_STATE.COOLING, COOLING_DELAY)
    STATIC_STATES = (TEMPERATURE_MECHANIC_STATE.IDLE, COOLING_DELAY)


class OVERHEAT_GUN_STATE(object):
    IDLE = 0
    WARNING = 1
    OVERHEATING = 2


class HEATING_ZONES_GUN_STATE(object):
    IDLE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    ALL = (IDLE,
     LOW,
     MEDIUM,
     HIGH)

    @classmethod
    def toString(cls, value):
        return {cls.IDLE: 'idle',
         cls.LOW: 'low',
         cls.MEDIUM: 'medium',
         cls.HIGH: 'high'}.get(value, value)


class POWER_MODE_STATE:
    NOT_ACTIVE = 0
    PREPARING = 1
    ACTIVE = 2
    MAX_MODE = 3
    ACTIVE_MODES = (ACTIVE, MAX_MODE)
    STATIC_MODES = (NOT_ACTIVE, MAX_MODE)


class ExtraShotClipStates(object):
    NONE = 0
    EXTRA_FULL_RELOAD = 1
    FULL_RELOAD_WITH_EXTRA_TIME = 2


class LowChargeShotReloadingState(object):
    NONE = 0
    INITIAL_RELOAD = 1
    LOW_CHARGE = 2
    ALMOST_FINISHED = 3
    FULL_CHARGE = 4
    QUICK_RELOAD = 5
    EMPTY = 6


class LowChargeShotVisualState(object):
    NONE = 0
    QUICK_SHOT = 1
    FULL_SHOT = 2


RAMMING_EFFECT_THRESHOLD = 600
IMPROVED_RAMMING_EFFECT_THRESHOLD = 100

class SECONDARY_GUN_STATE:
    IDLE = 0
    READY = 1
    ACTIVE = 2
    COOLDOWN = 3
    DISABLED = 4

    @classmethod
    def toString(cls, value):
        return {cls.ACTIVE: 'active',
         cls.READY: 'ready',
         cls.COOLDOWN: 'cooldown',
         cls.IDLE: 'idle',
         cls.DISABLED: 'disabled'}.get(value)


@enum.unique
class OVERHEAT_GAIN_STATE(enum.IntEnum):
    NULL_STATE = 1
    NO_SHELL_IN_CHAMBER = 2
    DT_GAIN = 4
    DT_LOOSE = 8
    STACK_GAIN = 16
    STACK_LOOSE = 32
    CHARGE_MIN = 64
    CHARGE_MAX = 128
    DT_PROGRESS_FULL = CHARGE_MAX | STACK_GAIN
    DT_PROGRESS_ZERO = STACK_LOOSE | CHARGE_MIN | NO_SHELL_IN_CHAMBER | NULL_STATE


class CHARGE_SHOT_FLAGS(BIN_FLAGS):
    CHARGING = 1
    SHOT_BLOCK = 2
    UNDER_WATER = 4
    GUN_DIVING = 8
    OVERTURN = 16
    UNDER_PRESSURE = 32
    RELOADING = 64
    GUN_DESTROYED = 128
    LAST_SHELL_FIRED = 256
    PUBLIC_MASK = SHOT_BLOCK | CHARGING | GUN_DESTROYED
    PRIVATE_MASK = LAST_SHELL_FIRED | GUN_DESTROYED | RELOADING | UNDER_PRESSURE | OVERTURN | GUN_DIVING | UNDER_WATER
    MUST_CANCEL_MASK = LAST_SHELL_FIRED | GUN_DESTROYED | RELOADING | SHOT_BLOCK
    CANT_START_MASK = MUST_CANCEL_MASK | UNDER_PRESSURE | OVERTURN | GUN_DIVING | UNDER_WATER | CHARGING
    RESPAWN_MASK = UNDER_PRESSURE | OVERTURN | GUN_DIVING | UNDER_WATER | SHOT_BLOCK | CHARGING
    LOG_AS_DISABLED = GUN_DESTROYED | UNDER_PRESSURE | OVERTURN | GUN_DIVING | UNDER_WATER | SHOT_BLOCK


class RECHARGEABLE_NITRO_STATE:
    NOT_RUNNING = 0
    DEPLOYING = 1
    PREPARING = 2
    READY = 3
    ACTIVE = 4
    DISABLED = 5
    PRIMED = 7
    DEPLETING = 8
    ACTIVE_STATES = (ACTIVE, DEPLETING)
    READY_STATES = (READY, PRIMED)

    @classmethod
    def toString(cls, value):
        return {cls.NOT_RUNNING: 'not running',
         cls.DEPLOYING: 'deploying',
         cls.PREPARING: 'preparing',
         cls.READY: 'ready',
         cls.ACTIVE: 'active',
         cls.DISABLED: 'disabled',
         cls.PRIMED: 'primed',
         cls.DEPLETING: 'depleting'}.get(value)


class STANCE_DANCE_STATE:
    STANCE_MASK = 1
    STANCE_FIGHT = 0
    STANCE_TURBO = 1
    SWITCHING_STANCE = 2
    ACTIVE_ABILITY_FIGHT = 4
    ACTIVE_ABILITY_TURBO = 8
    ENERGY_TIMER_ON = 16
    ENERGY_SPD_BOOSTED = 32
    ENGINE_DEAD = 64
    ACTIVE_ABILITY_MASK = ACTIVE_ABILITY_FIGHT | ACTIVE_ABILITY_TURBO
    FACTOR_BONUS_MASK = ACTIVE_ABILITY_FIGHT | ACTIVE_ABILITY_TURBO | STANCE_TURBO
    TURBO_PASSIVE_BONUSES_MASK = ACTIVE_ABILITY_TURBO | STANCE_TURBO
    ENERGY_GAIN_MASK = ENERGY_TIMER_ON | ENERGY_SPD_BOOSTED


class STANCE_CMD_RESULT:
    OK = 0
    BATTLE_NOT_STARTED = 1
    SWITCHING_STANCE = 2
    NOT_ENOUGH_ENERGY = 3
    WRONG_STANCE = 4
    WRONG_SOURCE_ID = 5
    DEAD_VEHICLE = 6
    ENGINE_DESTROYED = 7


@enum.unique
class AUTORELOADER_SURGE_STATE(enum.IntEnum):
    UNAVAILABLE = 0
    CHARGING = 1
    IN_USE = 2
    MAX_CHARGES = 4


@enum.unique
class AUTORELOADER_SURGE_RESTRICTION(enum.IntEnum):
    NO_RESTRICTION = 0
    UNAVAILABLE = 1
    NO_CHARGES = 2
    CLIP_FULL = 4
    SHORT_RELOAD_TIME = 8
    NO_AMMO = 16
    ALREADY_ACTIVE = 32

    @classmethod
    def getTopPriorityRestriction(cls, restrictions):
        return cls(restrictions & -restrictions)


@enum.unique
class CREST_MOVING_STATE(enum.IntEnum):
    STOPPED = 0
    RUNNING_UP = 1
    RUNNING_DOWN = 2

    @property
    def isRunning(self):
        return self in (CREST_MOVING_STATE.RUNNING_UP, CREST_MOVING_STATE.RUNNING_DOWN)


@enum.unique
class CREST_MOVING_DIRECTION(enum.IntEnum):
    UP = 0
    DOWN = 1


class GUN_LOCK_REASONS:
    NONE = 0
    OVERTURN = 1
    UNDER_WATER = 2
    UNDER_PRESSURE = 4
    DEATH_ZONE = 8
    TELEPORTING = 16
    TURRET_ROTATOR_DESTROYED = 32


class STATIONARY_RELOAD_STATE:
    IDLE = 0
    FIXING_GUN = 1
    PREPARING = 2
    RELOADING = 3
    FINISHING = 4
    TO_RELOADING_STATES = (FIXING_GUN, PREPARING)
    TRANSITION_STATES = (FIXING_GUN, PREPARING, FINISHING)

    @classmethod
    def toString(cls, value):
        return {cls.FIXING_GUN: 'fixing gun',
         cls.RELOADING: 'reloading',
         cls.PREPARING: 'preparing',
         cls.FINISHING: 'finishing',
         cls.IDLE: 'idle'}.get(value)


class TARGET_DESIGNATOR_STATE:
    READY = 0
    ACTIVE = 1
    COOLDOWN = 2
    PRE_BATTLE = 3


VEHICLE_MIN_ABS_INITIAL_SPEED_IN_KM_PER_HOUR = 1
VEHICLE_MIN_ABS_INITIAL_SPEED_IN_METERS_PER_SECOND = 0.1

class DEBUFFS_TYPES:
    OVERTURN = 0
    STUN = 1
    AMMOBAY = 2
    FIRE = 3
    GUNNER1 = 4
    GUNNER2 = 5
    LOADER1 = 6
    LOADER2 = 7
    RADIOMAN1 = 8
    RADIOMAN2 = 9
    COMMANDER = 10
    DRIVER = 11
    _NAME_TO_IDX = {'overturn': OVERTURN,
     'stun': STUN,
     'ammoBay': AMMOBAY,
     'fire': FIRE,
     'gunner1': GUNNER1,
     'gunner2': GUNNER2,
     'loader1': LOADER1,
     'loader2': LOADER2,
     'radioman1': RADIOMAN1,
     'radioman2': RADIOMAN2,
     'commander': COMMANDER,
     'driver': DRIVER}

    @classmethod
    def getIdx(cls, name):
        return cls._NAME_TO_IDX.get(name)


class PHASED_MECHANIC_STATE:
    NOT_RUNNING = 0
    DEPLOYING = 1
    PREPARING = 2
    READY = 3
    ACTIVE = 4
    DISABLED = 5
    EMPTY = 6

    @classmethod
    def toString(cls, value):
        return {cls.NOT_RUNNING: 'not running',
         cls.DEPLOYING: 'deploying',
         cls.PREPARING: 'preparing',
         cls.READY: 'ready',
         cls.ACTIVE: 'active',
         cls.DISABLED: 'disabled',
         cls.EMPTY: 'empty'}.get(value)


class AcceleratorStatus(enum.IntEnum):
    NONE = 0
    LEFT = 1
    RIGHT = 2
    BOTH = LEFT | RIGHT


class WheeledDashDirection(enum.IntEnum):
    NONE = 0
    FORWARD = 1
    BACKWARD = 2


class SHELL_PARAMS_SWITCHER_STATE:
    NOT_CHARGED = 0
    CHARGED = 1
    SWITCHING_OFF = 2
    SWITCHING_ON = 3
    ACTIVE_STATES_ALL = (NOT_CHARGED, CHARGED)
    SWITCHING_STATES = (SWITCHING_OFF, SWITCHING_ON)
    _IDX_TO_NAME = {NOT_CHARGED: 'not charged',
     CHARGED: 'charged',
     SWITCHING_OFF: 'switching off',
     SWITCHING_ON: 'switching on'}

    @classmethod
    def toString(cls, value):
        return cls._IDX_TO_NAME.get(value, str(value))


class SHELL_PARAMS_SWITCHER_MASK:
    NONE = 0
    MODULE_CRIT = 1
    NO_AMMO = 2


class SHELL_CALIBRATION_STATE(enum.IntEnum):
    INACTIVE = 0
    READY = 1
    PENETRATION_BONUS = 2
    NON_PENETRATION_BONUS = 4
    WAITING_RESULT = 8


VEHICLE_MIN_ABS_INITIAL_SPEED = 0.1
SHOT_PREDICTION_BUFFER = 0.3
QUEST_BONUS_TYPES = {'meta',
 'gold',
 'credits',
 'crystal',
 'freeXP',
 'item',
 'equipment',
 'slots',
 'berths',
 'premium',
 'premium_plus',
 'premium_vip',
 'token',
 'goodie',
 'vehicle',
 'dossier',
 'tankmen',
 'customizations',
 'vehicleChoice',
 'crewSkin',
 'blueprint',
 'blueprintAny',
 'enhancement',
 'eventCoin',
 'bpcoin',
 'entitlement',
 'rankedDailyBattles',
 'rankedBonusBattles',
 'equipCoin',
 'dogTagComponent',
 'battlePassPoints',
 'currency',
 'freePremiumCrew',
 'entitlementList',
 'dailyQuestReroll',
 'noviceReset',
 'pets'}

class W2GT_STAGES(object):
    STAGE1 = 'stage1'
    STAGE2 = 'stage2'
    ALL = (STAGE1, STAGE2)


class PROPELLANT_GUN_STATE:
    IDLE = 0
    CHARGING = 1
    PAUSE = 2
    DISCHARGING = 3
    STATIC_STATES = (IDLE, PAUSE)
    _STATE_TO_NAME = {IDLE: 'idle',
     CHARGING: 'charging',
     PAUSE: 'pause',
     DISCHARGING: 'discharging'}

    @classmethod
    def toString(cls, value):
        return cls._STATE_TO_NAME.get(value)


class BUSTLE_FEED_STATE:
    INACTIVE = 0
    ACTIVATION = 1
    ACTIVE = 2
    DEACTIVATION = 3
    _STATE_TO_NAME = {INACTIVE: 'inactive',
     ACTIVATION: 'activation',
     ACTIVE: 'active',
     DEACTIVATION: 'deactivation'}

    @classmethod
    def toString(cls, value):
        return cls._STATE_TO_NAME.get(value)


class BUSTLE_FEED_SWITCH_ACCESS:
    ENABLED = 0
    LOCKED = 1
    DISABLED = 2

    @staticmethod
    def fromData(isLocked=False, isDisabled=False):
        state = BUSTLE_FEED_SWITCH_ACCESS.ENABLED
        if isLocked:
            state |= BUSTLE_FEED_SWITCH_ACCESS.LOCKED
        if isDisabled:
            state |= BUSTLE_FEED_SWITCH_ACCESS.DISABLED
        return state

    @staticmethod
    def isLocked(status):
        return bool(status & BUSTLE_FEED_SWITCH_ACCESS.LOCKED)

    @staticmethod
    def isDisabled(status):
        return bool(status & BUSTLE_FEED_SWITCH_ACCESS.DISABLED)
