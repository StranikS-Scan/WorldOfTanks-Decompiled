# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/processor.py
from __future__ import absolute_import
import logging
import typing
from future.utils import viewvalues, viewitems
import BigWorld
import AccountCommands
from festivity.base import BaseFestivityProcessor
from gui import SystemMessages
from gui.SystemMessages import SM_TYPE
from gui.impl import backport
from gui.impl.gen import R
from gui.server_events.bonuses import getMergedBonusesFromDicts
from gui.shared.gui_items import GUI_ITEM_TYPE
from gui.shared.gui_items.processors import Processor, makeI18nError, plugins, makeSuccess, makeError
from gui.shared.gui_items.processors.plugins import SyncValidator
from gui.shared.notifications import NotificationPriorityLevel
from helpers import dependency
from holiday_ops.gui.impl.lobby.dialogs.dialogs import showDiscountDialog, showResourcesConvertDialog, showFullscreenConfirmDialog
from holiday_ops.gui.impl.lobby.marketplace import bonusChecker
from holiday_ops.gui.shared.event_dispatcher import pushHOAttached3DRewardsMessage
from holiday_ops.helpers.gift_machine_helper import getCoinPrice
from holiday_ops.helpers.ho_marketplace_helper import getHOMarketplaceConfig, calcMarketplaceItemDiscount
from holiday_ops.helpers.ho_resource_collecting_helper import getNextCollectingDescr, isExtraCollectingAvailable
from holiday_ops.messenger.formatters.service_channel import HOQuestAchievesFormatter
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops_common import ho_account_commands
from holiday_ops_common.items import holiday_ops
from items.components.c11n_constants import Rarity
from holiday_ops_common.ho_constants import HO_CURRENCY_NAME_TO_IDX, HOCurrency, HO_CURRENCY_IDX_TO_NAME, CurrentHOConstants, getObjectByType, TOY_USUAL_TYPES
from holiday_ops.messenger.m_constants import SCH_CLIENT_MSG_TYPE
from holiday_ops_common.configs.general_config import GeneralConfig
from skeletons.festivity_factory import IFestivityFactory
from skeletons.gui.customization import ICustomizationService
from skeletons.gui.shared import IItemsCache
from skeletons.gui.system_messages import ISystemMessages
_logger = logging.getLogger()
if typing.TYPE_CHECKING:
    from typing import Callable
    from gui.impl.lobby.dialogs.full_screen_dialog_view import FullScreenDialogBaseView
    from holiday_ops_common.configs.marketplace_config import CategoryItem
    from frameworks import wulf

class CommandsProcessor(BaseFestivityProcessor):

    def hangToy(self, toyID, slotID, callback=None):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_SLOT_FILL, (slotID, toyID), callback)

    def applyVariadicDiscount(self, goodiesID, discountID, callback=None):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_SELECT_DISCOUNT, (goodiesID, discountID), callback)

    def sendSeen(self, slotID):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_SEE_INVENTORY_TOYS, (slotID,))

    def chooseXPBonus(self, choiceID):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_CHOOSE_XP_BONUS, (choiceID,))

    def convertResources(self, initialResourceID, receivedResourceID, initialValue, callback=None):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_CONVERT_RESOURCES, (initialResourceID, receivedResourceID, initialValue), callback)

    def buyMarketplaceItem(self, categoryID, itemID, resourceID, callback=None):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_BUY_MARKETPLACE_ITEM, (categoryID, itemID, resourceID), callback)

    def buyCelebrityQuest(self, guestName, questIndex, callback=None):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_COMPLETE_GUEST_QUEST, (questIndex, guestName), callback)

    def buyObjectLevel(self, objectName, callback=None):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_UPGRADE_OBJECT_LEVEL, (objectName,), callback)

    def buyNyCoins(self, resourceID, amount, callback=None):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_BUY_GIFT_MACHINE_COINS, (resourceID, amount), callback)

    def setHangarName(self, titleIndex, descriptionIndex, callback=None):
        mask = GeneralConfig.makeHangarNameMask(titleIndex, descriptionIndex)
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_SET_HANGAR_NAME_MASK, (mask,), callback)

    def collectResources(self, callback=None):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_MANUAL_RESOURCE_COLLECTING, (1,), callback)

    def addToys(self, toysDict=None):
        toysToAdd = []
        if toysDict:
            for slotID, data in viewitems(toysDict):
                for toyID, count in viewitems(data):
                    toysToAdd.extend([slotID, toyID, count])

        else:
            for slot in holiday_ops.g_cache.slots:
                toys = [ toy for toy in viewvalues(holiday_ops.g_cache.toys) if toy.type == slot.type ]
                for toy in toys:
                    toysToAdd.extend([slot.id, toy.id, 1])

        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_ADD_TOYS_DEV, (toysToAdd,))

    def addResource(self, count, resType):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_ADD_RESOURCES_DEV, (count, resType))

    def getNYPiggyBankRewards(self, callback=None):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_GET_HO_PIGGY_BANK_REWARDS, (1,), callback)

    def buySack(self, level=1, callback=None):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_BUY_SACK_LEVEL, (level,), callback)

    def buyMasteryReward(self, callback=None):
        self._perform(ho_account_commands.CMD_HOLIDAY_OPS_BUY_MASTERY_CHALLENGE_REWARD, (), callback)


