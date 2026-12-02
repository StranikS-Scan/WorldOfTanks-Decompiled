# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/helpers/sounds/sounds.py
from __future__ import absolute_import
import WWISE
from helpers import dependency
from holiday_ops.skeletons.game_control import IHolidayOpsController
from shared_utils import CONST_CONTAINER
from gui.sounds.filters import States, StatesGroup
from sound_gui_manager import CommonSoundSpaceSettings

class HolidayOpsSoundVars(CONST_CONTAINER):
    RTPC_LEVEL_ATMOSPHERE = 'RTPC_ext_newyear_level_atmosphere'
    STATE_NEWYEAR_PLACE = 'STATE_ext_hangar_newyear_place'


class HolidayOpsSoundStates(CONST_CONTAINER):
    HANGAR = 'STATE_ext_hangar_newyear_place_hangar'
    REWARDS_LEVELS = 'STATE_ext_hangar_newyear_place_rewards_levels'
    MARKETPLACE = 'STATE_ext_hangar_newyear_place_collections'
    FRIENDS = 'STATE_ext_hangar_newyear_place_friends'
    TOYS = 'STATE_ext_hangar_newyear_place_toys'
    TREE = 'STATE_ext_hangar_newyear_place_glade_tree'
    FAIR = 'STATE_ext_hangar_newyear_place_glade_kitchen'
    SNOWTANK = 'STATE_ext_hangar_newyear_place_glade_snowtank'
    CELEBRITY = 'STATE_ext_hangar_newyear_place_celeb'
    RESOURCES = 'STATE_ext_hangar_newyear_place_glade_resources'
    UNDER_SPACE = 'STATE_ext_hangar_newyear_place_hangar'
    HANGAR_VENDOR = 'STATE_ext_hangar_newyear_vendor'
    HANGAR_VENDOR_MAIN = 'STATE_ext_hangar_newyear_vendor_main'
    HANGAR_VENDOR_SHOP = 'STATE_ext_hangar_newyear_vendor_shop'
    HANGAR_VENDOR_ANIM = 'STATE_ext_hangar_newyear_anim'
    HANGAR_VENDOR_ANIM_ON = 'STATE_ext_hangar_newyear_anim_on'
    HANGAR_VENDOR_ANIM_OFF = 'STATE_ext_hangar_newyear_anim_off'
    STATE_CELEBRITY = 'STATE_ext_hangar_newyear_celeb'
    CHALLENGE = 'STATE_ext_hangar_newyear_celeb_main'
    CELEBRITY_A = 'STATE_ext_hangar_newyear_celeb_01'
    SACK_OWNER = 'STATE_ext_hangar_newyear_celeb_dog'
    CELEBRITY_HQ = 'STATE_ext_hangar_newyear_celeb_hq'
    FRIEND_HANGAR = 'STATE_ext_hangar_newyear_friends_visit'
    FRIEND_HANGAR_ENTER = 'STATE_ext_hangar_newyear_friends_visit_on'
    FRIEND_HANGAR_EXIT = 'STATE_ext_hangar_newyear_friends_visit_off'
    STATE_OVERLAY_HANGAR_GENERAL = 'STATE_overlay_hangar_general'
    STATE_OVERLAY_HANGAR_GENERAL_ON = 'STATE_overlay_hangar_general_on'
    STATE_OVERLAY_HANGAR_GENERAL_OFF = 'STATE_overlay_hangar_general_off'


