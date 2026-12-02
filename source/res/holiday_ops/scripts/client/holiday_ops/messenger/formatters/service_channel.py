# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/messenger/formatters/service_channel.py
from __future__ import absolute_import
import typing
from gui import makeHtmlString
from gui.impl import backport
from gui.impl.gen import R
from gui.pet_system.pet_item_helper import PetItem
from gui.server_events.bonuses import getMergedBonusesFromDicts, CustomizationsBonus, VehiclesBonus, PetsBonus
from gui.shared.formatters import getBWFormatter, text_styles
from gui.shared.money import Currency
from gui.shared.notifications import NotificationPriorityLevel, NotificationGuiSettings
from helpers import dependency
from holiday_ops.bonuses import EconomicBonusHelper, toPrettySingleBonusValue
from holiday_ops.gui.ho_constants import TOY_COLLECTIONS, GuestQuestTokenActionType, GuestsQuestsTokens, TOY_PREFIX
from holiday_ops.gui.impl.lobby.challenge.helper import getMasteryBonus
from holiday_ops.gui.server_events.events_constants import CELEBRITY_QUESTS_PREFIX, CELEBRITY_MARATHON_PREFIX
from holiday_ops.gui.server_events.recruit_helper import getHORecruitInfo
from holiday_ops.helpers.celebrity_quests_helpers import GuestsQuestsConfigHelper, getSackOwnerLevel, getRewardCelebrityQuests
from holiday_ops.helpers.gift_machine_helper import getCoinToken
from holiday_ops.messenger.m_constants import SCH_CLIENT_MSG_TYPE
from holiday_ops.skeletons.game_control import ICelebritySceneController
from holiday_ops.variadic_discount import VariadicDiscount
from holiday_ops_common.ho_chat_shared import HO_ERROR_TYPE
from holiday_ops_common.ho_constants import TOKEN_VARIADIC_DISCOUNT_PREFIX, CelebrityQuestTokenParts, HOCurrency, MASTERY_CHALLENGE_DISCOUNT_TOKEN
from holiday_ops_common.items import collectibles
from items import ITEM_TYPES as I_T, vehicles as vehicles_core
from items.tankmen import RECRUIT_TMAN_TOKEN_PREFIX
from messenger import g_settings
from messenger.formatters.service_channel import QuestAchievesFormatter, LootBoxSystemAchievesFormatter, ServiceChannelFormatter, ClientSysMessageFormatter, _extendCustomizationData, _getAchievementsFromQuestData, BattleResultsFormatter, InvoiceReceivedFormatter, TokenQuestsFormatter
from messenger.formatters.service_channel_helpers import MessageData, EOL
from shared_utils import first
if typing.TYPE_CHECKING:
    from typing import Dict, List
_RESOURCES_ORDER = ('ny_crystal', 'ny_emerald', 'ny_amber', 'ny_iron')
_ECONOMIC_BONUS_ORDER = ('creditsFactor', 'xpFactor', 'tankmenXPFactor', 'freeXPFactor')

def _getEconomicBonusSortOrder(bonusItem):
    bonusID = bonusItem[0]
    return _ECONOMIC_BONUS_ORDER.index(bonusID) if bonusID in _ECONOMIC_BONUS_ORDER else len(_ECONOMIC_BONUS_ORDER)


def _getToys(data):
    return {k:data.get(k, {}) for k in TOY_COLLECTIONS}


class HOResourcesConvertedFormatter(ServiceChannelFormatter):
    __TEMPLATE = 'resourcesConvertedMessage'

    def format(self, message, auxData):
        exchangeType = auxData.get('exchangeType', 'increase')
        convertingResources = R.strings.system_messages.holidayOps.convertingResources
        ctx = {'header': backport.text(convertingResources.dyn(exchangeType).title()),
         'text': backport.text(convertingResources.dyn(exchangeType).message(), value=auxData.get('value'))}
        data = {'icon': auxData.get('resourceType')}
        formatted = g_settings.msgTemplates.format(self.__TEMPLATE, ctx, data=data)
        settings = self._getGuiSettings(message, self.__TEMPLATE)
        return [MessageData(formatted, settings)]


