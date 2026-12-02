# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: new_year/scripts/client/new_year/interactive_state_machine/constants.py
from helpers.time_utils import ONE_MINUTE

class PersonaTypes(object):
    OLD_MAN = 'oldMan'
    CELEB_MAN = 'celebMan'
    CELEB_WOMAN = 'celebWoman'
    ALL = (OLD_MAN, CELEB_MAN, CELEB_WOMAN)


COOL_REWARD_CYCLE = 1
SIMPLE_REWARD_CYCLE = 5
GIFT_TOKEN_THRESHOLD = 5
MANDARINS_THRESHOLD = 5
NEW_ENTER_COOLDOWN = 6 * ONE_MINUTE
INACTIVITY_THRESHOLD_RANGE = (1.0 * ONE_MINUTE, 2.0 * ONE_MINUTE)
