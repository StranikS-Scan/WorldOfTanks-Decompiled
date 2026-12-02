# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/helpers/ho_bonus_packer.py
from __future__ import absolute_import
import logging
from collections import defaultdict
import typing
from account_helpers.AccountSettings import HolidayOps
from builtins import str
from future.utils import viewitems, viewvalues, lzip, listvalues
from gui.Scaleform.genConsts.TOOLTIPS_CONSTANTS import TOOLTIPS_CONSTANTS
from gui.battle_pass.battle_pass_bonuses_packers import BattlePassCustomizationsBonusPacker
from gui.impl import backport
from gui.impl.auxiliary.rewards_helper import formatEliteVehicle
from gui.impl.backport import TooltipData, createTooltipData
from gui.impl.gen import R
from gui.impl.gen.view_models.common.missions.bonuses.icon_bonus_model import IconBonusModel, BonusModel
from gui.impl.gen.view_models.common.missions.bonuses.token_bonus_model import TokenBonusModel
from gui.impl.gen.view_models.views.lobby.battle_pass.reward_item_model import RewardItemModel
from gui.impl.gen.view_models.views.lobby.battle_pass.vehicle_bonus_model import VehicleBonusModel
from gui.server_events.awards_formatters import EPIC_AWARD_SIZE, AWARDS_SIZES
from gui.server_events.bonuses import getNonQuestBonuses, SimpleBonus
from gui.server_events.formatters import parseComplexToken
from gui.server_events.recruit_helper import getRecruitInfo
from gui.shared.gui_items import GUI_ITEM_TYPE
from gui.shared.gui_items.Vehicle import getNationLessName, getIconResourceName
from gui.shared.gui_items.customization import CustomizationTooltipContext
from gui.shared.missions.packers.bonus import TokenBonusUIPacker, BonusUIPacker, getDefaultBonusPackersMap, SimpleBonusUIPacker, DossierBonusUIPacker, CustomizationBonusUIPacker, getLocalizedBonusName, VehiclesBonusUIPacker, BACKPORT_TOOLTIP_CONTENT_ID, VEHICLE_RENT_ICON_POSTFIX, BaseBonusUIPacker, ExtendedBlueprintBonusUIPacker, Customization3Dand2DbonusUIPacker, CurrenciesBonusUIPacker
from gui.shared.money import Currency
from gui.shared.utils.functions import makeTooltip
from helpers import int2roman, dependency
from holiday_ops.gui.ho_constants import GuestsQuestsTokens, GUEST_ECONOMIC_BONUS_ID
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.tooltips.ho_challenge_token_tooltip_model import TokenType
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.bundle_reward_item_model import BundleRewardItemModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.guest_reward_item_model import GuestRewardItemModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.progress_reward_item_model import ProgressRewardItemModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.challenge.sack_reward_model import SackRewardModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.lootboxes.ho_toy_icon_bonus_model import HoToyIconBonusModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.lootboxes.vehicle_compensation_model import VehicleCompensationModel
from holiday_ops.gui.impl.gen.view_models.views.lobby.holiday_ops.views.marketplace.rewards_model import RewardsModel
from holiday_ops.gui.Scaleform.genConsts.TOOLTIPS_CONSTANTS import TOOLTIPS_CONSTANTS as HO_TOOLTIPS
from holiday_ops.gui.server_events.awards_formatters import MEDIUM_AWARD_SIZE, LARGE_AWARD_SIZE
from holiday_ops.helpers.gift_machine_helper import getCoinToken, getHOCoins
from holiday_ops.helpers.holiday_ops_helper import CREEBOOK_NATION_ORDER, BLUEPRINT_NATION_ORDER, CREW_BOOK_TYPES, getHolidayOpsSetting, getAdvancedBonusName
from holiday_ops.skeletons.game_control import IHolidayOpsController
from holiday_ops.toy_info import CurrentToyInfo
from holiday_ops.variadic_discount import createDiscountBonusModel
from holiday_ops_common.ho_constants import TOKEN_VARIADIC_DISCOUNT_PREFIX, HOATMReward, CurrentHOConstants, SackLootBox, CelebrityQuestTokenParts, MASTERY_CHALLENGE_DISCOUNT_TOKEN
from items.tankmen import RECRUIT_TMAN_TOKEN_PREFIX
from shared_utils import first
from skeletons.gui.shared import IItemsCache
if typing.TYPE_CHECKING:
    from typing import List, Dict, Optional, Callable
    from frameworks.wulf import Array
    from gui.server_events.bonuses import CustomizationsBonus, EntitlementBonus, TokensBonus, VehiclesBonus, TmanTemplateTokensBonus
    from gui.shared.gui_items.Vehicle import Vehicle
    from holiday_ops.gui.server_events.bonuses import HOToyBonus
_logger = logging.getLogger(__name__)
VEH_COMP_R_ID = R.views.common.tooltip_window.loot_box_compensation_tooltip.LootBoxVehicleCompensationTooltipContent()

def getHOBonusPacker():
    mapping = getDefaultBonusPackersMap()
    mapping.update({'battleToken': HOCelebrityTokenBonusUIPacker(),
     'dossier': HODossierBonusUIPacker(),
     'tmanToken': HOTmanTemplateBonusPacker(),
     'customizations': _HOCelebrityCustomizationBonusUIPacker(),
     'vehicles': HOVehiclesBonusUIPacker(),
     'nyCoinToken': HOCelebrityTokenBonusUIPacker(),
     'blueprints': ExtendedBlueprintBonusUIPacker(),
     'blueprintsAny': ExtendedBlueprintBonusUIPacker(),
     'finalBlueprints': ExtendedBlueprintBonusUIPacker()})
    return BonusUIPacker(mapping)


def getLevelUpHugeBonusPacker():
    mapping = getDefaultBonusPackersMap()
    mapping.update({'battleToken': HOCelebrityTokenBonusUIPacker(),
     'dossier': HODossierBonusUIPacker(),
     'tmanToken': HOTmanTemplateBonusPacker(),
     'customizations': _HOLevelUpCustomizationBonusUIPacker(),
     'vehicles': HOVehiclesBonusUIPacker(),
     'nyCoinToken': HOCelebrityTokenBonusUIPacker()})
    return BonusUIPacker(mapping)


def getLevelUpBonusPacker():
    mapping = getDefaultBonusPackersMap()
    mapping.update({'battleToken': HOCelebrityTokenBonusUIPacker(),
     'dossier': HODossierBonusUIPacker(),
     'tmanToken': HOTmanTemplateBonusPacker(),
     'customizations': HOCustomization3Dand2DbonusUIPacker(),
     'vehicles': HOVehiclesBonusUIPacker(),
     'nyCoinToken': HOCelebrityTokenBonusUIPacker()})
    return BonusUIPacker(mapping)