class HolidayOpsSoundEvents(CONST_CONTAINER):
    TAB_BAR_CLICK = 'hangar_newyear_hud_upper_click'
    SIDE_BAR_CLICK = 'hangar_newyear_hud_side_click'
    TREE = 'hangar_newyear_tree_enter'
    TREE_EXIT = 'hangar_newyear_tree_exit'
    FAIR = 'hangar_newyear_kitchen_enter'
    FAIR_EXIT = 'hangar_newyear_kitchen_exit'
    SNOWTANK = 'hangar_newyear_snowtank_enter'
    SNOWTANK_EXIT = 'hangar_newyear_snowtank_exit'
    GLADE = 'hangar_newyear_glade_enter'
    GLADE_EXIT = 'hangar_newyear_glade_exit'
    TOYS = 'hangar_newyear_toys_enter'
    TOYS_EXIT = 'hangar_newyear_toys_exit'
    RESOURCES = 'hangar_newyear_resources_enter'
    RESOURCES_EXIT = 'hangar_newyear_resources_exit'
    MARKETPLACE = 'hangar_newyear_shop_enter'
    MARKETPLACE_EXIT = 'hangar_newyear_shop_exit'
    UNDER_SPACE = 'hangar_newyear_overview_enter'
    UNDER_SPACE_EXIT = 'hangar_newyear_overview_exit'
    ALBUM_SELECT_2018 = 'hangar_newyear_album_select_2018_enter'
    ALBUM_SELECT_2018_EXIT = 'hangar_newyear_album_select_2018_exit'
    ALBUM_SELECT_2019 = 'hangar_newyear_album_select_2019_enter'
    ALBUM_SELECT_2019_EXIT = 'hangar_newyear_album_select_2019_exit'
    ALBUM_SELECT_2020 = 'hangar_newyear_album_select_2020_enter'
    ALBUM_SELECT_2020_EXIT = 'hangar_newyear_album_select_2020_exit'
    ALBUM_SELECT_2021 = 'hangar_newyear_album_select_2021_enter'
    ALBUM_SELECT_2021_EXIT = 'hangar_newyear_album_select_2021_exit'
    ALBUM_SELECT_2022 = 'hangar_newyear_album_select_2022_enter'
    ALBUM_SELECT_2022_EXIT = 'hangar_newyear_album_select_2022_exit'
    ALBUM_SELECT_2023 = 'hangar_newyear_album_select_2023_enter'
    ALBUM_SELECT_2023_EXIT = 'hangar_newyear_album_select_2023_exit'
    REWARDS_LEVELS = 'hangar_newyear_rewards_atmosphere_enter'
    REWARDS_LEVELS_EXIT = 'hangar_newyear_rewards_atmosphere_exit'
    ADD_TOY_TREE = 'hangar_newyear_add_toy_tree'
    ADD_TOY_TREE_DOWN = 'hangar_newyear_add_toy_tree_down'
    ADD_TOY_SNOWTANK = 'hangar_newyear_add_toy_snowtank'
    ADD_TOY_SNOWTANK_LIGHT = 'hangar_newyear_add_toy_snowtank_light'
    ADD_TOY_KITCHEN_TABLE = 'hangar_newyear_add_toy_kitchen_table'
    ADD_TOY_KITCHEN_BBQ = 'hangar_newyear_add_toy_kitchen_BBQ'
    ADD_TOY_KITCHEN_ATTRACTION = 'hangar_newyear_add_toy_kitchen_attraction'
    ADD_TOY_BIG_GARLANDS = 'hangar_newyear_add_toy_kitchen_decor'
    ADD_COLOR_FIR = 'hangar_newyear_tree_color_set'
    REMOVE_TOY_EFFECT_SMALL = 'hangar_newyear_add_toy_effect_small'
    REMOVE_TOY_EFFECT_EXPL = 'hangar_newyear_add_toy_effect_expl'
    REMOVE_TOY_EFFECT_CIRCLE = 'hangar_newyear_add_toy_effect_circle'
    REMOVE_COLOR_FIR = 'hangar_newyear_tree_color_reset'
    REMOVE_SACK_OWNER_EFFECT = 'hangar_newyear_level_post_down'
    TRANSITION_TREE = 'hangar_newyear_transition_tree'
    TRANSITION_INSTALLATION = 'hangar_newyear_transition_snowtank'
    TRANSITION_FAIR = 'hangar_newyear_transition_kitchen'
    TRANSITION_CELEBRITY = 'hangar_newyear_transition_celeb'
    TRANSITION_RESOURCES = 'hangar_newyear_transition_resources'
    ENTER_CUSTOM = 'hangar_newyear_enter_custome'
    CELEBRITY = 'hangar_newyear_celeb_enter'
    CELEBRITY_EXIT = 'hangar_newyear_celeb_exit'
    CELEBRITY_SCREEN_REWARD = 'hangar_newyear_celeb_screen_reward'
    CELEBRITY_SCREEN_REWARD_EXIT = 'hangar_newyear_celeb_screen_reward_exit'
    CHALLENGE = 'hangar_newyear_celeb_challenge_enter'
    CHALLENGE_EXIT = 'hangar_newyear_celeb_challenge_exit'
    CELEBRITY_A = 'hangar_newyear_celeb_01_enter'
    CELEBRITY_A_EXIT = 'hangar_newyear_celeb_01_exit'
    CELEBRITY_CAT = 'hangar_newyear_celeb_cat_enter'
    CELEBRITY_CAT_EXIT = 'hangar_newyear_celeb_cat_exit'
    SACK_OWNER = 'hangar_newyear_celeb_dog_enter'
    SACK_OWNER_EXIT = 'hangar_newyear_celeb_dog_exit'
    CELEBRITY_HQ = 'hangar_newyear_celeb_hq_enter'
    CELEBRITY_HQ_EXIT = 'hangar_newyear_celeb_hq_exit'
    FRIENDS = 'hangar_newyear_friends_enter'
    FRIENDS_EXIT = 'hangar_newyear_friends_exit'
    GIFT_MACHINE_SWITCH = 'hangar_newyear_vendor_switch'
    GIFT_MACHINE_DEFAULT_TRANSITION = 'hangar_newyear_transition_default'
    TUTORIAL_START = 'hangar_newyear_intro'
    CITY_NAME_SELECTING_ENTER = 'gui_gift_system_newyear_reward_start'
    CHANGE_CITY_NAME = 'gui_gift_system_newyear_text_change'
    FRIEND_HANGAR_ENTER = 'hangar_newyear_friends_visit_enter'
    FRIEND_HANGAR_EXIT = 'hangar_newyear_friends_visit_exit'