class ApplyVehicleDiscountProcessor(Processor):
    _CUSTOM_ERRORS_MAP = {'wrong variadicDiscountID': 'noDiscounts',
     'missing variadic discount': 'noDiscounts',
     'discount already exists': 'alreadyActive',
     'vehicle already in inventory': 'alreadyBought',
     'goodieID': 'noDiscountForVehicle',
     'Goodie with id': 'noDiscountForVehicle'}
    _festivityFactory = dependency.descriptor(IFestivityFactory)

    def __init__(self, vehicle, discountValue, goodiesID, discountID, **kwargs):
        confirmators = [plugins.AsyncDialogConfirmator(showDiscountDialog, vehicle, discountValue)]
        super(ApplyVehicleDiscountProcessor, self).__init__(confirmators)
        self.__goodiesID = goodiesID
        self.__discountID = discountID

    def _errorHandler(self, code, errStr='', ctx=None):
        clientErrKey = ''
        for errorMarker, errKey in viewitems(self._CUSTOM_ERRORS_MAP):
            if errStr.startswith(errorMarker):
                clientErrKey = errKey
                break

        serverError = R.strings.system_messages.holidayOps.applyVehicleDiscount.server_error
        if clientErrKey:
            errorStr = backport.text(serverError.dyn(clientErrKey)())
        else:
            errorStr = backport.text(serverError())
        return makeError(errorStr, msgType=SM_TYPE.ErrorSimple, auxData={'clientErrKey': clientErrKey})

    def _request(self, callback):
        _logger.debug('Make server request to apply vehicle discount goodiesID: %s, discountID: %s', self.__goodiesID, self.__discountID)
        self._festivityFactory.getProcessor().applyVariadicDiscount(self.__goodiesID, self.__discountID, lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))


class HangToyProcessor(Processor):
    _festivityFactory = dependency.descriptor(IFestivityFactory)

    def __init__(self, toyID, slotID):
        super(HangToyProcessor, self).__init__()
        self.__toyID = toyID
        self.__slotID = slotID
        self.addPlugins([ToyHangValidator(slotID)])

    def _errorHandler(self, code, errStr='', ctx=None):
        return makeError(backport.text(R.strings.system_messages.holidayOps.hangToy.server_error()))

    def _request(self, callback):
        self._festivityFactory.getProcessor().hangToy(self.__toyID, self.__slotID, lambda resultID, errorStr, ext: self._response(resultID, callback, ctx=ext, errStr=errorStr))