def getChallengeBonusPacker():
    mapping = getDefaultBonusPackersMap()
    hoCelebrityTokenBonusUIPacker = HOCelebrityTokenBonusUIPacker()
    mapping.update({'battleToken': hoCelebrityTokenBonusUIPacker,
     'dossier': HODossierBonusUIPacker(),
     'tmanToken': HOChallengeTmanTemplateBonusPacker(),
     'customizations': _HOChallengeCustomizationBonusUIPacker(),
     'vehicles': HOVehiclesBonusUIPacker(),
     'nyCoinToken': hoCelebrityTokenBonusUIPacker,
     'pets': HOPetsBonusUIPacker(),
     'lootBox': hoCelebrityTokenBonusUIPacker})
    return BonusUIPacker(mapping)


def getMasteryProgressionBonusPacker():
    mapping = getDefaultBonusPackersMap()
    mapping.update({'battleToken': HOTokenBonusUIPacker(),
     'pets': HOPetsBonusUIPacker(),
     'vehicles': HOVehiclesBonusUIPacker(),
     'dossier': HODossierBonusUIPacker(),
     'customizations': _HOChallengeCustomizationBonusUIPacker()})
    return BonusUIPacker(mapping)


def getPiggyBankBonusPacker():
    mapping = getDefaultBonusPackersMap()
    mapping.update({'customizations': HOPiggyBankCustomizationBonusUIPacker()})
    return BonusUIPacker(mapping)


class CollapseInscriptionBonusPacker(BattlePassCustomizationsBonusPacker):

    @classmethod
    def _pack(cls, bonus):
        if cls.__needCollapse(bonus):
            customization = first(bonus.getCustomizations())
            data = first(bonus.getList())
            return [cls._packSingleBonus(bonus, customization, data)]
        return super(CollapseInscriptionBonusPacker, cls)._pack(bonus)

    @classmethod
    def _getToolTip(cls, bonus):
        if cls.__needCollapse(bonus):
            return [TooltipData(tooltip=None, isSpecial=True, specialAlias=HO_TOOLTIPS.COLLAPSE_CUSTOMIZATION_ITEM_AWARD, specialArgs=[ bonus.getC11nItem(item).intCD for item in bonus.getCustomizations() ])]
        else:
            return super(CollapseInscriptionBonusPacker, cls)._getToolTip(bonus)

    @staticmethod
    def __needCollapse(bonus):
        return all((bonus.getC11nItem(cItem).itemTypeName == 'inscription' for cItem in bonus.getCustomizations()))


class HOTokenBonusUIPacker(TokenBonusUIPacker):
    _itemsCache = dependency.descriptor(IItemsCache)

    @classmethod
    def _pack(cls, bonus):
        bonusTokens = bonus.getTokens()
        result = []
        bonusPackers = cls._getTokenBonusPackers()
        for tokenID, token in bonusTokens.items():
            complexToken = parseComplexToken(tokenID)
            tokenType = cls._getTokenBonusType(tokenID, complexToken)
            specialPacker = bonusPackers.get(tokenType)
            if specialPacker is None:
                continue
            if cls._hasUniqueModel(tokenType):
                packedBonus = cls._packTokenWithUniqueModel(specialPacker, bonus, complexToken, token)
            else:
                packedBonus = cls._packToken(specialPacker, bonus, complexToken, token)
            if packedBonus is not None:
                result.append(packedBonus)

        return result

    @classmethod
    def _packTokenWithUniqueModel(cls, bonusPacker, bonus, *args):
        return bonusPacker(bonus, *args)

    @classmethod
    def _getTokenBonusType(cls, tokenID, complexToken):
        if tokenID.startswith(TOKEN_VARIADIC_DISCOUNT_PREFIX):
            return TOKEN_VARIADIC_DISCOUNT_PREFIX
        return MASTERY_CHALLENGE_DISCOUNT_TOKEN if tokenID.startswith(MASTERY_CHALLENGE_DISCOUNT_TOKEN) else super(HOTokenBonusUIPacker, cls)._getTokenBonusType(tokenID, complexToken)

    @classmethod
    def _getTokenBonusPackers(cls):
        mapping = super(HOTokenBonusUIPacker, cls)._getTokenBonusPackers()
        mapping.update({TOKEN_VARIADIC_DISCOUNT_PREFIX: cls.__packVariadicDiscounts,
         MASTERY_CHALLENGE_DISCOUNT_TOKEN: cls.__packMasteryDiscountToken})
        return mapping

    @classmethod
    def _getTooltipsPackers(cls):
        mapping = super(HOTokenBonusUIPacker, cls)._getTooltipsPackers()
        mapping.update({TOKEN_VARIADIC_DISCOUNT_PREFIX: cls.__getTooltipData,
         MASTERY_CHALLENGE_DISCOUNT_TOKEN: cls.__getTooltipData})
        return mapping

    @classmethod
    def _hasUniqueModel(cls, tokenType):
        return tokenType == TOKEN_VARIADIC_DISCOUNT_PREFIX

    @classmethod
    def __packVariadicDiscounts(cls, bonus, complexToken, token):
        return createDiscountBonusModel(token)

    @classmethod
    def __packMasteryDiscountToken(cls, model, bonus, complexToken, token):
        model = BonusModel()
        model.setName('discount')
        model.setValue(token.id[len(MASTERY_CHALLENGE_DISCOUNT_TOKEN):])
        return model

    @classmethod
    def __getTooltipData(cls, *_):
        return createTooltipData()


class HODossierBonusUIPacker(DossierBonusUIPacker):

    @staticmethod
    def _getAchievementLabel(achievement):
        return backport.text(R.strings.holiday_ops.holidayOps.celebrityChallenge.rewardScreen.rewards.achievement.label(), name=achievement.getUserName())


class HOBaseBonusUIPacker(BaseBonusUIPacker):

    @classmethod
    def _getToolTip(cls, bonus):
        return [bonus.getTooltipData() or createTooltipData(bonus.getTooltip())]


