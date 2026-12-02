# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/gui/server_events/awards_formatters.py
from __future__ import absolute_import
import typing
from gui.server_events.awards_formatters import AWARDS_SIZES, TokenBonusFormatter
from gui.server_events.formatters import TokenComplex
from grinch_progression.gui.utils import GRINCH_TOKEN_STYLES
from grinch_progression.skeletons.game_controller import IGrinchProgressionController
from helpers import dependency
if typing.TYPE_CHECKING:
    from gui.server_events.awards_formatters import PreformattedBonus
    from gui.server_events.bonuses import TokensBonus
GRINCH_MISSION_UNLOCK_TOKEN = 'grinch:token'

class GrinchTokenFormatter(TokenBonusFormatter):
    __gpController = dependency.descriptor(IGrinchProgressionController)

    def _getFormattedBonus(self, tokenID, token, bonus):
        if tokenID == self.__gpController.token:
            return self._formatComplexToken(TokenComplex(True, tokenID, tokenID), token, bonus)
        return self._formatComplexToken(TokenComplex(True, 'grinch', 'token'), token, bonus) if tokenID == GRINCH_MISSION_UNLOCK_TOKEN else super(GrinchTokenFormatter, self)._getFormattedBonus(tokenID, token, bonus)

    def _formatComplexToken(self, complexToken, token, bonus):
        formatted = super(GrinchTokenFormatter, self)._formatComplexToken(complexToken, token, bonus)
        if complexToken.styleID not in GRINCH_TOKEN_STYLES:
            return formatted
        else:
            images = dict(formatted.images)
            for size in AWARDS_SIZES.ALL():
                images.setdefault(size, None)

            return formatted._replace(align=self._getLabelAlign(bonus), images=images)
