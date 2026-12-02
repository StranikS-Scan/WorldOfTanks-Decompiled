# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/messenger/formatters/collections_by_type.py
from chat_shared import SYS_MESSAGE_TYPE as _SM_TYPE
from gui.gift_system.proxy import GiftSystemMessagesProxy
from gui.shared.system_factory import registerMessengerClientFormatter, registerTokenQuestsSubFormatters, registerMessengerServerFormatter, registerConvertersSubFormatter
from messenger.formatters import service_channel as _sc
from messenger.formatters import wot_plus as _wotPlusFormatters
from messenger.formatters import token_quest_subformatters
from messenger.formatters.new_year_post_event.converter_formatters import NewYearMandarinsConverterFormatter
from messenger.formatters.daily_quests_initial_event.converter_formatters import DailyQuestsEpicCompensationFormatter
from messenger.m_constants import SCH_CLIENT_MSG_TYPE
registerTokenQuestsSubFormatters((token_quest_subformatters.LootBoxTokenQuestFormatter(),
 token_quest_subformatters.RecruitQuestsFormatter(),
 token_quest_subformatters.RankedSeasonTokenQuestFormatter(),
 token_quest_subformatters.RankedFinalTokenQuestFormatter(),
 token_quest_subformatters.RankedYearLeaderFormatter(),
 token_quest_subformatters.SeniorityAwardsFormatter(),
 token_quest_subformatters.PersonalMissionsTokenQuestsFormatter(),
 token_quest_subformatters.BattlePassDefaultAwardsFormatter(),
 token_quest_subformatters.WotPlusAttendanceRewardsFormatter(),
 token_quest_subformatters.WotPlusAttendanceRewardsFormatterTestSMViewer(),
 token_quest_subformatters.BattleMattersAwardsFormatter(),
 token_quest_subformatters.Comp7RewardsFormatter(),
 token_quest_subformatters.CrewPerksFormatter(),
 token_quest_subformatters.ParagonsTokenQuestsSubformatter(),
 token_quest_subformatters.ClanSeasonProgressionFormatter(),
 token_quest_subformatters.ClanSeasonQuestFormatter()))
registerConvertersSubFormatter('newYear27', NewYearMandarinsConverterFormatter)
registerConvertersSubFormatter('dailyQuests', DailyQuestsEpicCompensationFormatter)
_HANGAR_QUESTS_SUB_FORMATTERS = [token_quest_subformatters.BattleMattersAwardsFormatter()]

def registerHangarQuestSubFormatters(formatters):
    _HANGAR_QUESTS_SUB_FORMATTERS.extend(formatters)