class ConvertResourcesProcessor(Processor):
    _festivityFactory = dependency.descriptor(IFestivityFactory)
    __systemMessages = dependency.descriptor(ISystemMessages)

    def __init__(self, fromResourceType, fromValue, toResourceType, toValue, confirmator=showResourcesConvertDialog):
        confirmators = [plugins.AsyncDialogConfirmator(confirmator, fromResourceType, fromValue, toResourceType, toValue)]
        super(ConvertResourcesProcessor, self).__init__(confirmators)
        self.__fromResourceType = fromResourceType
        self.__fromValue = fromValue
        self.__toResourceType = toResourceType
        self.__toValue = toValue

    def _successHandler(self, code, ctx=None):
        serviceChannel = self.__systemMessages.proto.serviceChannel
        serviceChannel.pushClientMessage('', SCH_CLIENT_MSG_TYPE.HO_RESOURCES_CONVERTED_MESSAGE, auxData={'resourceType': self.__fromResourceType,
         'value': self.__fromValue,
         'exchangeType': 'decrease'})
        serviceChannel.pushClientMessage('', SCH_CLIENT_MSG_TYPE.HO_RESOURCES_CONVERTED_MESSAGE, auxData={'resourceType': self.__toResourceType,
         'value': self.__toValue,
         'exchangeType': 'increase'})
        return makeSuccess(userMsg='', auxData=ctx)

    def _errorHandler(self, code, errStr='', ctx=None):
        return makeError(backport.text(R.strings.system_messages.holidayOps.convertingResources.error()), msgType=SM_TYPE.ErrorSimple)

    def _request(self, callback):
        self._festivityFactory.getProcessor().convertResources(HO_CURRENCY_NAME_TO_IDX.get(self.__fromResourceType), HO_CURRENCY_NAME_TO_IDX.get(self.__toResourceType), self.__fromValue, lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))


class SetHangarNameProcessor(Processor):
    __festivityFactory = dependency.descriptor(IFestivityFactory)

    def __init__(self, cityTitleIdx, cityDesrictionIdx):
        super(SetHangarNameProcessor, self).__init__()
        self.__titleIdx = cityTitleIdx
        self.__descriptionIdx = cityDesrictionIdx

    def _request(self, callback):
        self.__festivityFactory.getProcessor().setHangarName(self.__titleIdx, self.__descriptionIdx, lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))


class _BuyProcessor(Processor):

    def _errorHandler(self, code, errStr='', ctx=None):
        buyingError = R.strings.system_messages.holidayOps.buying.errors
        if code == AccountCommands.RES_CENTER_DISCONNECTED:
            errorStr = backport.text(buyingError.server_error_centerDown())
        elif 'Insufficient amount' in errStr:
            errorStr = backport.text(buyingError.not_enough_resource())
        else:
            errorStr = backport.text(buyingError.server_error())
        return makeError(errorStr, msgType=SM_TYPE.ErrorSimple)


class BuyMarketplaceItemProcessor(_BuyProcessor):
    __systemMessages = dependency.descriptor(ISystemMessages)
    _festivityFactory = dependency.descriptor(IFestivityFactory)
    _itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, item, categoryID, itemID, resourceID, dialog, parent=None):
        categoryName = getHOMarketplaceConfig().getCategoryNameByID(categoryID)
        confirmators = [plugins.AsyncDialogConfirmator(showFullscreenConfirmDialog, dialog, parent)]
        super(BuyMarketplaceItemProcessor, self).__init__(confirmators)
        prevNYLevel = self._itemsCache.items.festivity.getPrevHOLevel(categoryName)
        self.__categoryID = categoryID
        self.__itemID = itemID
        self.__resourceID = HO_CURRENCY_NAME_TO_IDX.get(resourceID)
        discount = calcMarketplaceItemDiscount(item, categoryName)
        self.__price = item.getTotalPrice(bonusChecker, prevNYLevel, discount)

    def _errorHandler(self, code, errStr='', ctx=None):
        return makeError(backport.text(R.strings.system_messages.holidayOps.marketplace.errors.server_error()), msgType=SM_TYPE.ErrorSimple)

    def _successHandler(self, code, ctx=None):
        serviceChannel = self.__systemMessages.proto.serviceChannel
        serviceChannel.pushClientMessage('', msgType=SCH_CLIENT_MSG_TYPE.HO_CURRENCY_FINANCIAL_OPERATION_MESSAGE, auxData={'itemBought': backport.text(R.strings.system_messages.holidayOps.marketplace.collectionBought()),
         'price': self.__price,
         'resourceType': HO_CURRENCY_IDX_TO_NAME.get(self.__resourceID)})
        serviceChannel.pushClientMessage('', msgType=SCH_CLIENT_MSG_TYPE.HO_COLLECTION_REWARD_MESSAGE, auxData=ctx)
        return makeSuccess(userMsg='', auxData=ctx)

    def _request(self, callback):
        _logger.debug('Make server request to buy collection:(categoryID - %s, itemID - %s, resourceID - %s)', self.__categoryID, self.__itemID, self.__resourceID)
        self._festivityFactory.getProcessor().buyMarketplaceItem(self.__categoryID, self.__itemID, self.__resourceID, lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))