class HOTmanTemplateBonusPacker(HOBaseBonusUIPacker):
    _isBigImageUsed = False

    @classmethod
    def _pack(cls, bonus):
        result = []
        for tokenID in bonus.getTokens():
            if tokenID.startswith(RECRUIT_TMAN_TOKEN_PREFIX):
                packed = cls.__packTmanTemplateToken(tokenID, bonus)
                if packed is not None:
                    result.append(packed)

        return result

    @classmethod
    def _getToolTip(cls, bonus):
        tooltipData = []
        for tokenID in bonus.getTokens():
            if tokenID.startswith(RECRUIT_TMAN_TOKEN_PREFIX):
                tooltipData.append(TooltipData(tooltip=None, isSpecial=True, specialAlias=HO_TOOLTIPS.HO_TANKMAN_NOT_RECRUITED, specialArgs=[tokenID]))

        return tooltipData

    @classmethod
    def _getContentId(cls, bonus):
        return [ BACKPORT_TOOLTIP_CONTENT_ID for tokenID in bonus.getTokens() if tokenID.startswith(RECRUIT_TMAN_TOKEN_PREFIX) ]

    @classmethod
    def __packTmanTemplateToken(cls, tokenID, bonus):
        recruitInfo = getRecruitInfo(tokenID)
        if recruitInfo is None:
            return
        else:
            groupName = recruitInfo.getGroupName()
            bonusImageName = cls.__getBonusImageName(recruitInfo)
            tankManFullName = recruitInfo.getFullUserName()
            model = RewardItemModel()
            cls._packCommon(bonus, model)
            model.setIcon(bonusImageName)
            model.setBigIcon('_'.join([bonusImageName, groupName]))
            model.setUserName(tankManFullName)
            model.setLabel(tankManFullName)
            model.setIsCollectionEntity(cls._isCollectionItem(groupName))
            cls._injectAwardID(model, groupName)
            return model

    @classmethod
    def __getBonusImageName(cls, recruitInfo):
        baseName = 'tank{}man'.format('wo' if recruitInfo.isFemale() else '')
        return baseName

    @classmethod
    def _injectAwardID(cls, item, postfix=None):
        if cls._isBigImageUsed and postfix:
            item.setIcon('_'.join([item.getIcon(), postfix]))


class HOVehicleCompensationBonusUIPacker(SimpleBonusUIPacker):

    @classmethod
    def packCompensation(cls, bonus):
        return cls._pack(bonus)[0]

    @classmethod
    def _getBonusModel(cls):
        return VehicleCompensationModel()


class HOCustomization3Dand2DbonusUIPacker(Customization3Dand2DbonusUIPacker):

    @classmethod
    def _packSingleBonus(cls, bonus, item, label):
        packed = super(HOCustomization3Dand2DbonusUIPacker, cls)._packSingleBonus(bonus, item, label)
        customization = bonus.getC11nItem(item)
        if customization.itemTypeID == GUI_ITEM_TYPE.STYLE:
            cls._packStyle(packed, customization.is3D)
        return packed

    @classmethod
    def _packStyle(cls, packed, is3Dstyle):
        if is3Dstyle:
            packed.setIcon(cls._3D_STYLE_ICON_NAME)


class HOVehiclesBonusUIPacker(VehiclesBonusUIPacker):

    @classmethod
    def _packVehicles(cls, bonus, vehicles):
        packedVehicles = []
        for vehicle, vehInfo in vehicles:
            compensation = bonus.compensation(vehicle, bonus)
            if compensation:
                packer = HOVehicleCompensationBonusUIPacker()
                for bonusComp in compensation:
                    compensationModel = packer.packCompensation(bonusComp)
                    compensationModel.setVehicleLvl(vehicle.level)
                    vehicleModel = compensationModel.compensatedItem
                    vehicleModel.setName(bonus.getName())
                    vehicleModel.setIsCompensation(bonus.isCompensation())
                    vehicleModel.setLabel(vehicle.shortUserName)
                    vehicleModel.setValue(vehicle.shortUserName)
                    packedVehicles.append(compensationModel)

            packedVehicles.append(cls._packVehicle(bonus, vehInfo, vehicle))

        return packedVehicles

    @classmethod
    def _packTooltip(cls, bonus, vehicle, vehInfo):
        compensation = bonus.compensation(vehicle, bonus)
        return first(cls._packCompensationTooltip(first(compensation), vehicle)) if bonus.compensation(vehicle, bonus) else super(HOVehiclesBonusUIPacker, cls)._packTooltip(bonus, vehicle, vehInfo)

    @classmethod
    def _packCompensationTooltip(cls, bonusComp, vehicle):
        tooltipDataList = super(HOVehiclesBonusUIPacker, cls)._packCompensationTooltip(bonusComp, vehicle)
        return [ cls.__convertCompensationTooltip(bonusComp, vehicle, tooltipData) for tooltipData in tooltipDataList ]

    @classmethod
    def _createUINameWithPrem(cls, bonus, isRent, isPremium):
        return bonus.getName() + VEHICLE_RENT_ICON_POSTFIX if isRent else bonus.getName()

    @classmethod
    def _packVehicleBonusModel(cls, bonus, vehInfo, isRent, vehicle):
        model = VehicleBonusModel()
        model.setName(cls._createUINameWithPrem(bonus, isRent, vehicle.isPremium))
        model.setIsCompensation(bool(bonus.compensation(vehicle, bonus)))
        cls.__fillVehicle(model, vehicle)
        return model

    @classmethod
    def __fillVehicle(cls, model, vehicle):
        model.setLabel(vehicle.userName)
        model.setVehicleName(vehicle.userName)
        model.setIsElite(vehicle.isElite)
        model.setType(vehicle.type)
        model.setVehicleLvl(vehicle.level)
        model.setValue(vehicle.shortUserName)
        model.setUserName(getNationLessName(vehicle.name))

    @classmethod
    def _getContentId(cls, bonus):
        outcome = []
        for vehicle, _ in bonus.getVehicles():
            compensation = bonus.compensation(vehicle, bonus)
            if compensation:
                outcome.append(R.views.common.tooltip_window.loot_box_compensation_tooltip.LootBoxVehicleCompensationTooltipContent())
            outcome.append(BACKPORT_TOOLTIP_CONTENT_ID)

        return outcome

    @classmethod
    def __convertCompensationTooltip(cls, bonusComp, vehicle, tooltipData):
        specialArgs = {'iconBefore': backport.image(R.images.gui.maps.shop.vehicles.c_180x135.dyn(getIconResourceName(getNationLessName(vehicle.name)))()),
         'labelBefore': '',
         'iconAfter': backport.image(R.images.gui.maps.icons.quests.bonuses.big.gold()),
         'labelAfter': bonusComp.getIconLabel(),
         'bonusName': bonusComp.getName(),
         'vehicleName': vehicle.shortUserName,
         'vehicleType': formatEliteVehicle(vehicle.isElite, vehicle.type),
         'isElite': vehicle.isElite,
         'vehicleLvl': int2roman(vehicle.level)}
        return createTooltipData(tooltip=tooltipData.tooltip, specialAlias=VEH_COMP_R_ID, specialArgs=specialArgs)


class HOPremVehiclesBonusUIPacker(HOVehiclesBonusUIPacker):

    @classmethod
    def _createUINameWithPrem(cls, bonus, isRent, isPremium):
        name = 'premiumTank' if isPremium else bonus.getName()
        return name + VEHICLE_RENT_ICON_POSTFIX if isRent else name