class HOCurrencyFinancialOperationFormatter(ServiceChannelFormatter):
    __TEMPLATE = 'currencyFinancialOperationMessage'

    def format(self, message, auxData):
        ctx = {'itemBought': auxData.get('itemBought', ''),
         'spent': backport.text(R.strings.system_messages.holidayOps.financialOperation.spent(), count=auxData.get('price', 0))}
        data = {'icon': auxData.get('resourceType', HOCurrency.CRYSTAL)}
        formatted = g_settings.msgTemplates.format(self.__TEMPLATE, ctx=ctx, data=data)
        settings = self._getGuiSettings(message, self.__TEMPLATE)
        return [MessageData(formatted, settings)]


class HOCollectionRewardFormatter(ServiceChannelFormatter):
    __TEMPLATE = 'InformationHeaderSysMessage'

    def format(self, message, auxData):
        rows = []
        rewards = HOQuestAchievesFormatter.formatQuestAchieves(auxData, asBattleFormatter=False, processCustomizations=True, processTokens=False)
        rows.append(rewards)
        ctx = {'header': backport.text(R.strings.system_messages.holidayOps.marketplace.rewards.header()),
         'text': '<br/>'.join(rows)}
        formatted = g_settings.msgTemplates.format(self.__TEMPLATE, ctx=ctx)
        settings = self._getGuiSettings(message, self.__TEMPLATE, priorityLevel=NotificationPriorityLevel.MEDIUM)
        return [MessageData(formatted, settings)]


class HOCelebrityGuestQuestRewardFormatter(ServiceChannelFormatter):
    _TEMPLATE_NAME = 'InformationHeaderSysMessage'

    def format(self, message, *auxData):
        if auxData and auxData[0]:
            templateName = self._TEMPLATE_NAME
            data = auxData[0]
            ctx = HOGuestQuestCompletedFormatter.formatRewards(data)
            formatted = g_settings.msgTemplates.format(templateName, ctx=ctx)
            settings = self._getGuiSettings(message, templateName, priorityLevel=NotificationPriorityLevel.LOW)
            return [MessageData(formatted, settings)]
        else:
            return [MessageData(None, None)]

    def __getPriorityLevel(self, data):
        guestName = data.get('guestName', None)
        if guestName is not None:
            questIndex = data.get('questIndex', 0)
            questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(guestName)
            quest = questsHolder.getQuestByQuestIndex(questIndex)
            if GuestsQuestsConfigHelper.getQuestActionToken(quest, GuestQuestTokenActionType.STORY):
                return NotificationPriorityLevel.LOW
        return NotificationPriorityLevel.MEDIUM


class HOCollectingFormatter(ServiceChannelFormatter):
    __TEMPLATE = 'resourceCollectingMessage'

    def format(self, message, auxData):
        resources = auxData.get('resources', {})
        resourcesStr = []
        msg = R.strings.system_messages.holidayOps
        for resource in _RESOURCES_ORDER:
            resourcesStr.append(backport.text(msg.resources.dyn(resource)(), count=resources[resource]))

        ctx = {'header': backport.text(msg.collectingResources.header()),
         'text': '\n'.join(resourcesStr)}
        formatted = g_settings.msgTemplates.format(self.__TEMPLATE, ctx)
        settings = self._getGuiSettings(message, self.__TEMPLATE)
        return [MessageData(formatted, settings)]


class HOErrorNotificationFormatter(ServiceChannelFormatter):
    __TEMPLATE = 'ErrorSimpleSysMessage'

    def format(self, message, *args):
        if not message:
            return [MessageData(None, None)]
        else:
            rBase = R.strings.system_messages.holidayOps.errorTypes
            errorTypeStr = HO_ERROR_TYPE[message.data]
            if errorTypeStr is not None:
                errorTypeStr = errorTypeStr.name()
            messageStr = rBase.dyn(errorTypeStr)
            ctx = {'text': backport.text(messageStr()) if messageStr else errorTypeStr}
            formatted = g_settings.msgTemplates.format(self.__TEMPLATE, ctx)
            return [MessageData(formatted, self._getGuiSettings(message, self.__TEMPLATE))]