class BuyCelebrityQuestProcessor(_BuyProcessor):
    _festivityFactory = dependency.descriptor(IFestivityFactory)

    def __init__(self, guestName, questIndex, dialog, parent=None):
        confirmators = [plugins.AsyncDialogConfirmator(showFullscreenConfirmDialog, dialog, parent)]
        super(BuyCelebrityQuestProcessor, self).__init__(confirmators)
        self.__guestName = guestName
        self.__questIndex = questIndex

    def _successHandler(self, code, ctx=None):
        msg = ''
        return makeSuccess(userMsg=msg, auxData=ctx)

    def _request(self, callback):
        _logger.debug('Make server request to buy quest:(guestName - %s, questIndex - %s)', self.__guestName, self.__questIndex)
        self._festivityFactory.getProcessor().buyCelebrityQuest(self.__guestName, self.__questIndex, lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))


NOTIFICATION_RARITY_RANGE = [Rarity.RARE]

class HOLootBoxOpenProcessor(Processor):
    __systemMessages = dependency.descriptor(ISystemMessages)
    __hoController = dependency.descriptor(IHolidayOpsController)
    __customizationService = dependency.descriptor(ICustomizationService)

    def __init__(self, lootBoxItem, count=1):
        super(HOLootBoxOpenProcessor, self).__init__()
        self.__lootBox = lootBoxItem
        self.__count = count
        self.__prevCollectedToys = self.__hoController.getAllCollectedToysId()

    def _errorHandler(self, code, errStr='', ctx=None):
        defaultKey = 'lootboxes/open/server_error'
        return makeI18nError('/'.join((defaultKey, errStr)), defaultKey)

    def _successHandler(self, code, ctx=None):
        bonuses = getMergedBonusesFromDicts(ctx['bonus'])
        fmt = HOQuestAchievesFormatter.formatQuestAchieves(bonuses, False)
        if fmt is not None:
            SystemMessages.pushMessage(fmt, SystemMessages.SM_TYPE.LootBoxRewards, priority=NotificationPriorityLevel.LOW)
        for item in self._getAttachments(ctx):
            attachment = self.__customizationService.getItemByID(GUI_ITEM_TYPE.ATTACHMENT, item.get('id'))
            if attachment.rarity in NOTIFICATION_RARITY_RANGE:
                pushHOAttached3DRewardsMessage({'bonuses': {'customizations': [item]}})

        for bonuses in ctx['bonus']:
            nyToys = bonuses.get(CurrentHOConstants.TOYS)
            if nyToys is None:
                continue
            for toysData in viewvalues(nyToys):
                newCount = 0
                for toyId in toysData:
                    if toyId not in self.__prevCollectedToys:
                        newCount += 1
                        self.__prevCollectedToys.add(toyId)

                toysData['newCount'] = newCount

        return super(HOLootBoxOpenProcessor, self)._successHandler(code, ctx)

    def _request(self, callback):
        _logger.debug('Make server request to open loot box by id: %r, count: %d', self.__lootBox, self.__count)
        BigWorld.player().tokens.openLootBox(self.__lootBox.getID(), self.__count, lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))

    @staticmethod
    def _getAttachments(ctx):
        attachments = []
        rawBonuses = ctx['bonus']
        for rawBonus in rawBonuses:
            customItems = rawBonus.get('customizations', [])
            for item in customItems:
                if item.get('custType', '') == 'attachment' and item.get('value', 0) > 0:
                    attachments.append(item)

        return attachments


class ApplyHOCoinProcessor(HOLootBoxOpenProcessor):

    def _errorHandler(self, code, errStr='', ctx=None):
        text = R.strings.system_messages.holidayOps.coin23.apply.server_error
        dynamicText = R.strings.system_messages.holidayOps.coin23.apply.server_error.dyn(errStr)
        return makeError(backport.text(dynamicText() if dynamicText else text()), msgType=SM_TYPE.ErrorSimple)