class _HOCelebrityCustomizationBonusUIPacker(HOCustomization3Dand2DbonusUIPacker):

    @classmethod
    def _packSingleBonus(cls, bonus, item, label):
        model = super(_HOCelebrityCustomizationBonusUIPacker, cls)._packSingleBonus(bonus, item, label)
        customization = bonus.getC11nItem(item)
        model.setLabel(customization.userName)
        model.setIntCD(customization.intCD)
        return model

    @classmethod
    def _getBonusModel(cls):
        return GuestRewardItemModel()

    @classmethod
    def _createBonusModel(cls):
        return GuestRewardItemModel()


class _HOLevelUpCustomizationBonusUIPacker(HOCustomization3Dand2DbonusUIPacker):

    @classmethod
    def _packSingleBonus(cls, bonus, item, label):
        model = super(_HOLevelUpCustomizationBonusUIPacker, cls)._packSingleBonus(bonus, item, label)
        customization = bonus.getC11nItem(item)
        model.setLabel(customization.userName)
        model.setIcon('_'.join([customization.itemFullTypeName, str(customization.id)]))
        model.setIntCD(customization.intCD)
        model.setName(customization.itemFullTypeName)
        return model

    @classmethod
    def _getBonusModel(cls):
        return GuestRewardItemModel()

    @classmethod
    def _createBonusModel(cls):
        return GuestRewardItemModel()


class _HOChallengeCustomizationBonusUIPacker(HOCustomization3Dand2DbonusUIPacker):

    @classmethod
    def _packSingleBonus(cls, bonus, item, label):
        model = super(_HOChallengeCustomizationBonusUIPacker, cls)._packSingleBonus(bonus, item, label)
        customization = bonus.getC11nItem(item)
        model.setIntCD(customization.intCD)
        if customization.itemTypeName == 'inscription' and int(model.getValue()) > 1:
            label = backport.text(R.strings.holiday_ops.holidayOps.celebrityChallenge.rewardScreen.inscriptions())
        elif customization.itemTypeName == 'projectionDecal' and int(model.getValue()) > 1:
            label = backport.text(R.strings.holiday_ops.holidayOps.celebrityChallenge.rewardScreen.projectionDecals())
        elif customization.itemTypeName == 'attachment':
            model.setRarity(customization.rarity)
            model.setIconName(customization.name)
            label = customization.userName
        elif customization.itemTypeName == 'style' and customization.is3D:
            label = backport.text(R.strings.holiday_ops.holidayOps.celebrityChallenge.rewardScreen.style_3d(), name=customization.userName)
        else:
            label = backport.text(R.strings.holiday_ops.holidayOps.celebrityChallenge.rewardScreen.dyn(customization.itemTypeName)(), name=customization.userName)
        model.setLabel(str(label))
        return model

    @classmethod
    def _getBonusModel(cls):
        return ProgressRewardItemModel()

    @classmethod
    def _createBonusModel(cls):
        return ProgressRewardItemModel()

    @classmethod
    def _pack(cls, bonus):
        mergedBonuses = cls.__preformat(bonus)
        result = []
        for cItems in mergedBonuses:
            cItem = first(cItems)
            label = getLocalizedBonusName(bonus.getC11nItem(cItem).itemTypeName)
            model = cls._packSingleBonus(bonus, cItem, label if label else '')
            value = sum([ item.get('value', 0) for item in cItems ])
            model.setValue(str(value))
            result.append(model)

        return result

    @classmethod
    def _getToolTip(cls, bonus):
        mergedBonuses = cls.__preformat(bonus)
        tooltipData = []
        for cItems in mergedBonuses:
            needCollapse = len(cItems) > 1
            if needCollapse:
                tooltipData.append(TooltipData(tooltip=None, isSpecial=True, specialAlias=HO_TOOLTIPS.SHORT_COLLAPSE_CUSTOMIZATION_ITEM_AWARD, specialArgs=[ bonus.getC11nItem(item).intCD for item in cItems ]))
            cItem = first(cItems)
            tooltipData.append(TooltipData(tooltip=None, isSpecial=True, specialAlias=TOOLTIPS_CONSTANTS.TECH_CUSTOMIZATION_ITEM_AWARD, specialArgs=CustomizationTooltipContext(itemCD=bonus.getC11nItem(cItem).intCD, context=bonus.getContext())))

        return tooltipData

    @staticmethod
    def __preformat(bonus):
        preformated = defaultdict(list)
        nonFormatted = []
        for cItem in bonus.getCustomizations():
            if cItem is None:
                continue
            customization = bonus.getC11nItem(cItem)
            if customization.itemTypeID == GUI_ITEM_TYPE.ATTACHMENT:
                attachment = [cItem]
                nonFormatted.append(attachment)
            if customization.itemTypeName == 'style':
                nonFormatted.append([cItem])
            preformated[customization.itemTypeID].append(cItem)

        return listvalues(preformated) + nonFormatted


class HOPiggyBankCustomizationBonusUIPacker(_HOChallengeCustomizationBonusUIPacker):

    @classmethod
    def _packSingleBonus(cls, bonus, item, label):
        model = super(HOPiggyBankCustomizationBonusUIPacker, cls)._packSingleBonus(bonus, item, label)
        customization = bonus.getC11nItem(item)
        label = backport.text(R.strings.holiday_ops.customizations.dyn(customization.itemTypeName)(), name=customization.userName)
        model.setLabel(str(label))
        return model


class HOChallengeTmanTemplateBonusPacker(HOTmanTemplateBonusPacker):
    _isBigImageUsed = True

    @classmethod
    def _packTmanTemplateToken(cls, tokenID, bonus):
        model = super(HOChallengeTmanTemplateBonusPacker, cls)._packTmanTemplateToken(tokenID, bonus)
        label = backport.text(R.strings.holiday_ops.holidayOps.celebrityChallenge.rewardScreen.tmanToken(), name=getRecruitInfo(tokenID).getFullUserName())
        model.setLabel(str(label))
        model.setType(getRecruitInfo(tokenID).getRecruitID())
        return model