class HOSackBoughtFormatter(ServiceChannelFormatter):
    __TEMPLATE_CREDITS = 'sackBoughtCreditMessage'
    __TEMPLATE_GOLD = 'sackBoughtGoldMessage'

    def format(self, message, auxData):
        sackBought = R.strings.system_messages.holidayOps.sack.bought
        bought = R.strings.system_messages.holidayOps.bought
        setName = backport.text(sackBought.dyn('level{}'.format(getSackOwnerLevel() + 1))())
        if Currency.CREDITS in message:
            count = message.get(Currency.CREDITS, 0)
            currency = Currency.CREDITS
            template = self.__TEMPLATE_CREDITS
        else:
            count = message.get(Currency.GOLD, 0)
            currency = Currency.GOLD
            template = self.__TEMPLATE_GOLD
        ctx = {'body': backport.text(sackBought.body(), setName=setName),
         'currency': backport.text(bought.dyn(currency)(), count=count)}
        formatted = g_settings.msgTemplates.format(template, ctx)
        settings = self._getGuiSettings(message, template)
        return [MessageData(formatted, settings)]


class SackBundleRewardsFormatter(ServiceChannelFormatter):
    __TEMPLATE = 'sackBundleRewardsMessage'

    def format(self, message, auxData):
        rewards = auxData.get('rewards', {})
        rows = []
        rewardList = HOQuestAchievesFormatter.formatQuestAchieves(rewards, asBattleFormatter=False, processCustomizations=True, processTokens=False)
        if rewardList:
            rows.append(rewardList)
        result = '<br/>'.join(rows) if any(rows) else ''
        formatted = g_settings.msgTemplates.format(self.__TEMPLATE, ctx={'title': backport.text(R.strings.holiday_ops.systemMessage.sackBundleRewardsMessage.header()),
         'rewards': result})
        settings = self._getGuiSettings(message, self.__TEMPLATE)
        return [MessageData(formatted, settings)]


class HOEventFormatter(ClientSysMessageFormatter):

    def _getGuiSettings(self, data, key=None, priorityLevel=None, groupID=None):
        if isinstance(data, tuple) and data:
            auxData = data[0][:]
            if len(data[0]) > 1 and priorityLevel is None:
                priorityLevel = data[0][1]
        else:
            auxData = []
        if priorityLevel is None:
            priorityLevel = g_settings.msgTemplates.priority(key)
        if groupID is None:
            groupID = g_settings.msgTemplates.groupID(key)
        return NotificationGuiSettings(self.isNotify(), priorityLevel=priorityLevel, auxData=auxData, groupID=groupID, messageSubtype=SCH_CLIENT_MSG_TYPE.HO_EVENT_BUTTON_MESSAGE)


class HOGFSMFormatter(ClientSysMessageFormatter):

    def format(self, message, *args):
        data = message.get('data')
        template = message.get('template')
        notificationGuiSettings = message.get('notificationGuiSettings', {})
        formatted = g_settings.msgTemplates.format(template, data={'linkageData': data})
        guiSettings = self._getGuiSettings(message, template, priorityLevel=data.get('priority'))
        for key, value in notificationGuiSettings.items():
            setattr(guiSettings, key, value)

        return [MessageData(formatted, guiSettings)]


class HOGuestQuestCompletedFormatter(object):

    @classmethod
    def formatRewards(cls, data):
        from holiday_ops.gui.impl.lobby.helpers.ho_bonus_packer import getHOCelebrityGuestRewardBonuses
        guestName = data.get('guestName', None)
        questIndex = data.get('questIndex', 0)
        if guestName is None:
            return {}
        else:
            guestQuestsCompleted = R.strings.holiday_ops.systemMessage.challenge.guestQuestsCompleted
            guest = backport.text(guestQuestsCompleted.guest.dyn(guestName)())
            header = backport.text(guestQuestsCompleted.title(), guest=guest)
            questsHolder = GuestsQuestsConfigHelper.getHOQuestsByGuest(guestName)
            quest = questsHolder.getQuestByQuestIndex(questIndex)
            bonuses = quest.getQuestRewards()
            GuestsQuestsConfigHelper.getQuestActionToken(quest, GuestQuestTokenActionType.STORY)
            rows = []
            rewards = HOQuestAchievesFormatter.formatQuestAchieves(bonuses, False, processCustomizations=True, processTokens=False)
            if rewards:
                rows.append(rewards)
            excludeTokensChecker = lambda tID: tID not in GuestsQuestsTokens.ECONOMIC_GUESTS_TOKENS
            onlyTokens = {'tokens': bonuses.get('tokens', {})}
            economicRewards = getHOCelebrityGuestRewardBonuses(onlyTokens, excludeTokensChecker=excludeTokensChecker)
            multiplier = sum((int(bonus.getValue()) for bonus, _ in economicRewards))
            if multiplier:
                dependencies = GuestsQuestsTokens.getGuestCompletedTokenName(guestName)
                bonuses = EconomicBonusHelper.getBonusesDataByToken(dependencies, questIndex)
                bonusRow = guestQuestsCompleted.bonus
                sortedBonuses = sorted(bonuses.items(), key=_getEconomicBonusSortOrder)
                for bonusID, value in sortedBonuses:
                    bonusName = backport.text(guestQuestsCompleted.bonus.dyn(bonusID)())
                    bonusLabel = backport.text(bonusRow(), bonusName=bonusName, value=toPrettySingleBonusValue(value))
                    rows.append(bonusLabel)

            message = makeHtmlString('html_templates:system_messages/guestQuestRewards', 'rewards', ctx={'message': '<br/>'.join(rows)})
            return {'text': message,
             'header': header}