_PERSONAL_MISSIONS_SUB_FORMATTERS = (token_quest_subformatters.PersonalMissionsFormatter(),)
SERVER_FORMATTERS = {_SM_TYPE.serverReboot.index(): _sc.ServerRebootFormatter(),
 _SM_TYPE.serverRebootCancelled.index(): _sc.ServerRebootCancelledFormatter(),
 _SM_TYPE.battleResults.index(): _sc.BattleResultsFormatter(),
 _SM_TYPE.invoiceReceived.index(): _sc.InvoiceReceivedFormatter(),
 _SM_TYPE.adminTextMessage.index(): _sc.AdminMessageFormatter(),
 _SM_TYPE.accountTypeChanged.index(): _sc.AccountTypeChangedFormatter(),
 _SM_TYPE.giftReceived.index(): _sc.GiftReceivedFormatter(),
 _SM_TYPE.autoMaintenance.index(): _sc.AutoMaintenanceFormatter(),
 _SM_TYPE.premiumBought.index(): _sc.PremiumBoughtFormatter(),
 _SM_TYPE.premiumExtended.index(): _sc.PremiumExtendedFormatter(),
 _SM_TYPE.premiumExpired.index(): _sc.PremiumExpiredFormatter(),
 _SM_TYPE.premiumChanged.index(): _sc.PremiumChangedFormatter(),
 _SM_TYPE.prbArenaFinish.index(): _sc.PrebattleArenaFinishFormatter(),
 _SM_TYPE.prbKick.index(): _sc.PrebattleKickFormatter(),
 _SM_TYPE.prbDestruction.index(): _sc.PrebattleDestructionFormatter(),
 _SM_TYPE.vehicleCamouflageTimedOut.index(): _sc.VehCamouflageTimedOutFormatter(),
 _SM_TYPE.vehiclePlayerEmblemTimedOut.index(): _sc.VehEmblemTimedOutFormatter(),
 _SM_TYPE.vehiclePlayerInscriptionTimedOut.index(): _sc.VehInscriptionTimedOutFormatter(),
 _SM_TYPE.vehTypeLockExpired.index(): _sc.VehicleTypeLockExpired(),
 _SM_TYPE.serverDowntimeCompensation.index(): _sc.ServerDowntimeCompensation(),
 _SM_TYPE.achievementReceived.index(): _sc.AchievementFormatter(),
 _SM_TYPE.converter.index(): _sc.ConverterFormatter(),
 _SM_TYPE.tokenQuests.index(): _sc.TokenQuestsFormatter(),
 _SM_TYPE.notificationsCenter.index(): _sc.NCMessageFormatter(),
 _SM_TYPE.clanEvent.index(): _sc.ClanMessageFormatter(),
 _SM_TYPE.fortEvent.index(): _sc.StrongholdMessageFormatter(),
 _SM_TYPE.vehicleRented.index(): _sc.VehicleRentedFormatter(),
 _SM_TYPE.rentalsExpired.index(): _sc.RentalsExpiredFormatter(),
 _SM_TYPE.pmQuestBonus.index(): _sc.TokenQuestsFormatter(subFormatters=_PERSONAL_MISSIONS_SUB_FORMATTERS),
 _SM_TYPE.goodieRemoved.index(): _sc.GoodyRemovedFormatter(),
 _SM_TYPE.goodieDisabled.index(): _sc.GoodyDisabledFormatter(),
 _SM_TYPE.goodieEnabled.index(): _sc.GoodieEnabledFormatter(),
 _SM_TYPE.telecomOrderCreated.index(): _sc.TelecomReceivedInvoiceFormatter(),
 _SM_TYPE.telecomOrderUpdated.index(): _sc.TelecomStatusFormatter(),
 _SM_TYPE.telecomOrderDeleted.index(): _sc.TelecomRemovedInvoiceFormatter(),
 _SM_TYPE.prbVehicleKick.index(): _sc.PrbVehicleKickFormatter(),
 _SM_TYPE.prbVehicleKickFilter.index(): _sc.PrbVehicleKickFilterFormatter(),
 _SM_TYPE.vehicleGroupLocked.index(): _sc.RotationGroupLockFormatter(),
 _SM_TYPE.vehicleGroupUnlocked.index(): _sc.RotationGroupUnlockFormatter(),
 _SM_TYPE.rankedQuests.index(): _sc.RankedQuestFormatter(),
 _SM_TYPE.royaleQuests.index(): _sc.BRQuestsFormatter(),
 _SM_TYPE.bootcamp.index(): _sc.BootcampResultsFormatter(),
 _SM_TYPE.prbVehicleMaxSpgKick.index(): _sc.PrbVehicleMaxSpgKickFormatter(),
 _SM_TYPE.prbVehicleMaxFlamethrowerKick.index(): _sc.PrbVehicleMaxFlamethrowerKickFormatter(),
 _SM_TYPE.hangarQuests.index(): _sc.TokenQuestsFormatter(subFormatters=_HANGAR_QUESTS_SUB_FORMATTERS),
 _SM_TYPE.prbVehicleMaxScoutKick.index(): _sc.PrbVehicleMaxScoutKickFormatter(),
 _SM_TYPE.currencyUpdate.index(): _sc.CurrencyUpdateFormatter(),
 _SM_TYPE.personalMissionFailed.index(): _sc.PersonalMissionFailedFormatter(),
 _SM_TYPE.customizationChanged.index(): _sc.CustomizationChangedFormatter(),
 _SM_TYPE.progressiveReward.index(): _sc.ProgressiveRewardFormatter(),
 _SM_TYPE.sessionProgressRewards.index(): _sc.SessionProgressRewardsFormatter(),
 _SM_TYPE.piggyBankSmashed.index(): _sc.PiggyBankSmashedFormatter(),
 _SM_TYPE.blackMapRemoved.index(): _sc.BlackMapRemovedFormatter(),
 _SM_TYPE.excludedMapSlotKillSwitch.index(): _sc.ExcludedMapSlotKillSwitchFormatter(),
 _SM_TYPE.enhancementRemoved.index(): _sc.EnhancementRemovedFormatter(),
 _SM_TYPE.enhancementsWiped.index(): _sc.EnhancementsWipedFormatter(),
 _SM_TYPE.battlePassReward.index(): _sc.BattlePassRewardFormatter(),
 _SM_TYPE.battlePassBought.index(): _sc.BattlePassBoughtFormatter(),
 _SM_TYPE.battlePassGiftByOffer.index(): _sc.BattlePassGiftByOfferFormatter(),
 _SM_TYPE.battlePassReachedCap.index(): _sc.BattlePassReachedCapFormatter(),
 _SM_TYPE.battlePassCapReset.index(): _sc.SimpleFormatter('BattlePassCapResetMessage'),
 _SM_TYPE.battlePassStyleRecieved.index(): _sc.BattlePassStyleReceivedFormatter(),
 _SM_TYPE.battlePassSeasonEnd.index(): _sc.BattlePassSeasonEndFormatter(),
 _SM_TYPE.battlePassUseNonChapterPoints.index(): _sc.BattlePassFreePointsUsedFormatter(),
 _SM_TYPE.collectibleVehiclesUnlocked.index(): _sc.CollectibleVehiclesUnlockedFormatter(),
 _SM_TYPE.customizationProgress.index(): _sc.CustomizationProgressFormatter(),
 _SM_TYPE.dogTagsUnlockComponent.index(): _sc.DogTagComponentUnlockFormatter(),
 _SM_TYPE.dogTagsGradingChange.index(): _sc.DogTagComponentGradingFormatter(),
 _SM_TYPE.enhancementsWipedOnVehicles.index(): _sc.EnhancementsWipedOnVehiclesFormatter(),
 _SM_TYPE.prbWrongEnqueueDataKick.index(): _sc.PrbEventEnqueueDataFormatter(),
 _SM_TYPE.dedicationReward.index(): _sc.DedicationRewardFormatter(),
 _SM_TYPE.customizationProgressionChanged.index(): _sc.CustomizationProgressionChangedFormatter(),
 _SM_TYPE.wotPlusUnlocked.index(): _wotPlusFormatters.WotPlusUnlockedFormatter(),
 _SM_TYPE.premiumSubsUpdated.index(): _wotPlusFormatters.PremiumSubsUpdatedFormatter(),
 _SM_TYPE.wotPlusExpired.index(): _wotPlusFormatters.WotPlusExpiredFormatter(),
 _SM_TYPE.bonusExcludedMap.index(): _sc.SimpleFormatter('BonusExcludedMapAvailable'),
 _SM_TYPE.bonusExcludedMapPremium.index(): _sc.SimpleFormatter('BonusExcludedMapPremiumAvailable'),
 _SM_TYPE.wotPlusExcludedVehicleEnabled.index(): _sc.ExclusiveVehicleWotPlusFormatter(isEnabled=True),
 _SM_TYPE.wotPlusExcludedVehicleExpired.index(): _sc.ExclusiveVehicleWotPlusFormatter(isEnabled=False),
 _SM_TYPE.goldReserveIsFull.index(): _sc.SimpleFormatter('GoldReserveFullMessage'),
 _SM_TYPE.passiveXPNoTank.index(): _sc.SimpleFormatter('PassiveXPNoTankMessage'),
 _SM_TYPE.passiveXPIncompatibleCrewNewDay.index(): _sc.SimpleFormatter('PassiveXPIncompatibleCrewNewDayMessage'),
 _SM_TYPE.passiveXPIncompatibleCrew.index(): _wotPlusFormatters.PassiveXpIncompatibleCrewFormatter(),
 _SM_TYPE.passiveXPActivated.index(): _wotPlusFormatters.PassiveXpActivatedFormatter(),
 _SM_TYPE.passiveXPDeactivated.index(): _wotPlusFormatters.PassiveXpDeactivatedFormatter(),
 _SM_TYPE.passiveXPInvalidCrew.index(): _wotPlusFormatters.PassiveXpInvalidCrewFormatter(),
 _SM_TYPE.passiveXPSwitched.index(): _wotPlusFormatters.PassiveXpSwitchedFormatter(),
 _SM_TYPE.giftSystemMessage.index(): GiftSystemMessagesProxy(),
 _SM_TYPE.telecomMergeResults.index(): _sc.TelecomMergeResultsFormatter(),
 _SM_TYPE.epicSeasonEnd.index(): _sc.EpicSeasonEndFormatter(),
 _SM_TYPE.epicLevelUp.index(): _sc.EpicLevelUpFormatter(),
 _SM_TYPE.recertificationResetUsed.index(): _sc.RecertificationResetUsedFormatter(),
 _SM_TYPE.recertificationReset.index(): _sc.RecertificationResetFormatter(),
 _SM_TYPE.recertificationAvailability.index(): _sc.RecertificationAvailabilityFormatter(),
 _SM_TYPE.recertificationFinancial.index(): _sc.RecertificationFinancialFormatter(),
 _SM_TYPE.resourceWellOperation.index(): _sc.ResourceWellOperationFormatter(),
 _SM_TYPE.resourceWellReward.index(): _sc.ResourceWellRewardFormatter(),
 _SM_TYPE.resourceWellNoVehicles.index(): _sc.ResourceWellNoVehiclesFormatter(),
 _SM_TYPE.customization2dProgressionChanged.index(): _sc.Customization2DProgressionChangedFormatter(),
 _SM_TYPE.fairplay.index(): _sc.FairplayFormatter(),
 _SM_TYPE.collectionsItems.index(): _sc.CollectionsItemsFormatter(),
 _SM_TYPE.collectionsReward.index(): _sc.CollectionsRewardFormatter(),
 _SM_TYPE.earlyAccessCompensation.index(): _sc.EarlyAccessCompensationFormatter(),
 _SM_TYPE.earlyAccessVehicle.index(): _sc.EarlyAccessVehicleObtainFormatter(),
 _SM_TYPE.paragonsLevelRewardsReceived.index(): _sc.ParagonsLevelCompletedFormatter(),
 _SM_TYPE.paragonsCoinsGranted.index(): _sc.ParagonsCoinsGrantedFormatter(),
 _SM_TYPE.chatsUnlocked.index(): _sc.SimpleFormatter('ChatsUnlockedSysMessage')}