class BuyHOCoinProcessor(_BuyProcessor):
    _systemMessages = dependency.descriptor(ISystemMessages)
    _festivityFactory = dependency.descriptor(IFestivityFactory)

    def __init__(self, resourceType, amount):
        price = amount * getCoinPrice()
        confirmators = [ResourceTypeValidator(resourceType), BuyCoinsCountValidator(amount), ResourceEnoughValidator(resourceType, price)]
        super(BuyHOCoinProcessor, self).__init__(confirmators)
        self.__resourceID = HO_CURRENCY_NAME_TO_IDX.get(resourceType)
        self.__amount = amount
        self.__price = price

    def _successHandler(self, code, ctx=None):
        serviceChannel = self._systemMessages.proto.serviceChannel
        serviceChannel.pushClientMessage('', msgType=SCH_CLIENT_MSG_TYPE.HO_CURRENCY_FINANCIAL_OPERATION_MESSAGE, auxData={'itemBought': backport.text(R.strings.system_messages.holidayOps.giftMachine.tokenBought(), count=self.__amount),
         'price': self.__price,
         'resourceType': HO_CURRENCY_IDX_TO_NAME.get(self.__resourceID)})
        return makeSuccess('')

    def _errorHandler(self, code, errStr='', ctx=None):
        if code == AccountCommands.RES_CENTER_DISCONNECTED:
            errStr = 'server_error_centerDown'
        elif 'Insufficient amount' in errStr:
            errStr = 'not_enough_resource'
        elif 'Invalid amount count' in errStr:
            errStr = 'invalid_coins_count'
        elif 'Invalid resource id' in errStr:
            errStr = 'invalid_resource_type'
        else:
            errStr = 'server_error_centerDown'
        return makeError(backport.text(R.strings.system_messages.holidayOps.coin23.buying.errors.dyn(errStr)()), msgType=SM_TYPE.ErrorSimple)

    def _request(self, callback):
        _logger.debug('Make server request to buy nyCoins:(resourceType - %s, amount - %s)', self.__resourceID, self.__amount)
        self._festivityFactory.getProcessor().buyNyCoins(self.__resourceID, self.__amount, lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))


class BuyObjectLevel(Processor):
    _festivityFactory = dependency.descriptor(IFestivityFactory)

    def __init__(self, objectName, dialog=None, parent=None):
        confirmators = None
        if dialog is not None:
            confirmators = [plugins.AsyncDialogConfirmator(showFullscreenConfirmDialog, dialog, parent)]
        super(BuyObjectLevel, self).__init__(confirmators)
        self.__objectName = objectName
        return

    def _errorHandler(self, code, errStr='', ctx=None):
        return makeError(backport.text(R.strings.system_messages.holidayOps.objectLevelUp.error()))

    def _successHandler(self, code, ctx=None):
        msg = ''
        return makeSuccess(userMsg=msg, auxData=ctx)

    def _request(self, callback):
        _logger.debug('Make server request to upgrade customization object:(objectName - %s)', self.__objectName)
        self._festivityFactory.getProcessor().buyObjectLevel(self.__objectName, lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))


class CollectingResourcesProcessor(Processor):
    _festivityFactory = dependency.descriptor(IFestivityFactory)
    __systemMessages = dependency.descriptor(ISystemMessages)

    def __init__(self):
        super(CollectingResourcesProcessor, self).__init__()
        self.__resources = {}
        collectingDescr = getNextCollectingDescr()
        if collectingDescr is not None:
            self.__resources = collectingDescr.getResources(isExtraCollectingAvailable())
        return

    def _errorHandler(self, code, errStr='', ctx=None):
        return makeError(backport.text(R.strings.system_messages.holidayOps.collectingResources.server_error.common()), msgType=SM_TYPE.ErrorSimple)

    def _successHandler(self, code, ctx=None):
        serviceChannel = self.__systemMessages.proto.serviceChannel
        serviceChannel.pushClientMessage('', SCH_CLIENT_MSG_TYPE.HO_COLLECTING_MESSAGE, auxData={'resources': self.__resources})
        return makeSuccess(auxData=ctx)

    def _request(self, callback):
        _logger.debug('Make server request to manual collect resources')
        self._festivityFactory.getProcessor().collectResources(lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))