class HOBattleResultsFormatter(BattleResultsFormatter):
    __celebritySceneController = dependency.descriptor(ICelebritySceneController)

    def _getAdditionalBonusValue(self, detailedRewards, bonusName):
        return detailedRewards.get('ho_battle', {}).get(bonusName, 0)

    def getCelebrityMasteryRewardMessage(self, fullRewardRawBonuses, message):
        mergedFullRewardBonuses = getMergedBonusesFromDicts(fullRewardRawBonuses)
        fullRewards = [HOChallengeAchievesFormatter.formatQuestAchieves(mergedFullRewardBonuses, asBattleFormatter=False)]
        totalQuests = self.__celebritySceneController.questsCount
        fullyCompletedQuestsCount = self.__celebritySceneController.fullyCompletedQuestsCount
        resShortCut = R.strings.system_messages.holidayOps.celebrityChallenge.fullQuestReward
        if totalQuests == fullyCompletedQuestsCount:
            title = backport.text(resShortCut.final.title())
        else:
            title = backport.text(resShortCut.title(), count=fullyCompletedQuestsCount, total=totalQuests)
        templateName = 'celebrityReward'
        result = '<br/>'.join(fullRewards) if any(fullRewards) else ''
        formatted = g_settings.msgTemplates.format(templateName, ctx={'title': title,
         'rewards': result})
        settings = self._getGuiSettings(message, templateName, NotificationPriorityLevel.LOW)
        return MessageData(formatted, settings)

    def getCelebrityRewardsMessages(self, message):
        templateName = 'tokenQuests'
        messages = []
        completedQuestIDs = message.data.get('completedQuestIDs', set())
        if completedQuestIDs is not None:
            allCelebrityQuests = getRewardCelebrityQuests()
            fullRewardCelebrityQuests = getRewardCelebrityQuests(fullReward=True)
            rawBonuses = []
            fullRewardRawBonuses = []
            for qID in completedQuestIDs:
                if qID.startswith(CELEBRITY_QUESTS_PREFIX) and qID in allCelebrityQuests:
                    rawBonuses.append(message.data.get('detailedRewards', {}).get(qID, {}))
                if qID.startswith(CELEBRITY_QUESTS_PREFIX) and qID in fullRewardCelebrityQuests:
                    fullRewardRawBonuses.append(message.data.get('detailedRewards', {}).get(qID, {}))

            mergedBonuses = getMergedBonusesFromDicts(rawBonuses)
            rewards = [HOChallengeAchievesFormatter.formatQuestAchieves(mergedBonuses, asBattleFormatter=False)]
            result = '<br/>'.join(rewards) if any(rewards) else ''
            if result:
                formatted = g_settings.msgTemplates.format(templateName, ctx={'achieves': result})
                settings = self._getGuiSettings(message, templateName, NotificationPriorityLevel.LOW)
                messages.append(MessageData(formatted, settings))
            if fullRewardRawBonuses:
                messages.append(self.getCelebrityMasteryRewardMessage(fullRewardRawBonuses, message))
        return messages

    def _formatMessages(self, message, arenaType, arenaCreateTime):
        messages = super(HOBattleResultsFormatter, self)._formatMessages(message, arenaType, arenaCreateTime)
        battleResults = message.data
        for quest in battleResults.get('detailedRewards', {}).keys():
            if quest.startswith(CELEBRITY_QUESTS_PREFIX) or quest.startswith(CELEBRITY_MARATHON_PREFIX):
                messages.extend(self.getCelebrityRewardsMessages(message))
                break

        return messages


