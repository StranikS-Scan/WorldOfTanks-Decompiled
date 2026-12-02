# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/messenger/__init__.py
from __future__ import absolute_import
from gui.shared.gui_items.loot_box import NewYearLootBoxes
from gui.shared.system_factory import registerTokenQuestsSubFormatters, registerMessengerServerFormatter, registerMessengerClientFormatter, registerLootBoxSystemFormatter
from chat_shared import SYS_MESSAGE_TYPE as _SM_TYPE
from helpers import dependency
from holiday_ops.messenger.formatters.service_channel import HOErrorNotificationFormatter, HOEventFormatter, HOResourcesConvertedFormatter, HOCelebrityGuestQuestRewardFormatter, HOCollectingFormatter, HOCurrencyFinancialOperationFormatter, HOCollectionRewardFormatter, HOSackBoughtFormatter, HOBattleResultsFormatter, HOInvoiceReceivedFormatter, MasteryPurchasedFormatter, HOTokenQuestsFormatter, SackBundleRewardsFormatter, HOLootBoxSystemAchievesFormatter
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops.messenger.formatters.token_quest_subformatters import HOLevelUpRewardFormatter, HOPiggyBankRewardFormatter, ChallengeProgressionRewardFormatter
from holiday_ops.messenger.m_constants import SCH_CLIENT_MSG_TYPE as _MSG

def _isHOLootBoxEvent(eventName):
    return False if eventName != NewYearLootBoxes.PREMIUM else dependency.instance(IHolidayOpsController).isEnabled()


def registerHOFormatters():
    registerTokenQuestsSubFormatters([HOLevelUpRewardFormatter(), HOPiggyBankRewardFormatter(), ChallengeProgressionRewardFormatter()])
    _MSG.inject(__name__)
    registerMessengerServerFormatter(_SM_TYPE.hoErrorNotification.index(), HOErrorNotificationFormatter())
    registerMessengerServerFormatter(_SM_TYPE.battleResults.index(), HOBattleResultsFormatter(), True)
    registerMessengerServerFormatter(_SM_TYPE.invoiceReceived.index(), HOInvoiceReceivedFormatter(), True)
    registerMessengerServerFormatter(_SM_TYPE.tokenQuests.index(), HOTokenQuestsFormatter(), True)
    registerMessengerClientFormatter(_MSG.HO_EVENT_BUTTON_MESSAGE, HOEventFormatter())
    registerMessengerClientFormatter(_MSG.HO_RESOURCES_CONVERTED_MESSAGE, HOResourcesConvertedFormatter())
    registerMessengerClientFormatter(_MSG.HO_GUEST_QUEST_COMPLETED_MESSAGE, HOCelebrityGuestQuestRewardFormatter())
    registerMessengerClientFormatter(_MSG.HO_COLLECTING_MESSAGE, HOCollectingFormatter())
    registerMessengerClientFormatter(_MSG.HO_COLLECTION_REWARD_MESSAGE, HOCollectionRewardFormatter())
    registerMessengerClientFormatter(_MSG.HO_SACK_BOUGHT_MESSAGE, HOSackBoughtFormatter())
    registerMessengerClientFormatter(_MSG.SACK_BUNDLE_REWARDS_MESSAGE, SackBundleRewardsFormatter())
    registerMessengerClientFormatter(_MSG.HO_CURRENCY_FINANCIAL_OPERATION_MESSAGE, HOCurrencyFinancialOperationFormatter())
    registerMessengerClientFormatter(_MSG.MASTERY_PURCHASED_MESSAGE, MasteryPurchasedFormatter())
    registerLootBoxSystemFormatter(_isHOLootBoxEvent, HOLootBoxSystemAchievesFormatter)