class HOCelebrityTokenBonusUIPacker(HOTokenBonusUIPacker):

    @classmethod
    def _getTokenBonusType(cls, tokenID, complexToken):
        nyCoinToken = getCoinToken()
        lootbox = cls._itemsCache.items.tokens.getLootBoxByTokenID(tokenID)
        if tokenID == nyCoinToken:
            return nyCoinToken
        if tokenID in (CelebrityQuestTokenParts.SEAL_TOKEN, CelebrityQuestTokenParts.FULL_SEAL_TOKEN):
            return tokenID
        if tokenID.startswith(GuestsQuestsTokens.ACTION_TOKEN_PREFIX):
            return GuestsQuestsTokens.ACTION_TOKEN_PREFIX
        if tokenID == HOATMReward.SACK_OWNER_TOKEN:
            return HOATMReward.SACK_OWNER
        if tokenID == HOATMReward.MARKETPLACE_TOKEN:
            return HOATMReward.MARKETPLACE
        if tokenID in GuestsQuestsTokens.ECONOMIC_GUESTS_TOKENS:
            return GUEST_ECONOMIC_BONUS_ID
        return SackLootBox.TYPE if lootbox and lootbox.getType() in SackLootBox.TYPE else super(HOCelebrityTokenBonusUIPacker, cls)._getTokenBonusType(tokenID, complexToken)

    @classmethod
    def _getTokenBonusPackers(cls):
        mapping = super(HOCelebrityTokenBonusUIPacker, cls)._getTokenBonusPackers()
        mapping.update({CelebrityQuestTokenParts.SEAL_TOKEN: cls.__packHOChallengeMission,
         CelebrityQuestTokenParts.FULL_SEAL_TOKEN: cls.__packHOChallengeMission,
         GuestsQuestsTokens.ACTION_TOKEN_PREFIX: cls.__packHOCelebrityActionToken,
         getCoinToken(): cls.__packHOLootboxCoinToken,
         HOATMReward.SACK_OWNER: cls.__packHOSackOwnerUnlockToken,
         HOATMReward.MARKETPLACE: cls.__packHOMarketplaceUnlockToken,
         GUEST_ECONOMIC_BONUS_ID: cls.__packHOEconomicToken,
         SackLootBox.TYPE: None})
        return mapping

    @classmethod
    def _hasUniqueModel(cls, tokenType):
        return True if tokenType in (GuestsQuestsTokens.ACTION_TOKEN_PREFIX,
         getCoinToken(),
         HOATMReward.SACK_OWNER,
         HOATMReward.MARKETPLACE,
         GUEST_ECONOMIC_BONUS_ID,
         CelebrityQuestTokenParts.SEAL_TOKEN,
         CelebrityQuestTokenParts.FULL_SEAL_TOKEN) else super(HOCelebrityTokenBonusUIPacker, cls)._hasUniqueModel(tokenType)

    @classmethod
    def _getTooltipsPackers(cls):
        mapping = super(HOCelebrityTokenBonusUIPacker, cls)._getTooltipsPackers()
        mapping.update({CelebrityQuestTokenParts.SEAL_TOKEN: cls.__packEmptyToolTipData,
         CelebrityQuestTokenParts.FULL_SEAL_TOKEN: cls.__packEmptyToolTipData,
         GuestsQuestsTokens.ACTION_TOKEN_PREFIX: cls.__packEmptyToolTipData,
         getCoinToken(): cls.__packHOLootboxCoinToolTipData,
         HOATMReward.SACK_OWNER: cls.__packEmptyToolTipData,
         HOATMReward.MARKETPLACE: cls.__packEmptyToolTipData,
         GUEST_ECONOMIC_BONUS_ID: cls.__packEmptyToolTipData,
         SackLootBox.TYPE: cls.__packEmptyToolTipData})
        return mapping

    @classmethod
    def _getContentId(cls, bonus):
        bonusTokens = bonus.getTokens()
        result = []
        for tokenID in bonusTokens:
            complexToken = parseComplexToken(tokenID)
            tokenType = cls._getTokenBonusType(tokenID, complexToken)
            tooltipID = cls.__getTooltipId(tokenType)
            if tooltipID:
                result.append(tooltipID)
            result.extend(super(HOCelebrityTokenBonusUIPacker, cls)._getContentId(bonus))

        return result

    @classmethod
    def __getTooltipId(cls, tokenType):
        if tokenType in (CelebrityQuestTokenParts.SEAL_TOKEN, CelebrityQuestTokenParts.FULL_SEAL_TOKEN):
            return str(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_challenge_token_tooltip())
        elif tokenType == getCoinToken():
            return str(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_gift_machine_token_tooltip())
        elif tokenType == HOATMReward.SACK_OWNER:
            return str(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_guest_tooltip())
        elif tokenType == HOATMReward.MARKETPLACE:
            return str(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_marketplace_token_tooltip())
        else:
            return str(R.views.holiday_ops.mono.holiday_ops.tooltips.ho_economic_bonus_tooltip()) if tokenType == GUEST_ECONOMIC_BONUS_ID else None

    @classmethod
    def __packHOLootboxCoinToken(cls, bonus, complexToken, token):
        count = token.count
        if count < 0:
            return
        else:
            model = GuestRewardItemModel()
            cls._packCommon(bonus, model)
            lootbox = getHOCoins()
            if lootbox is None:
                return
            lootboxType = lootbox.getType()
            label = str(backport.text(R.strings.lootboxes.type.hoCoin()))
            model.setLabel(label)
            model.setValue(str(count))
            model.setIcon(lootboxType)
            model.setIconBig(backport.image(R.images.gui.maps.icons.quests.bonuses.big.hoCoin()))
            model.setIconSmall(backport.image(R.images.gui.maps.icons.quests.bonuses.small.hoCoin()))
            model.setTooltipContentId(cls.__getTooltipId(getCoinToken()))
            return model

    challengeTokenTypeMap = {CelebrityQuestTokenParts.SEAL: TokenType.SIMPLE,
     CelebrityQuestTokenParts.FULL_SEAL: TokenType.MASTERY}

    @classmethod
    def __packHOChallengeMission(cls, bonus, complexToken, token):
        model = IconBonusModel()
        parts = tuple(str(token.id).split(CelebrityQuestTokenParts.SEPARATOR))
        _, tokenPart = parts
        tokenName = cls.challengeTokenTypeMap[tokenPart].value
        label = backport.text(R.strings.holiday_ops.challengeTokenTooltip.title.dyn(tokenName)())
        model.setLabel(label)
        model.setName(tokenPart)
        model.setIcon(tokenName)
        model.setTooltipContentId(cls.__getTooltipId(token.id))
        return model

    @classmethod
    def __packHOCelebrityActionToken(cls, bonus, complexToken, token):
        count = bonus.getCount()
        if count < 0:
            return None
        else:
            model = GuestRewardItemModel()
            cls._packCommon(bonus, model)
            model.setHasNewActivity(not getHolidayOpsSetting(HolidayOps.HO_GUEST_ACTIVITY_SHOWN))
            model.setIcon(bonus.actionType())
            model.setValue(str(count))
            model.setLabel('{} Label'.format(bonus.actionType()))
            return model

    @classmethod
    def __packUnlockBonusToken(cls, bonus, rewardName):
        model = IconBonusModel()
        cls._packCommon(bonus, model)
        label = backport.text(R.strings.holiday_ops.quests.bonuses.dyn(rewardName).title())
        model.setLabel(label)
        model.setName(rewardName)
        model.setIcon(rewardName)
        model.setTooltipContentId(cls.__getTooltipId(rewardName))
        return model

    @classmethod
    def __packHOSackOwnerUnlockToken(cls, bonus, complexToken, token):
        return cls.__packUnlockBonusToken(bonus, HOATMReward.SACK_OWNER)

    @classmethod
    def __packHOMarketplaceUnlockToken(cls, bonus, complexToken, token):
        return cls.__packUnlockBonusToken(bonus, HOATMReward.MARKETPLACE)

    @classmethod
    def __packHOEconomicToken(cls, bonus, complexToken, token):
        model = IconBonusModel()
        label = backport.text(R.strings.holiday_ops.quests.bonuses.nyGuestEconomic.title())
        model.setName('addcEconomicBonuses')
        model.setValue(str(bonus.getCount()))
        model.setLabel(label)
        model.setTooltipContentId(cls.__getTooltipId(GUEST_ECONOMIC_BONUS_ID))
        return model

    @classmethod
    def __packHOLootboxCoinToolTipData(cls, complexToken, token, *args):
        lootbox = getHOCoins()
        return None if lootbox is None else createTooltipData(makeTooltip(header=lootbox.getUserName(), body=backport.text(R.strings.holiday_ops.quests.bonuses.hoCoin.body())))

    @classmethod
    def __packEmptyToolTipData(cls, *_):
        return []