def initRegistrationFormatters():
    registerMessengerServerFormatter(_SM_TYPE.serverReboot.index(), _sc.ServerRebootFormatter())
    registerMessengerServerFormatter(_SM_TYPE.serverRebootCancelled.index(), _sc.ServerRebootCancelledFormatter())
    registerMessengerServerFormatter(_SM_TYPE.battleResults.index(), _sc.BattleResultsFormatter())
    registerMessengerServerFormatter(_SM_TYPE.invoiceReceived.index(), _sc.InvoiceReceivedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.adminTextMessage.index(), _sc.AdminMessageFormatter())
    registerMessengerServerFormatter(_SM_TYPE.accountTypeChanged.index(), _sc.AccountTypeChangedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.giftReceived.index(), _sc.GiftReceivedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.autoMaintenance.index(), _sc.AutoMaintenanceFormatter())
    registerMessengerServerFormatter(_SM_TYPE.premiumBought.index(), _sc.PremiumBoughtFormatter())
    registerMessengerServerFormatter(_SM_TYPE.premiumExtended.index(), _sc.PremiumExtendedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.premiumExpired.index(), _sc.PremiumExpiredFormatter())
    registerMessengerServerFormatter(_SM_TYPE.premiumChanged.index(), _sc.PremiumChangedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.prbArenaFinish.index(), _sc.PrebattleArenaFinishFormatter())
    registerMessengerServerFormatter(_SM_TYPE.prbKick.index(), _sc.PrebattleKickFormatter())
    registerMessengerServerFormatter(_SM_TYPE.prbDestruction.index(), _sc.PrebattleDestructionFormatter())
    registerMessengerServerFormatter(_SM_TYPE.vehicleCamouflageTimedOut.index(), _sc.VehCamouflageTimedOutFormatter())
    registerMessengerServerFormatter(_SM_TYPE.vehiclePlayerEmblemTimedOut.index(), _sc.VehEmblemTimedOutFormatter())
    registerMessengerServerFormatter(_SM_TYPE.vehiclePlayerInscriptionTimedOut.index(), _sc.VehInscriptionTimedOutFormatter())
    registerMessengerServerFormatter(_SM_TYPE.vehTypeLockExpired.index(), _sc.VehicleTypeLockExpired())
    registerMessengerServerFormatter(_SM_TYPE.serverDowntimeCompensation.index(), _sc.ServerDowntimeCompensation())
    registerMessengerServerFormatter(_SM_TYPE.achievementReceived.index(), _sc.AchievementFormatter())
    registerMessengerServerFormatter(_SM_TYPE.converter.index(), _sc.ConverterFormatter())
    registerMessengerServerFormatter(_SM_TYPE.tokenQuests.index(), _sc.TokenQuestsFormatter())
    registerMessengerServerFormatter(_SM_TYPE.notificationsCenter.index(), _sc.NCMessageFormatter())
    registerMessengerServerFormatter(_SM_TYPE.clanEvent.index(), _sc.ClanMessageFormatter())
    registerMessengerServerFormatter(_SM_TYPE.fortEvent.index(), _sc.StrongholdMessageFormatter())
    registerMessengerServerFormatter(_SM_TYPE.vehicleRented.index(), _sc.VehicleRentedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.rentalsExpired.index(), _sc.RentalsExpiredFormatter())
    registerMessengerServerFormatter(_SM_TYPE.pmQuestBonus.index(), _sc.TokenQuestsFormatter(subFormatters=_PERSONAL_MISSIONS_SUB_FORMATTERS))
    registerMessengerServerFormatter(_SM_TYPE.goodieRemoved.index(), _sc.GoodyRemovedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.goodieDisabled.index(), _sc.GoodyDisabledFormatter())
    registerMessengerServerFormatter(_SM_TYPE.goodieEnabled.index(), _sc.GoodieEnabledFormatter())
    registerMessengerServerFormatter(_SM_TYPE.telecomOrderCreated.index(), _sc.TelecomReceivedInvoiceFormatter())
    registerMessengerServerFormatter(_SM_TYPE.telecomOrderUpdated.index(), _sc.TelecomStatusFormatter())
    registerMessengerServerFormatter(_SM_TYPE.telecomOrderDeleted.index(), _sc.TelecomRemovedInvoiceFormatter())
    registerMessengerServerFormatter(_SM_TYPE.prbVehicleKick.index(), _sc.PrbVehicleKickFormatter())
    registerMessengerServerFormatter(_SM_TYPE.prbVehicleKickFilter.index(), _sc.PrbVehicleKickFilterFormatter())
    registerMessengerServerFormatter(_SM_TYPE.vehicleGroupLocked.index(), _sc.RotationGroupLockFormatter())
    registerMessengerServerFormatter(_SM_TYPE.vehicleGroupUnlocked.index(), _sc.RotationGroupUnlockFormatter())
    registerMessengerServerFormatter(_SM_TYPE.rankedQuests.index(), _sc.RankedQuestFormatter())
    registerMessengerServerFormatter(_SM_TYPE.royaleQuests.index(), _sc.BRQuestsFormatter())
    registerMessengerServerFormatter(_SM_TYPE.bootcamp.index(), _sc.BootcampResultsFormatter())
    registerMessengerServerFormatter(_SM_TYPE.prbVehicleMaxSpgKick.index(), _sc.PrbVehicleMaxSpgKickFormatter())
    registerMessengerServerFormatter(_SM_TYPE.prbVehicleMaxFlamethrowerKick.index(), _sc.PrbVehicleMaxFlamethrowerKickFormatter())
    registerMessengerServerFormatter(_SM_TYPE.hangarQuests.index(), _sc.TokenQuestsFormatter(subFormatters=_HANGAR_QUESTS_SUB_FORMATTERS))
    registerMessengerServerFormatter(_SM_TYPE.prbVehicleMaxScoutKick.index(), _sc.PrbVehicleMaxScoutKickFormatter())
    registerMessengerServerFormatter(_SM_TYPE.currencyUpdate.index(), _sc.CurrencyUpdateFormatter())
    registerMessengerServerFormatter(_SM_TYPE.personalMissionFailed.index(), _sc.PersonalMissionFailedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.customizationChanged.index(), _sc.CustomizationChangedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.progressiveReward.index(), _sc.ProgressiveRewardFormatter())
    registerMessengerServerFormatter(_SM_TYPE.sessionProgressRewards.index(), _sc.SessionProgressRewardsFormatter())
    registerMessengerServerFormatter(_SM_TYPE.piggyBankSmashed.index(), _sc.PiggyBankSmashedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.blackMapRemoved.index(), _sc.BlackMapRemovedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.excludedMapSlotKillSwitch.index(), _sc.ExcludedMapSlotKillSwitchFormatter())
    registerMessengerServerFormatter(_SM_TYPE.enhancementRemoved.index(), _sc.EnhancementRemovedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.enhancementsWiped.index(), _sc.EnhancementsWipedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.battlePassReward.index(), _sc.BattlePassRewardFormatter())
    registerMessengerServerFormatter(_SM_TYPE.battlePassBought.index(), _sc.BattlePassBoughtFormatter())
    registerMessengerServerFormatter(_SM_TYPE.battlePassGiftByOffer.index(), _sc.BattlePassGiftByOfferFormatter())
    registerMessengerServerFormatter(_SM_TYPE.battlePassReachedCap.index(), _sc.BattlePassReachedCapFormatter())
    registerMessengerServerFormatter(_SM_TYPE.battlePassCapReset.index(), _sc.SimpleFormatter('BattlePassCapResetMessage'))
    registerMessengerServerFormatter(_SM_TYPE.battlePassStyleRecieved.index(), _sc.BattlePassStyleReceivedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.battlePassSeasonEnd.index(), _sc.BattlePassSeasonEndFormatter())
    registerMessengerServerFormatter(_SM_TYPE.battlePassUseNonChapterPoints.index(), _sc.BattlePassFreePointsUsedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.collectibleVehiclesUnlocked.index(), _sc.CollectibleVehiclesUnlockedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.customizationProgress.index(), _sc.CustomizationProgressFormatter())
    registerMessengerServerFormatter(_SM_TYPE.dogTagsUnlockComponent.index(), _sc.DogTagComponentUnlockFormatter())
    registerMessengerServerFormatter(_SM_TYPE.dogTagsGradingChange.index(), _sc.DogTagComponentGradingFormatter())
    registerMessengerServerFormatter(_SM_TYPE.enhancementsWipedOnVehicles.index(), _sc.EnhancementsWipedOnVehiclesFormatter())
    registerMessengerServerFormatter(_SM_TYPE.prbWrongEnqueueDataKick.index(), _sc.PrbEventEnqueueDataFormatter())
    registerMessengerServerFormatter(_SM_TYPE.dedicationReward.index(), _sc.DedicationRewardFormatter())
    registerMessengerServerFormatter(_SM_TYPE.customizationProgressionChanged.index(), _sc.CustomizationProgressionChangedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.wotPlusUnlocked.index(), _wotPlusFormatters.WotPlusUnlockedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.passiveXPActivated.index(), _wotPlusFormatters.PassiveXpActivatedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.passiveXPDeactivated.index(), _wotPlusFormatters.PassiveXpDeactivatedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.passiveXPInvalidCrew.index(), _wotPlusFormatters.PassiveXpInvalidCrewFormatter())
    registerMessengerServerFormatter(_SM_TYPE.passiveXPSwitched.index(), _wotPlusFormatters.PassiveXpSwitchedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.premiumSubsUpdated.index(), _wotPlusFormatters.PremiumSubsUpdatedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.wotPlusExcludedVehicleEnabled.index(), _sc.ExclusiveVehicleWotPlusFormatter(isEnabled=True))
    registerMessengerServerFormatter(_SM_TYPE.wotPlusExcludedVehicleExpired.index(), _sc.ExclusiveVehicleWotPlusFormatter(isEnabled=False))
    registerMessengerServerFormatter(_SM_TYPE.wotPlusExpired.index(), _wotPlusFormatters.WotPlusExpiredFormatter())
    registerMessengerServerFormatter(_SM_TYPE.bonusExcludedMap.index(), _sc.SimpleFormatter('BonusExcludedMapAvailable'))
    registerMessengerServerFormatter(_SM_TYPE.bonusExcludedMapPremium.index(), _sc.SimpleFormatter('BonusExcludedMapPremiumAvailable'))
    registerMessengerServerFormatter(_SM_TYPE.goldReserveIsFull.index(), _sc.SimpleFormatter('GoldReserveFullMessage'))
    registerMessengerServerFormatter(_SM_TYPE.passiveXPNoTank.index(), _sc.SimpleFormatter('PassiveXPNoTankMessage'))
    registerMessengerServerFormatter(_SM_TYPE.passiveXPIncompatibleCrewNewDay.index(), _sc.SimpleFormatter('PassiveXPIncompatibleCrewNewDayMessage'))
    registerMessengerServerFormatter(_SM_TYPE.passiveXPIncompatibleCrew.index(), _wotPlusFormatters.PassiveXpIncompatibleCrewFormatter())
    registerMessengerServerFormatter(_SM_TYPE.giftSystemMessage.index(), GiftSystemMessagesProxy())
    registerMessengerServerFormatter(_SM_TYPE.telecomMergeResults.index(), _sc.TelecomMergeResultsFormatter())
    registerMessengerServerFormatter(_SM_TYPE.epicSeasonEnd.index(), _sc.EpicSeasonEndFormatter())
    registerMessengerServerFormatter(_SM_TYPE.epicLevelUp.index(), _sc.EpicLevelUpFormatter())
    registerMessengerServerFormatter(_SM_TYPE.recertificationResetUsed.index(), _sc.RecertificationResetUsedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.recertificationReset.index(), _sc.RecertificationResetFormatter())
    registerMessengerServerFormatter(_SM_TYPE.recertificationAvailability.index(), _sc.RecertificationAvailabilityFormatter())
    registerMessengerServerFormatter(_SM_TYPE.recertificationFinancial.index(), _sc.RecertificationFinancialFormatter())
    registerMessengerServerFormatter(_SM_TYPE.resourceWellOperation.index(), _sc.ResourceWellOperationFormatter())
    registerMessengerServerFormatter(_SM_TYPE.resourceWellReward.index(), _sc.ResourceWellRewardFormatter())
    registerMessengerServerFormatter(_SM_TYPE.resourceWellNoVehicles.index(), _sc.ResourceWellNoVehiclesFormatter())
    registerMessengerServerFormatter(_SM_TYPE.customization2dProgressionChanged.index(), _sc.Customization2DProgressionChangedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.fairplay.index(), _sc.FairplayFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.SYS_MSG_TYPE, _sc.ClientSysMessageFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.PREMIUM_ACCOUNT_EXPIRY_MSG, _sc.PremiumAccountExpiryFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.AOGAS_NOTIFY_TYPE, _sc.AOGASNotifyFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.ACTION_NOTIFY_TYPE, _sc.ActionNotificationFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.KOREA_PARENTAL_CONTROL_TYPE, _sc.KoreaParentalControlFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.TECH_TREE_ACTION_DISCOUNT, _sc.TechTreeActionDiscountFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.BLUEPRINTS_CONVERT_SALE, _sc.BlueprintsConvertSaleFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.MAPBOX_PROGRESSION_REWARD, _sc.MapboxRewardReceivedFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.MAPBOX_EVENT_ENDED, _sc.MapboxEndedFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.MAPBOX_EVENT_STARTED, _sc.MapboxStartedFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.BATTLE_MATTERS_TOKEN_AWARD, _sc.BattleMattersTokenAward())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.MAPBOX_SURVEY_AVAILABLE, _sc.MapboxSurveyAvailableFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.BATTLE_MATTERS_BATTLE_AWARD, token_quest_subformatters.BattleMattersClientAwardsFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_FEATURE_DISABLED, _sc.SimpleFormatter('WotPlusDisabled'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_FEATURE_ENABLED, _sc.SimpleFormatter('WotPlusEnabled'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_FREE_DEMOUNT_ENABLED, _sc.SimpleFormatter('WotPlusFreeDemountUnlockMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_FREE_DEMOUNT_DISABLED, _sc.SimpleFormatter('WotPlusFreeDemountExpireMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_GOLDRESERVE_ENABLED, _sc.SimpleFormatter('GoldReserveEnabledMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_GOLDRESERVE_DISABLED, _sc.SimpleFormatter('GoldReserveDisabledMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_PASSIVEXP_ENABLED, _sc.SimpleFormatter('PassiveXpEnabledMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_PASSIVEXP_DISABLED, _sc.SimpleFormatter('PassiveXpDisabledMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_EXCLUSIVE_VEHICLE_ENABLED, _sc.ExclusiveVehicleWotPlusFormatter(isEnabled=True))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_EXCLUSIVE_VEHICLE_DISABLED, _sc.ExclusiveVehicleWotPlusFormatter(isEnabled=False))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.INTEGRATED_AUCTION_RESULT, _sc.IntegratedAuctionResultFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.BONUS_EXCLUDED_MAP_ENABLED, _sc.SimpleFormatter('BonusExcludedMapAvailable'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.BONUS_EXCLUDED_MAP_DISABLED, _sc.SimpleFormatter('BonusExcludedMapUnavailable'))
    registerMessengerServerFormatter(_SM_TYPE.collectionsItems.index(), _sc.CollectionsItemsFormatter())
    registerMessengerServerFormatter(_SM_TYPE.collectionsReward.index(), _sc.CollectionsRewardFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.ACHIEVEMENTS20_SM_TYPE, _sc.AchievementsSMFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_DAILY_ATTENDANCES_ENABLED, _sc.SimpleFormatter('DailyAttendancesEnabledMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_DAILY_ATTENDANCES_DISABLED, _sc.SimpleFormatter('DailyAttendancesDisabledMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_DAILY_QUESTS_EXTRA_REWARDS_ENABLED, _sc.SimpleFormatter('DailyQuestsExtraRewardsEnabledMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_DAILY_QUESTS_EXTRA_REWARDS_DISABLED, _sc.SimpleFormatter('DailyQuestsExtraRewardsDisabledMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_TEAM_CREDITS_BONUS_ENABLED, _sc.SimpleFormatter('TeamCreditsBonusEnabledMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.WOTPLUS_TEAM_CREDITS_BONUS_DISABLED, _sc.SimpleFormatter('TeamCreditsBonusDisabledMessage'))
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.PREMIUM_SUBS_RECEIVED_FROM_INVOICE, _wotPlusFormatters.PremiumSubsReceivedFromInvoiceFormatter())
    registerMessengerServerFormatter(_SM_TYPE.earlyAccessCompensation.index(), _sc.EarlyAccessCompensationFormatter())
    registerMessengerServerFormatter(_SM_TYPE.earlyAccessVehicle.index(), _sc.EarlyAccessVehicleObtainFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.PM3_CAMPAIGN_COMPLETED_PERFECT, _sc.PM3CampaignCompletedPerfect())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.PARAGONS_SM_TYPE, _sc.ParagonsFormatter())
    registerMessengerServerFormatter(_SM_TYPE.paragonsLevelRewardsReceived.index(), _sc.ParagonsLevelCompletedFormatter())
    registerMessengerServerFormatter(_SM_TYPE.paragonsCoinsGranted.index(), _sc.ParagonsCoinsGrantedFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.GF_SM_TYPE, _sc.GFSMFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.LIMITED_UI_CONTENT_UNLOCKED, _sc.LimitedUIContentUnlockedFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.LIMITED_UI_PLATOON_LOCKED, _sc.LimitedUIPlatoonLockedFormatter())
    registerMessengerClientFormatter(SCH_CLIENT_MSG_TYPE.STALL_RECEIPT, _sc.StallPurchaseReceiptMessageFormatter())
    registerMessengerServerFormatter(_SM_TYPE.chatsUnlocked.index(), _sc.SimpleFormatter('ChatsUnlockedSysMessage'))