class HolidayOpsSoundConfigKeys(CONST_CONTAINER):
    ENTRANCE_EVENT = 'entranceEvent'
    EXIT_EVENT = 'exitEvent'
    STATE_VALUE = 'stateValue'
    STATE_GROUP = 'stateGroup'


HO_MAIN_VIEW_SOUND_SPACE = CommonSoundSpaceSettings(name='new_year_main_view', entranceStates={StatesGroup.HANGAR_PLACE: States.HANGAR_PLACE_GARAGE,
 StatesGroup.HANGAR_FILTERED: States.HANGAR_FILTERED_OFF}, exitStates={}, persistentSounds=(), stoppableSounds=(), priorities=(), autoStart=True, enterEvent='', exitEvent='')

class HolidayOpsSoundsManager(object):
    _hoController = dependency.descriptor(IHolidayOpsController)

    def __init__(self, viewSoundConfig):
        self.__soundsConfig = viewSoundConfig

    @classmethod
    def playEvent(cls, eventName):
        if cls._hoController.isEnabled():
            WWISE.WW_eventGlobal(eventName)

    @classmethod
    def setRTPC(cls, name, value):
        if cls._hoController.isEnabled():
            WWISE.WW_setRTCPGlobal(name, value)

    @classmethod
    def setState(cls, state, value):
        if cls._hoController.isEnabled():
            WWISE.WW_setState(state, value)

    @classmethod
    def setSwitch(cls, group, switch):
        if cls._hoController.isEnabled():
            WWISE.WW_setSwitch(group, switch)

    def onEnterView(self):
        self.__playEvent(HolidayOpsSoundConfigKeys.ENTRANCE_EVENT)
        self.setEnterViewState()

    def onExitView(self):
        self.__playEvent(HolidayOpsSoundConfigKeys.EXIT_EVENT)

    def clear(self):
        self.__soundsConfig = {}

    def setEnterViewState(self):
        stateValue = self.__getValueByKey(HolidayOpsSoundConfigKeys.STATE_VALUE)
        if stateValue:
            self.setState(self.__getCustomStateGroup(), stateValue)

    @classmethod
    def setHangarFilteredState(cls, on):
        state = States.HANGAR_FILTERED_ON if on else States.HANGAR_FILTERED_OFF
        cls.setState(StatesGroup.HANGAR_FILTERED, state)

    @classmethod
    def setGiftMachineState(cls, isShop):
        state = HolidayOpsSoundStates.HANGAR_VENDOR_SHOP if isShop else HolidayOpsSoundStates.HANGAR_VENDOR_MAIN
        cls.setState(HolidayOpsSoundStates.HANGAR_VENDOR, state)

    @classmethod
    def setGiftMachineAnimState(cls, on):
        state = HolidayOpsSoundStates.HANGAR_VENDOR_ANIM_ON if on else HolidayOpsSoundStates.HANGAR_VENDOR_ANIM_OFF
        cls.setState(HolidayOpsSoundStates.HANGAR_VENDOR_ANIM, state)

    @classmethod
    def setHangarPlaceFriends(cls):
        cls.setState(HolidayOpsSoundVars.STATE_NEWYEAR_PLACE, HolidayOpsSoundStates.FRIENDS)

    @classmethod
    def setFriendHangarState(cls, on):
        if on:
            cls.setState(HolidayOpsSoundStates.FRIEND_HANGAR, HolidayOpsSoundStates.FRIEND_HANGAR_ENTER)
            cls.playEvent(HolidayOpsSoundEvents.FRIEND_HANGAR_ENTER)
        else:
            cls.playEvent(HolidayOpsSoundEvents.FRIEND_HANGAR_EXIT)
            cls.setState(HolidayOpsSoundStates.FRIEND_HANGAR, HolidayOpsSoundStates.FRIEND_HANGAR_EXIT)

    @classmethod
    def setOverlayState(cls, on):
        if on:
            cls.setState(HolidayOpsSoundStates.STATE_OVERLAY_HANGAR_GENERAL, HolidayOpsSoundStates.STATE_OVERLAY_HANGAR_GENERAL_ON)
        else:
            cls.setState(HolidayOpsSoundStates.STATE_OVERLAY_HANGAR_GENERAL, HolidayOpsSoundStates.STATE_OVERLAY_HANGAR_GENERAL_OFF)

    def __playEvent(self, eventKey):
        eventName = self.__getValueByKey(eventKey)
        if eventName:
            self.playEvent(eventName)

    def __getCustomStateGroup(self):
        stateGroup = self.__getValueByKey(HolidayOpsSoundConfigKeys.STATE_GROUP)
        return stateGroup if stateGroup is not None else HolidayOpsSoundVars.STATE_NEWYEAR_PLACE

    def __getValueByKey(self, keyName):
        value = self.__soundsConfig.get(keyName)
        return value() if callable(value) else value