class HOToyBonusUIPacker(HOBaseBonusUIPacker):
    __hoController = dependency.descriptor(IHolidayOpsController)

    @classmethod
    def _pack(cls, bonus):
        result = []
        toys = cls.__mergeToys(bonus.getValue())
        for toyId, toysData in viewitems(toys):
            result.append(cls._packSingleBonus(bonus, toyId, toysData['count'], toysData['newCount']))

        return result

    @classmethod
    def __mergeToys(cls, toys):
        result = {}
        for toysData in viewvalues(toys):
            newCount = toysData.pop('newCount', 0)
            for toyId in toysData:
                if result.get(toyId):
                    result[toyId]['count'] += toysData[toyId]
                    result[toyId]['newCount'] += newCount
                result[toyId] = {'count': toysData[toyId],
                 'newCount': newCount}

        return result

    @classmethod
    def _packSingleBonus(cls, bonus, toyId, count, newCount):
        toyInfo = CurrentToyInfo(toyId)
        model = HoToyIconBonusModel()
        model.setName(bonus.getName())
        model.setValue(str(count))
        model.setIcon(backport.image(toyInfo.getIcon(cls._getImageSize())))
        model.setBigIcon(backport.image(toyInfo.getIcon(cls._getBigImageSize())))
        model.setToyID(toyId)
        isNewToy = bool(newCount)
        model.setIsNew(isNewToy)
        return model

    @classmethod
    def _getToolTip(cls, bonus):
        result = []
        toys = bonus.getValue()
        for toyId, count in viewitems(toys):
            tooltipData = backport.createTooltipData(tooltip='', specialArgs=(toyId, count))
            result.append(tooltipData)

        return result

    @classmethod
    def _getContentId(cls, bonus):
        return [BACKPORT_TOOLTIP_CONTENT_ID] * len(bonus.getValue())

    @classmethod
    def _getImageSize(cls):
        return MEDIUM_AWARD_SIZE

    @classmethod
    def _getBigImageSize(cls):
        return LARGE_AWARD_SIZE


class HOToyBonusUIPackerExtra(HOToyBonusUIPacker):

    @classmethod
    def _getImageSize(cls):
        return EPIC_AWARD_SIZE


class HOPetsBonusUIPacker(SimpleBonusUIPacker):

    @classmethod
    def _pack(cls, bonus):
        result = []
        for petID in bonus.getValue():
            pet = SimpleBonus('pet', 1)
            result.append(cls._packSingleBonus(pet, petID))

        return result

    @classmethod
    def _packSingleBonus(cls, bonus, label):
        petId = label
        model = IconBonusModel()
        model.setName(bonus.getName())
        model.setValue(str(bonus.getValue()))
        model.setIcon('pet_{}'.format(petId))
        return model

    @classmethod
    def _getContentId(cls, bonus):
        return [str(R.views.mono.pet_system.tooltips.pet_tooltip())] * len(bonus.getValue())

    @classmethod
    def _getToolTip(cls, bonus):
        result = []
        for petID in bonus.getValue():
            result.append(backport.createTooltipData(specialArgs=(petID,)))

        return result


def getHOCelebityGuestAwardsBonusPacker():
    hoTokenPacker = HOCelebrityTokenBonusUIPacker()
    mapping = getDefaultBonusPackersMap()
    mapping.update({'customizations': _HOChallengeCustomizationBonusUIPacker(),
     'tokens': hoTokenPacker,
     'questTokenStory': hoTokenPacker,
     'questTokenAnim': hoTokenPacker,
     'questTokenDecoration': hoTokenPacker,
     'battleToken': hoTokenPacker,
     CurrentHOConstants.TOYS: HOToyBonusUIPacker()})
    return BonusUIPacker(mapping)


def _prepareBonuses(bonuses, packer, bonusCatchers, sortKey):
    zippedBonuses = []
    for bonus in bonuses:
        if not bonus.isShowInGUI():
            continue
        bonusList = packer.pack(bonus)
        bonusTooltipList = packer.getToolTip(bonus)
        bonusContentIdList = packer.getContentId(bonus)
        zippedBonuses.extend(lzip(bonusList, bonusTooltipList, bonusContentIdList))
        if bonusCatchers is not None:
            catcher = bonusCatchers.get(bonus.getName())
            if catcher is not None:
                catcher(bonus, bonusList)

    return sorted(zippedBonuses, key=sortKey) if sortKey is not None else zippedBonuses


def packBonusModelAndTooltipData(bonuses, bonusModelsList, packer=None, tooltipsData=None, bonusCatchers=None, sortKey=None):
    bonusesCount = 0
    bonusIndexTotal = 0
    if packer is None:
        mapping = getDefaultBonusPackersMap()
        packer = BonusUIPacker(mapping)
    zippedBonuses = _prepareBonuses(bonuses, packer, bonusCatchers, sortKey)
    for bonusModel, tooltipData, contentId in zippedBonuses:
        bonusModel.setIndex(bonusIndexTotal)
        bonusModelsList.addViewModel(bonusModel)
        bonusesCount += __getBonusCount(bonusModel)
        bonusIndexTotal += 1
        if tooltipsData is not None:
            tooltipIdx = str(len(tooltipsData))
            bonusModel.setTooltipId(tooltipIdx)
            tooltipsData[tooltipIdx] = tooltipData
            bonusModel.setTooltipContentId(str(contentId))

    return bonusesCount