class HOInvoiceReceivedFormatter(InvoiceReceivedFormatter):

    def _composeOperations(self, data):
        operations = super(HOInvoiceReceivedFormatter, self)._composeOperations(data)
        dataEx = data.get('data', {})
        if not dataEx:
            return None
        else:
            toys = _getToys(dataEx)
            toysStr = self.getToysString(toys)
            if toysStr:
                operations.append(toysStr)
            return operations

    @classmethod
    def getToysString(cls, data):
        accrued = {}
        debited = {}
        result = []
        for year, slots in data.items():
            toyCollection = collectibles.g_cache[year[:4]].toys
            for slotData in slots.values():
                for toyID, toyCount in slotData.items():
                    toyDescr = toyCollection.get(toyID)
                    if toyDescr:
                        toyDescrID = toyDescr.id
                        operation = accrued if toyCount > 0 else debited
                        toyTypeCount = operation.setdefault(toyDescrID, 0)
                        operation[toyDescrID] = toyTypeCount + toyCount

        if accrued:
            result.append(cls.__packToys(accrued, 'toysAccruedInvoiceReceived'))
        if debited:
            result.append(cls.__packToys(debited, 'toysDebitedInvoiceReceived'))
        return EOL.join(result)

    @staticmethod
    def __packToys(data, template):
        typesStrings = []
        for toyID, toyCount in data.items():
            toy = TOY_PREFIX + str(toyID)
            name = backport.text(R.strings.toys.decorations.dyn(toy).name())
            if abs(toyCount) == 1:
                typesStrings.append(backport.text(R.strings.menu.quote(), string=name))
            typesStrings.append(backport.text(R.strings.messenger.serviceChannelMessages.invoiceReceived.toyTypeWrapper(), name=name, count=abs(toyCount)))

        return g_settings.htmlTemplates.format(template, {'toysList': ', '.join(typesStrings)})


class HOTokenQuestsFormatter(TokenQuestsFormatter):

    def __init__(self, subFormatters=()):
        super(HOTokenQuestsFormatter, self).__init__(subFormatters)
        self._achievesFormatter = HOQuestAchievesFormatter()


class HOQuestAchievesFormatter(QuestAchievesFormatter):

    @classmethod
    def getFormattedAchieves(cls, data, asBattleFormatter, processCustomizations=True, processTokens=True):
        result = super(HOQuestAchievesFormatter, cls).getFormattedAchieves(data, asBattleFormatter, processCustomizations, processTokens)
        tokenResult, tokenLowPriorityResult = cls._processHOTokens(data.get('tokens', {}))
        if tokenResult:
            result.extend(tokenResult)
        if tokenLowPriorityResult:
            result.extend(tokenLowPriorityResult)
        toys = _getToys(data)
        toysStr = HOInvoiceReceivedFormatter.getToysString(toys)
        if toysStr:
            result.append(toysStr)
        return result

    @classmethod
    def _processHOTokens(cls, tokens):
        result = []
        lowPriorityResult = []
        for tokenID in sorted((tokenID for tokenID in tokens.keys())):
            value = tokens[tokenID]
            questsFormatter = R.strings.holiday_ops.systemMessage.questsFormatter
            if tokenID.startswith(GuestsQuestsTokens.TOKEN_SACK_OWNER):
                result.append(backport.text(questsFormatter.sackOwnerUnlock()))
            if tokenID.startswith(TOKEN_VARIADIC_DISCOUNT_PREFIX):
                discount = VariadicDiscount(tokenID)
                result.append(backport.text(R.strings.messenger.serviceChannelMessages.battleResults.quests.variadicDiscount(), discount=discount.getDiscountValue(), level=discount.getTankLevel()))
            if tokenID == getCoinToken():
                count = value['count']
                guestQuestsCompleted = R.strings.holiday_ops.systemMessage.challenge.guestQuestsCompleted
                if count > 1:
                    result.append(backport.text(guestQuestsCompleted.nyCoins(), count=count))
                elif count == 1:
                    result.append(backport.text(guestQuestsCompleted.nyCoin()))
            if tokenID.startswith(MASTERY_CHALLENGE_DISCOUNT_TOKEN):
                discount = int(tokenID[len(MASTERY_CHALLENGE_DISCOUNT_TOKEN):])
                msgShortcut = R.strings.system_messages.holidayOps.celebrityChallenge.questReward
                result.append(backport.text(msgShortcut.masteryChallengeDiscount.title(), discount=discount))

        return (result, lowPriorityResult)


