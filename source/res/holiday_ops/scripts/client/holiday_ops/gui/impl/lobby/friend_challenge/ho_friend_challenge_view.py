# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/friend_challenge/ho_friend_challenge_view.py
from __future__ import absolute_import
import typing
from frameworks.wulf import Array
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.friend_challenge.friend_challenge_card_model import FriendChallengeType, FriendChallengeCardModel
from holiday_ops.gui.impl.lobby.ho_selectable_logic_presenter import HOSelectableLogicPresenter
from holiday_ops.gui.impl.lobby.scene_rotatable_view import SceneRotatableView
from helpers import dependency
from holiday_ops.helpers.celebrity_quests_helpers import GuestsQuestsConfigHelper
from holiday_ops.skeletons.game_control import ICelebritySceneController, IFriendServiceController
from holiday_ops_common.ho_constants import HOFriendServiceDataTokens
if typing.TYPE_CHECKING:
    from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.friend_challenge.ho_friend_challenge_view_model import HoFriendChallengeViewModel
TYPE_TO_TOKEN_MAP = {FriendChallengeType.TOURNAMENT: HOFriendServiceDataTokens.CELEBRITY_QUEST_COMPLETED,
 FriendChallengeType.GUESTA: HOFriendServiceDataTokens.GUEST_A_QUEST_COMPLETED}

class HOFriendChallengeView(SceneRotatableView, HOSelectableLogicPresenter):
    __celebrityController = dependency.descriptor(ICelebritySceneController)
    __friendsService = dependency.descriptor(IFriendServiceController)

    def __init__(self, model, parent, *args, **kwargs):
        super(HOFriendChallengeView, self).__init__(model, parentView=parent)

    @property
    def viewModel(self):
        return self.getViewModel()

    def initialize(self, *args, **kwargs):
        super(HOFriendChallengeView, self).initialize(*args, **kwargs)
        self.isMoveSpaceEnable(False)
        challengeTypes = [FriendChallengeType.TOURNAMENT, FriendChallengeType.GUESTA]
        friendTokens = self.__friendsService.getFriendTokens()
        with self.viewModel.transaction() as tx:
            tx.setFriendName(self.__friendsService.getFriendName(self.__friendsService.friendHangarSpaId))
            challengeList = Array()
            challengeList.reserve(len(challengeTypes))
            for challengeType in challengeTypes:
                challengeItem = FriendChallengeCardModel()
                challengeItem.setChallengeType(challengeType)
                challengeItem.setCurrentQuantity(friendTokens.get(TYPE_TO_TOKEN_MAP.get(challengeType), 0))
                if challengeType is FriendChallengeType.TOURNAMENT:
                    challengeItem.setTotalQuantity(self.__celebrityController.questsCount)
                else:
                    questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(challengeType.value)
                    challengeItem.setTotalQuantity(len(questsHolder.getQuests()))
                challengeList.addViewModel(challengeItem)

            tx.setChallengeList(challengeList)