_GUEST_BONUSES_ORDER = ({'getName': 'customizations',
  'getIcon': 'projectionDecal'},
 {'getName': 'customizations',
  'getIcon': 'style'},
 {'getName': 'customizations',
  'getIcon': 'inscription'},
 {'getName': 'premium_plus'},
 {'getName': 'battleToken',
  'getIconName': 'hoCoin'},
 {'getName': 'addcEconomicBonuses'},
 {'getName': 'questTokenAnim'},
 {'getName': 'questTokenStory'},
 {'getName': 'questTokenDecoration'})

def isBonusInOrder(bonus, bonusOrder):
    for criteria in bonusOrder:
        for method, value in viewitems(criteria):
            if hasattr(bonus, method) and value in str(getattr(bonus, method)()):
                return True

    return False


def formatedBonusSortOrder(bonus, bonusOrder):
    for index, criteria in enumerate(bonusOrder):
        for method, value in viewitems(criteria):
            if not hasattr(bonus, method) or value not in u'%s' % (getattr(bonus, method)(),):
                break
        else:
            return index

    return len(bonusOrder)


def guestQuestBonusSortOrder(bonusItems):
    bonus, _ = bonusItems
    return formatedBonusSortOrder(bonus, _GUEST_BONUSES_ORDER)


_CHALLENGE_BONUSES_ORDER = ({'getName': 'vehicles'},
 {'getName': 'pet'},
 {'getName': 'variadicDiscount',
  'getLevel': '5'},
 {'getName': 'variadicDiscount',
  'getLevel': '6'},
 {'getName': 'variadicDiscount',
  'getLevel': '7'},
 {'getName': 'variadicDiscount',
  'getLevel': '8'},
 {'getName': 'variadicDiscount',
  'getLevel': '9'},
 {'getName': 'variadicDiscount',
  'getLevel': '10'},
 {'getName': 'customizations',
  'getIcon': 'attachment'},
 {'getName': 'customizations',
  'getIcon': 'inscription'},
 {'getName': 'customizations',
  'getIcon': 'projectionDecal'},
 {'getName': 'customizations',
  'getIcon': 'style'},
 {'getName': 'tmanToken'},
 {'getName': 'dossier_achievement'},
 {'getName': 'dossier_badge'},
 {'getName': 'items',
  'getOverlayType': 'equipmentModernized_2'},
 {'getName': 'items',
  'getOverlayType': 'equipmentModernized_1'},
 {'getName': 'equipCoin'},
 {'getName': 'battleToken',
  'getIcon': 'hoCoin'},
 {'getName': 'credits'},
 {'getName': 'crystal'},
 {'getName': 'freeXP'})

def challengeQuestBonusSortOrder(bonusItems):
    bonus, _, __ = bonusItems
    return formatedBonusSortOrder(bonus, _CHALLENGE_BONUSES_ORDER)


def getHOCelebrityGuestRewardBonuses(rewards, sortKey=None, excludeTokensChecker=None):
    packer = getHOCelebityGuestAwardsBonusPacker()
    packedBonuses = []
    if rewards:
        bonuses = []
        for bonusType, bonusValue in viewitems(rewards):
            if bonusType == 'tokens' and excludeTokensChecker is not None:
                bonusValue = {k:v for k, v in viewitems(bonusValue) if not excludeTokensChecker(k)}
            bonus = getNonQuestBonuses(bonusType, bonusValue)
            bonuses.extend(bonus)

        for bonus in bonuses:
            packedBonuses.extend(lzip(packer.pack(bonus), packer.getToolTip(bonus)))

    if sortKey is not None:
        packedBonuses = sorted(packedBonuses, key=sortKey)
    return packedBonuses


class _HOCustomizationBonusUIPacker(CustomizationBonusUIPacker):

    @classmethod
    def _packSingleBonus(cls, bonus, item, label):
        model = RewardsModel()
        cls._packCommon(bonus, model)
        customization = bonus.getC11nItem(item)
        label = customization.userName
        model.setValue(str(item.get('value', 0)))
        model.setIcon(str(customization.itemTypeName))
        model.setLabel(label)
        model.setIsReceived(customization.isInInventory)
        return model


class _HOCustomizationCollapsedBonusUIPacker(_HOCustomizationBonusUIPacker):

    @classmethod
    def _pack(cls, bonus):
        mergedBonuses = cls.__preformat(bonus)
        result = []
        for cItems in mergedBonuses:
            cItem = first(cItems)
            label = getLocalizedBonusName(bonus.getC11nItem(cItem).itemTypeName)
            isReceived = any((bonus.getC11nItem(cItem).isInInventory for cItem in cItems))
            model = cls._packSingleBonus(bonus, cItem, label if label else '')
            model.setIsReceived(isReceived)
            mergedLen = len(cItems)
            value = mergedLen if mergedLen > 1 else cItem.get('value', 0)
            model.setValue(str(value))
            result.append(model)

        return result

    @classmethod
    def _getToolTip(cls, bonus):
        mergedBonuses = cls.__preformat(bonus)
        tooltipData = []
        for cItems in mergedBonuses:
            needCollapse = len(cItems) > 1
            if needCollapse:
                tooltipData.append(TooltipData(tooltip=None, isSpecial=True, specialAlias=HO_TOOLTIPS.SHORT_COLLAPSE_CUSTOMIZATION_ITEM_AWARD, specialArgs=[ bonus.getC11nItem(item).intCD for item in cItems ]))
            cItem = first(cItems)
            tooltipData.append(TooltipData(tooltip=None, isSpecial=True, specialAlias=TOOLTIPS_CONSTANTS.TECH_CUSTOMIZATION_ITEM_AWARD, specialArgs=CustomizationTooltipContext(itemCD=bonus.getC11nItem(cItem).intCD)))

        return tooltipData

    @staticmethod
    def __preformat(bonus):
        preformated = defaultdict(list)
        for cItem in bonus.getCustomizations():
            if cItem is None:
                continue
            itemTypeID = bonus.getC11nItem(cItem).itemTypeID
            preformated[itemTypeID].append(cItem)

        return listvalues(preformated)


def getHOMarketplaceAwardsBonusPacker():
    mapping = getDefaultBonusPackersMap()
    mapping.update({'customizations': _HOCustomizationBonusUIPacker()})
    return BonusUIPacker(mapping)


def getHOMarketplaceAwardsCollapsedBonusPacker():
    mapping = getDefaultBonusPackersMap()
    mapping.update({'customizations': _HOCustomizationCollapsedBonusUIPacker()})
    return BonusUIPacker(mapping)