class HOLootBoxSystemAchievesFormatter(LootBoxSystemAchievesFormatter):

    @classmethod
    def getFormattedAchieves(cls, data, asBattleFormatter, processCustomizations=True, processTokens=True):
        result = super(HOLootBoxSystemAchievesFormatter, cls).getFormattedAchieves(data, asBattleFormatter, processCustomizations, processTokens)
        toysStr = HOInvoiceReceivedFormatter.getToysString(_getToys(data))
        result.extend((part for part in toysStr.split(EOL) if part))
        return result


class HOChallengeAchievesFormatter(HOQuestAchievesFormatter):
    _SEPARATOR = '<br/>'
    _CUSTOMIZATION_ORDER = ['style', 'projection_decal', 'decalinscription']

    @classmethod
    def getFormattedAchieves(cls, data, asBattleFormatter, processCustomizations=True, processTokens=True, processCompensations=True):
        result = []
        tankmanTokens = cls._processHOTankmanTokens(data.get('tokens', {}))
        if tankmanTokens:
            result.extend(tankmanTokens)
        items = data.get('items', {})
        itemsNames = []
        optDevices = []
        for intCD, count in items.items():
            itemTypeID, _, _ = vehicles_core.parseIntCompactDescr(intCD)
            if itemTypeID == I_T.optionalDevice:
                optDevices.append((vehicles_core.getItemByCompactDescr(intCD), count))

        for itemDescr, count in sorted(optDevices, key=lambda descrPair: descrPair[0].level):
            name = itemDescr.i18n.userString
            itemsNames.append(backport.text(R.strings.messenger.serviceChannelMessages.battleResults.quests.c_items.name(), name=name, count=backport.getIntegralFormat(count)))

        if itemsNames:
            result.append(cls.__makeQuestsAchieve('celebrityChallengeOptDevices', names=', '.join(itemsNames)))
        customization = data.get('customizations', [])
        customization.sort(key=cls.__getCustomizationOrder)
        _extendCustomizationData(data, result, htmlTplPostfix='QuestsReceived')
        variadicDiscounts = cls._processHOVariadicDiscount(data.get('tokens', {}))
        if variadicDiscounts:
            result.extend(variadicDiscounts)
        achievementsNames = cls._extractAchievements(data)
        if achievementsNames:
            result.append(cls.__makeQuestsAchieve('celebrityChallengeAchievements', achievements=', '.join(achievementsNames)))
        crystal = data.get(Currency.CRYSTAL, 0)
        if crystal:
            formatter = getBWFormatter(Currency.CRYSTAL)
            result.append(cls.__makeQuestsAchieve('battleQuestsCrystal', crystal=formatter(crystal)))
        if not asBattleFormatter:
            freeXP = data.get('freeXP', 0)
            if freeXP:
                result.append(cls.__makeQuestsAchieve('battleQuestsFreeXP', freeXP=backport.getIntegralFormat(freeXP)))
        creditsVal = data.get(Currency.CREDITS, 0)
        if creditsVal:
            formatter = getBWFormatter(Currency.CREDITS)
            result.append(cls.__makeQuestsAchieve('battleQuestsCredits', credits=formatter(creditsVal)))
        equipCoin = data.get(Currency.EQUIP_COIN, 0)
        if equipCoin:
            formatter = getBWFormatter(Currency.EQUIP_COIN)
            result.append(cls.__makeQuestsAchieve('battleQuestsEquipCoin', equipCoin=formatter(equipCoin)))
        coins = cls._processHOCoinTokens(data.get('tokens', {}))
        if coins:
            result.extend(coins)
        seals = cls._processHOSealTokens(data.get('tokens', {}))
        if seals:
            result.extend(seals)
        return result

    @classmethod
    def _processHOVariadicDiscount(cls, tokens):
        result = []
        for tokenID in sorted(tokens.keys(), reverse=True):
            if tokenID.startswith(TOKEN_VARIADIC_DISCOUNT_PREFIX):
                discount = VariadicDiscount(tokenID)
                result.append(backport.text(R.strings.messenger.serviceChannelMessages.battleResults.quests.variadicDiscount(), discount=discount.getDiscountValue(), level=discount.getTankLevel()))

        return result

    @classmethod
    def _processHOCoinTokens(cls, tokens):
        result = []
        if getCoinToken() not in tokens.keys():
            return []
        count = tokens[getCoinToken()]['count']
        guestQuestsCompleted = R.strings.holiday_ops.systemMessage.challenge.guestQuestsCompleted
        if count > 1:
            result.append(backport.text(guestQuestsCompleted.nyCoins(), count=count))
        elif count == 1:
            result.append(backport.text(guestQuestsCompleted.nyCoin()))
        return result

    @classmethod
    def _processHOSealTokens(cls, tokens):
        result = []
        guestQuestsCompleted = R.strings.holiday_ops.systemMessage.challenge.guestQuestsCompleted
        if CelebrityQuestTokenParts.SEAL_TOKEN in tokens.keys():
            challengeTokenCount = tokens[CelebrityQuestTokenParts.SEAL_TOKEN]['count']
            if challengeTokenCount > 1:
                result.append(backport.text(guestQuestsCompleted.ho_simple_challenge_tokens(), count=challengeTokenCount))
            elif challengeTokenCount == 1:
                result.append(backport.text(guestQuestsCompleted.ho_simple_challenge_token()))
        if CelebrityQuestTokenParts.FULL_SEAL_TOKEN in tokens.keys():
            masteryTokenCount = tokens[CelebrityQuestTokenParts.FULL_SEAL_TOKEN]['count']
            if masteryTokenCount > 1:
                result.append(backport.text(guestQuestsCompleted.ho_mastery_challenge_tokens(), count=masteryTokenCount))
            elif masteryTokenCount == 1:
                result.append(backport.text(guestQuestsCompleted.ho_mastery_challenge_token()))
        return result

    @classmethod
    def _processHOTankmanTokens(cls, tokens):
        result = []
        for tokenName in tokens.keys():
            tankmanTokenResult = cls._processTankmanToken(tokenName)
            if tankmanTokenResult:
                result.append(tankmanTokenResult)

        return result

    @classmethod
    def __makeQuestsAchieve(cls, key, **kwargs):
        return g_settings.htmlTemplates.format(key, kwargs)

    @classmethod
    def _extractAchievements(cls, data):
        return _getAchievementsFromQuestData(data)

    @classmethod
    def _processTankmanToken(cls, tokenName):
        if tokenName.startswith(RECRUIT_TMAN_TOKEN_PREFIX):
            tankmanInfo = getHORecruitInfo(tokenName)
            if tankmanInfo is not None:
                text = backport.text(R.strings.system_messages.holidayOps.celebrityChallenge.questReward.tmanBonus.title(), name=tankmanInfo.getFullUserName())
                return g_settings.htmlTemplates.format('battlePassTMan', {'text': text})
        return

    @classmethod
    def __getCustomizationOrder(cls, info):
        return cls._CUSTOMIZATION_ORDER.index(info['custType']) if info['custType'] in cls._CUSTOMIZATION_ORDER else len(cls._CUSTOMIZATION_ORDER)