class PiggyBankRewardsProcessor(Processor):
    __festivityFactory = dependency.descriptor(IFestivityFactory)

    def _errorHandler(self, code, errStr='', ctx=None):
        return makeError(backport.text(R.strings.system_messages.holidayOps.piggyBank.server_error()))

    def _request(self, callback):
        self.__festivityFactory.getProcessor().getNYPiggyBankRewards(lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))


class ResourceTypeValidator(SyncValidator):

    def __init__(self, resourceID, isEnabled=True):
        super(ResourceTypeValidator, self).__init__(isEnabled)
        self.__resourceID = resourceID

    def _validate(self):
        return plugins.makeSuccess() if self.__resourceID in HOCurrency.ALL else plugins.makeError('invalid resource type', msgType=SM_TYPE.ErrorSimple)


class BuyCoinsCountValidator(SyncValidator):

    def __init__(self, amount, isEnabled=True):
        super(BuyCoinsCountValidator, self).__init__(isEnabled)
        self.__amount = amount

    def _validate(self):
        return plugins.makeSuccess() if self.__amount > 0 else plugins.makeError('invalid coins count', msgType=SM_TYPE.ErrorSimple)


class ResourceEnoughValidator(SyncValidator):

    def __init__(self, resourceID, price, isEnabled=True):
        super(ResourceEnoughValidator, self).__init__(isEnabled)
        self.__resourceID = resourceID
        self.__price = price

    @dependency.replace_none_kwargs(hoController=IHolidayOpsController)
    def _validate(self, hoController=None):
        balance = hoController.currencies.getResourceBalance(self.__resourceID)
        return plugins.makeSuccess() if balance >= self.__price else plugins.makeError('Insufficient amount', msgType=SM_TYPE.ErrorSimple)


class BuySackProcessor(_BuyProcessor):
    _festivityFactory = dependency.descriptor(IFestivityFactory)

    def __init__(self, level, parent=None):
        confirmators = [SackLevelValidator(level)]
        super(BuySackProcessor, self).__init__(confirmators)
        self.__level = level

    def _successHandler(self, code, ctx=None):
        msg = ''
        return makeSuccess(userMsg=msg, auxData=ctx)

    def _request(self, callback):
        self._festivityFactory.getProcessor().buySack(self.__level, lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))


class BuyMasteryRewardProcessor(_BuyProcessor):
    _festivityFactory = dependency.descriptor(IFestivityFactory)

    def _request(self, callback):
        self._festivityFactory.getProcessor().buyMasteryReward(lambda code, errStr, ext: self._response(code, callback, ctx=ext, errStr=errStr))


class SackLevelValidator(SyncValidator):

    def __init__(self, level, isEnabled=True):
        super(SackLevelValidator, self).__init__(isEnabled)
        self._level = level

    def _validate(self, hoController=None, itemsCache=None):
        from holiday_ops.helpers.celebrity_quests_helpers import getSackOwnerLevel
        currentLevel = getSackOwnerLevel()
        return plugins.makeError('Invalid sack type', msgType=SM_TYPE.ErrorSimple) if self._level <= currentLevel or self._level > currentLevel + 1 else plugins.makeSuccess()


class ToyHangValidator(SyncValidator):

    def __init__(self, slotID, isEnabled=True):
        super(ToyHangValidator, self).__init__(isEnabled)
        self._slotID = slotID

    @dependency.replace_none_kwargs(hoController=IHolidayOpsController)
    def _validate(self, hoController=None):
        slotDescr = hoController.getSlotDescrs()[self._slotID]
        if slotDescr.type in TOY_USUAL_TYPES:
            objectName = getObjectByType(slotDescr.type)
            currentLevel = hoController.customizationObjects.getLevel(objectName)
            slotUnlockLvl = slotDescr.unlockLevelID
            if currentLevel < slotUnlockLvl:
                return plugins.makeError('Slot locked', msgType=SM_TYPE.ErrorSimple)
        return plugins.makeSuccess()