def getHOMarketplaceRewardBonuses(bonuses, isMerge=False, sortKey=None):
    packer = getHOMarketplaceAwardsCollapsedBonusPacker() if isMerge else getHOMarketplaceAwardsBonusPacker()
    packedBonuses = []
    for bonus in bonuses:
        packedBonuses.extend(lzip(packer.pack(bonus), packer.getToolTip(bonus)))

    if sortKey:
        packedBonuses = sorted(packedBonuses, key=sortKey)
    return packedBonuses


def __getBonusCount(bonusModel):
    bonusName = bonusModel.getName()
    if bonusName in Currency.ALL or bonusName in ('vehicles', 'premiumTank', 'premiumTank_rent', 'style', 'style_3d', 'default'):
        return 1
    value = bonusModel.getValue()
    if not value:
        return 1
    if not value.isdigit():
        _logger.error('Failed to get bonus count. Bonus name: %s; value: %s', bonusName, value)
        return 1
    return int(value)


_HO_LEVELUP_BONUSES_ORDER = ('hoCoin',
 'vehicles',
 'customizations_style_3d',
 HOATMReward.SACK_OWNER,
 'tmanToken',
 'attachment',
 'customizations_style',
 'customizations',
 HOATMReward.MARKETPLACE,
 'booster_credits',
 'booster_xp',
 'booster_crew_xp') + CREW_BOOK_TYPES + CREEBOOK_NATION_ORDER + ('playerBadges', 'singleAchievements', 'slots', 'BlueprintUniversalFragmentCongrats') + BLUEPRINT_NATION_ORDER + ('BlueprintNationFragmentCongrats',)

def getHOLevelUpBonusSortOrder(bonus):
    bonusName = getAdvancedBonusName(bonus)
    return _HO_LEVELUP_BONUSES_ORDER.index(bonusName) if bonusName in _HO_LEVELUP_BONUSES_ORDER else len(_HO_LEVELUP_BONUSES_ORDER)


class _HOSackCustomizationBonusUIPacker(CustomizationBonusUIPacker):

    @classmethod
    def _packSingleBonus(cls, bonus, item, label):
        model = super(_HOSackCustomizationBonusUIPacker, cls)._packSingleBonus(bonus, item, label)
        customization = bonus.getC11nItem(item)
        model.setLabel(customization.userName)
        model.setBigIcon('_'.join([customization.itemFullTypeName, str(customization.id)]))
        model.setIntCD(customization.intCD)
        if customization.itemTypeName == 'attachment':
            model.setRarity(customization.rarity)
            model.setIconName(customization.name)
        return model

    @classmethod
    def _getBonusModel(cls):
        return BundleRewardItemModel()

    @classmethod
    def _createBonusModel(cls):
        return BundleRewardItemModel()


class _HOSackRandomBonusUIPacker(SimpleBonusUIPacker):

    @classmethod
    def _pack(cls, bonus):
        return [cls._packSingleBonus(bonus, '')]

    @classmethod
    def _getContentId(cls, bonus):
        return [R.views.holiday_ops.mono.holiday_ops.tooltips.ho_sack_random_reward_tooltip()]

    @classmethod
    def _getToolTip(cls, bonus):
        return [backport.createTooltipData()]


def getHOSackBonusPacker():
    mapping = getDefaultBonusPackersMap()
    mapping.update({'customizations': _HOSackCustomizationBonusUIPacker(),
     'randomHOBooklet': _HOSackRandomBonusUIPacker(),
     'randomHOGuide': _HOSackRandomBonusUIPacker(),
     'randomHOInstruction': _HOSackRandomBonusUIPacker(),
     'randomHOCrewInstruction': _HOSackRandomBonusUIPacker(),
     'randomHOToy': _HOSackRandomBonusUIPacker()})
    return BonusUIPacker(mapping)


def getHORandomsBonusPacker():
    mapping = getDefaultBonusPackersMap()
    mapping.update({'randomHOBooklet': _HOSackRandomBonusUIPacker(),
     'randomHOGuide': _HOSackRandomBonusUIPacker(),
     'randomHOInstruction': _HOSackRandomBonusUIPacker(),
     'randomHOToy': _HOSackRandomBonusUIPacker(),
     'randomHOCrewInstruction': _HOSackRandomBonusUIPacker()})
    return BonusUIPacker(mapping)


class _HOSackRewardCustomizationBonusUIPacker(CustomizationBonusUIPacker):

    @classmethod
    def _packSingleBonus(cls, bonus, item, label):
        model = super(_HOSackRewardCustomizationBonusUIPacker, cls)._packSingleBonus(bonus, item, label)
        customization = bonus.getC11nItem(item)
        model.setLabel(customization.userName)
        model.setItemType(customization.itemTypeName)
        count = int(item.get('value', 0))
        if count > 1:
            model.setValue(str(count))
        return model

    @classmethod
    def _getBonusModel(cls):
        return SackRewardModel()

    @classmethod
    def _createBonusModel(cls):
        return SackRewardModel()


def getNYSackRewardBonusPacker():
    mapping = getDefaultBonusPackersMap()
    mapping.update({'customizations': _HOSackRewardCustomizationBonusUIPacker(),
     CurrentHOConstants.TOYS: HOToyBonusUIPacker()})
    return BonusUIPacker(mapping)


class HOCurrenciesBonusUIPacker(CurrenciesBonusUIPacker):

    @classmethod
    def _getToolTip(cls, bonus):
        return [bonus.getTooltipData() or createTooltipData(bonus.getTooltip())]


class HORandomResourceBonusUIPacker(SimpleBonusUIPacker):

    @classmethod
    def _pack(cls, bonus):
        return [cls._packSingleBonus(bonus, '')]

    @classmethod
    def _getToolTip(cls, bonus):
        return [bonus.getTooltipData()]


class EntitlementBonusUIPacker(HOBaseBonusUIPacker):

    @classmethod
    def _pack(cls, bonus):
        entModel = TokenBonusModel()
        cls._packCommon(bonus, entModel)
        cls.__packCommonEntitlement(bonus, entModel)
        return [entModel]

    @classmethod
    def _getToolTip(cls, bonus):
        return [bonus.getTooltipData()]

    @classmethod
    def _getContentId(cls, bonus):
        return [BACKPORT_TOOLTIP_CONTENT_ID]

    @classmethod
    def __packCommonEntitlement(cls, bonus, model):
        value = bonus.getValue()
        model.setValue(str(value.amount))
        model.setUserName(bonus.getUserName(value.id))
        model.setIconSmall(bonus.getIconBySize(AWARDS_SIZES.SMALL))
        model.setIconBig(bonus.getIconBySize(AWARDS_SIZES.BIG))
        model.setLabel(bonus.getUserName(value.id))
