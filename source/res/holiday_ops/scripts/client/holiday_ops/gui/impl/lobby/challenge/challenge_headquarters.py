# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/challenge/challenge_headquarters.py
from __future__ import absolute_import
import typing
from future.utils import viewitems
from frameworks.wulf.view.submodel_presenter import SubModelPresenter
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_action_model import HoChallengeActionModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_story_model import HoChallengeStoryModel
from helpers import dependency
from holiday_ops.gui.ho_constants import GuestsQuestsTokens, GuestQuestTokenActionType
from holiday_ops.helpers.celebrity_quests_helpers import GuestsQuestsConfigHelper
from holiday_ops.skeletons.game_control import ICelebrityController
from holiday_ops_common.ho_constants import HOFriendServiceDataTokens
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.ho_challenge_office_model import HoChallengeOfficeModel
    from holiday_ops_common.configs.guests_quests_config import GuestQuest
_QUEST_ACTION_TYPE_BY_TOKEN = {HOFriendServiceDataTokens.GUEST_A_QUEST_ANIM_1: 'guest_a_1',
 HOFriendServiceDataTokens.GUEST_A_QUEST_ANIM_2: 'guest_a_2',
 HOFriendServiceDataTokens.GUEST_A_QUEST_ANIM_3: 'guest_a_3'}
_QUEST_TOKEN_BY_ACTION_TYPE = {v:k for k, v in viewitems(_QUEST_ACTION_TYPE_BY_TOKEN)}
_FIRST_STORY_LEVEL = 1

class ChallengeHeadquarters(SubModelPresenter):
    __itemsCache = dependency.descriptor(IItemsCache)
    __celebrityController = dependency.descriptor(ICelebrityController)

    @property
    def viewModel(self):
        return self.getViewModel()

    def initialize(self, *args, **kwargs):
        super(ChallengeHeadquarters, self).initialize(self, *args, **kwargs)
        self.__fillModel()

    def _getEvents(self):
        return super(ChallengeHeadquarters, self)._getEvents() + ((self.viewModel.onStartAction, self.__onActionClick), (self.viewModel.onShowStory, self.__onStoryClick), (self.__celebrityController.onCelebActionTokenUpdated, self.__onCelebActionTokenUpdated))

    def __fillModel(self):
        with self.viewModel.transaction() as tx:
            actions = tx.getActions()
            actions.clear()
            stories = tx.getStories()
            stories.clear()
            for guestName in GuestsQuestsTokens.GUESTS_ALL:
                if GuestsQuestsConfigHelper.hasAnyAvailableGuestQuest(guestName):
                    animatedQuests = GuestsQuestsConfigHelper.getAnimatedGuestQuests(guestName)
                    for quest in animatedQuests:
                        slotType = self.__getQuestSlotType(quest)
                        if slotType is None:
                            continue
                        newAction = HoChallengeActionModel()
                        newAction.setType(slotType)
                        actions.addViewModel(newAction)

                    newAction = HoChallengeActionModel()
                    newAction.setIsSeparator(True)
                    actions.addViewModel(newAction)
                storiesTokens = GuestsQuestsConfigHelper.getGuestsActionTokens(guestName, GuestQuestTokenActionType.STORY)
                if storiesTokens:
                    completedStoriesTokens = self.__celebrityController.getAllReceivedTokens([guestName], [GuestQuestTokenActionType.STORY])
                    newStory = HoChallengeStoryModel()
                    newStory.setStoryBy(guestName)
                    newStory.setAvailableStories(len(completedStoriesTokens))
                    newStory.setTotalStories(len(storiesTokens))
                    stories.addViewModel(newStory)

            actions.invalidate()
            stories.invalidate()
        return

    def __getQuestSlotType(self, quest):
        if self.__celebrityController.isGuestQuestCompleted(quest):
            tokenID = GuestsQuestsConfigHelper.getQuestActionToken(quest, GuestQuestTokenActionType.ANIM)
            return _QUEST_ACTION_TYPE_BY_TOKEN.get(tokenID)
        else:
            guestName = GuestsQuestsConfigHelper.getGuestNameByQuest(quest)
            return 'empty' if guestName else None

    def __onActionClick(self, args):
        actionType = args.get('actionType', None)
        if actionType is None:
            return
        else:
            tokenID = _QUEST_TOKEN_BY_ACTION_TYPE.get(actionType)
            self.__celebrityController.doActionByCelebActionToken(tokenID)
            return

    def __onStoryClick(self, args):
        guestName = args.get('storyBy', None)
        if guestName is None:
            return
        else:
            tokenID = GuestsQuestsTokens.generateDefaultActionToken(guestName, GuestQuestTokenActionType.STORY, _FIRST_STORY_LEVEL)
            self.__celebrityController.doActionByCelebActionToken(tokenID)
            return

    def __onCelebActionTokenUpdated(self, _):
        self.__fillModel()
