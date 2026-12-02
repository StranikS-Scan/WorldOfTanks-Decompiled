# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/tooltips/ho_challenge_token_tooltip.py
from __future__ import absolute_import
from frameworks.wulf import ViewSettings
from gui.impl.gen import R
from gui.impl.pub import ViewImpl
from helpers import dependency
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_challenge_token_tooltip_model import HoChallengeTokenTooltipModel, TokenType
from holiday_ops.skeletons.game_control import ICelebritySceneController

class NyChallengeTokenTooltip(ViewImpl):
    __celebritySceneController = dependency.descriptor(ICelebritySceneController)

    def __init__(self, *args, **kwargs):
        settings = ViewSettings(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_challenge_token_tooltip(), model=HoChallengeTokenTooltipModel())
        settings.args = args
        settings.kwargs = kwargs
        super(NyChallengeTokenTooltip, self).__init__(settings, *args, **kwargs)

    @property
    def viewModel(self):
        return super(NyChallengeTokenTooltip, self).getViewModel()

    def _onLoading(self, tokenType):
        with self.viewModel.transaction() as model:
            model.setMissionsAmount(self.__celebritySceneController.questsCount)
            model.setTokenType(TokenType(tokenType))