class MasteryPurchasedFormatter(ServiceChannelFormatter):
    __TEMPLATE = 'MasteryRewardPurchasedMessage'

    def format(self, message, auxData):
        bonus = getMasteryBonus()
        holidayOps = R.strings.system_messages.holidayOps
        if isinstance(bonus, CustomizationsBonus):
            customization = first(bonus.getCustomizations())
            if not customization:
                return []
            styleItem = bonus.getC11nItem(customization)
            body = backport.text(holidayOps.mastery.bought.style(), style=styleItem.userName)
        elif isinstance(bonus, VehiclesBonus):
            vehicle, _ = first(bonus.getVehicles())
            body = backport.text(holidayOps.mastery.bought.vehicle(), vehName=vehicle.userName)
        elif isinstance(bonus, PetsBonus):
            petName = PetItem.getPetName(PetItem.getDefaultNameId(auxData['petID']))
            body = backport.text(holidayOps.mastery.bought.pet(), petName=petName)
        else:
            return []
        ctx = {'body': body,
         'currency': backport.text(holidayOps.bought.gold(), count=text_styles.goldColor(auxData[Currency.GOLD]))}
        formatted = g_settings.msgTemplates.format(self.__TEMPLATE, ctx)
        settings = self._getGuiSettings(message, self.__TEMPLATE, priorityLevel=NotificationPriorityLevel.MEDIUM)
        return [MessageData(formatted, settings)]
