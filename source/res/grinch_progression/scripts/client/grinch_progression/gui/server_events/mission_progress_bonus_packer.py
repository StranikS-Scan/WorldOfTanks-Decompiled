# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/gui/server_events/mission_progress_bonus_packer.py
from __future__ import absolute_import
import typing
from gui.impl import backport
from gui.impl.backport import createTooltipData
from gui.server_events.formatters import TOKEN_SIZES
from gui.shared.missions.packers.bonus import TokenBonusUIPacker
from gui.shared.utils.functions import makeTooltip
from grinch_progression.gui.server_events.awards_formatters import GRINCH_MISSION_UNLOCK_TOKEN
from grinch_progression.gui.utils import getGrinchTokenDescription, getGrinchTokenImage, getGrinchTokenName
from grinch_progression.skeletons.game_controller import IGrinchProgressionController
from helpers import dependency
if typing.TYPE_CHECKING:
    from gui.impl.backport import TooltipData
    from gui.server_events.bonuses import TokensBonus
    from gui.server_events.formatters import TokenComplex
    from gui.shared.missions.packers.bonus import TokenBonusModel

class GrinchTokenBonusUIPacker(TokenBonusUIPacker):
    __gpController = dependency.descriptor(IGrinchProgressionController)

    @classmethod
    def __getStyleID(cls, tokenID):
        if tokenID == cls.__gpController.token:
            return tokenID
        else:
            return 'grinch' if tokenID == GRINCH_MISSION_UNLOCK_TOKEN else None

    @classmethod
    def _getTokenBonusType(cls, tokenID, complexToken):
        return tokenID if cls.__getStyleID(tokenID) is not None else super(GrinchTokenBonusUIPacker, cls)._getTokenBonusType(tokenID, complexToken)

    @classmethod
    def _getTokenBonusPackers(cls):
        packers = super(GrinchTokenBonusUIPacker, cls)._getTokenBonusPackers()
        packers[cls.__gpController.token] = cls.__packGrinchToken
        packers[GRINCH_MISSION_UNLOCK_TOKEN] = cls.__packGrinchToken
        return packers

    @classmethod
    def _getTooltipsPackers(cls):
        packers = super(GrinchTokenBonusUIPacker, cls)._getTooltipsPackers()
        packers[cls.__gpController.token] = cls.__getGrinchTooltip
        packers[GRINCH_MISSION_UNLOCK_TOKEN] = cls.__getGrinchTooltip
        return packers

    @classmethod
    def __packGrinchToken(cls, model, bonus, complexToken, token):
        styleID = cls.__getStyleID(token.id)
        userName = getGrinchTokenName(styleID)
        model.setValue(str(token.count))
        model.setUserName(userName)
        model.setLabel(userName)
        model.setIconSmall(backport.image(getGrinchTokenImage(TOKEN_SIZES.SMALL, styleID)))
        model.setIconBig(backport.image(getGrinchTokenImage(TOKEN_SIZES.BIG, styleID)))
        return model

    @classmethod
    def __getGrinchTooltip(cls, complexToken, token):
        styleID = cls.__getStyleID(token.id)
        return createTooltipData(makeTooltip(getGrinchTokenName(styleID), getGrinchTokenDescription(styleID)))
