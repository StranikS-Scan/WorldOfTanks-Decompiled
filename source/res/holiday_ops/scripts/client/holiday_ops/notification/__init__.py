# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/notification/__init__.py
from __future__ import absolute_import
from gui.impl.gen import R
from gui.shared.system_factory import registerGamefaceNotifications
from gui.shared.system_factory import registerNotificationsListeners, registerNotificationsActionsHandlers
from holiday_ops.constants import HolidayOpsGFNotificationTemplates
from holiday_ops.gui.impl.lobby.gf_notifications.ho_attached_3d_rewards import HOAttached3DRewards
from holiday_ops.gui.impl.lobby.gf_notifications.ho_challenge_rewards import HOChallengeRewards
from holiday_ops.gui.impl.lobby.gf_notifications.sack_owner_mission_completed import SackOwnerMissionCompleted
from holiday_ops.gui.impl.lobby.gf_notifications.ho_sack_owner_reminder import HOSackOwnerReminder
from holiday_ops.gui.impl.lobby.gf_notifications.ho_mastery_rewards import HOMasteryRewards
from holiday_ops.gui.impl.lobby.gf_notifications.ho_new_reward_kit import HONewRewardKit
from holiday_ops.gui.impl.lobby.gf_notifications.ho_piggy_bank import HOPiggyBankSingleReward, HOPiggyBankMultipleRewards
from holiday_ops.gui.impl.lobby.gf_notifications.ho_quest_rewards import HOQuestReward
from holiday_ops.gui.impl.lobby.gf_notifications.ho_resources_reminder import HOResourcesReminder
from holiday_ops.gui.impl.lobby.gf_notifications.ho_sack_rare_loot import HOSackRareLoot
from holiday_ops.gui.impl.lobby.gf_notifications.receiving_awards import HOReceivingAwards
from holiday_ops.notification.actions_handlers import HOGiftMachineAvailableHandler, HOMarketplaceAvailableHandler
from holiday_ops.notification.listeners import HOSackOwnerReminderListener, HOMarketplaceAvailableListener, HOResourceReminderListener, HOFriendResourceReminderListener, HONoFriendResourceReminderListener, LootBoxConfigListener

def registerHONotifications():
    registerNotificationsListeners((HOSackOwnerReminderListener,
     HOResourceReminderListener,
     HOFriendResourceReminderListener,
     HONoFriendResourceReminderListener,
     HOMarketplaceAvailableListener,
     LootBoxConfigListener))
    registerNotificationsActionsHandlers((HOGiftMachineAvailableHandler, HOMarketplaceAvailableHandler))
    registerGamefaceNotifications({HolidayOpsGFNotificationTemplates.HO_RESOURCES_REMINDER: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_resources_reminder(), HOResourcesReminder),
     HolidayOpsGFNotificationTemplates.HO_SACKS_RARE_LOOT: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_sack_rare_loot(), HOSackRareLoot),
     HolidayOpsGFNotificationTemplates.HO_NEW_REWARD_KIT: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_new_reward_kit(), HONewRewardKit),
     HolidayOpsGFNotificationTemplates.HO_SACK_OWNER_REMINDER: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_sack_owner_reminder(), HOSackOwnerReminder),
     HolidayOpsGFNotificationTemplates.HO_SACK_OWNER_MISSION_COMPLETED: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_sack_owner_mission_completed(), SackOwnerMissionCompleted),
     HolidayOpsGFNotificationTemplates.HO_RECEIVING_AWARDS: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_receiving_awards(), HOReceivingAwards),
     HolidayOpsGFNotificationTemplates.HO_CHALLENGE_REWARDS: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_challenge_rewards(), HOChallengeRewards),
     HolidayOpsGFNotificationTemplates.HO_MASTERY_REWARDS: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_mastery_rewards(), HOMasteryRewards),
     HolidayOpsGFNotificationTemplates.HO_QUEST_REWARDS: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_assignments_rewards(), HOQuestReward),
     HolidayOpsGFNotificationTemplates.HO_PIGGY_BANK_ONE_REWARD: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_piggy_bank_single_reward(), HOPiggyBankSingleReward),
     HolidayOpsGFNotificationTemplates.HO_PIGGY_BANK_MULTIPLE_REWARDS: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_piggy_bank_multiple_rewards(), HOPiggyBankMultipleRewards),
     HolidayOpsGFNotificationTemplates.HO_ATTACHED_3D_REWARDS: (R.views.holiday_ops.mono.holiday_ops.notifications.ho_attached3drewards(), HOAttached3DRewards)})
