# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/server_events/awards_formatters.py
from __future__ import absolute_import
from typing import TYPE_CHECKING
from constants import PREMIUM_ENTITLEMENTS
from gui.Scaleform.locale.QUESTS import QUESTS
from gui.impl import backport
from gui.impl.gen import R
from gui.Scaleform.locale.RES_ICONS import RES_ICONS
from gui.server_events.awards_formatters import AwardsPacker, SimpleBonusFormatter, EPIC_AWARD_SIZE, PremiumDaysEpicBonusFormatter, getDefaultFormattersMap, GoodiesBonusFormatter, CrewBooksEpicBonusFormatter, RentVehiclesBonusFormatter, TmanTemplateBonusFormatter, BlueprintBonusFormatter, PreformattedBonus, formatCountLabel, LABEL_ALIGN, AWARDS_SIZES, ItemsBonusFormatter, CurrenciesBonusFormatter, TEXT_FORMATTERS, TokenBonusFormatter
from gui.shared.formatters import text_styles
from gui.shared.money import Currency
from holiday_ops.helpers.gift_machine_helper import getCoinID
from helpers import i18n
from holiday_ops.constants import HO_RANDOM_RESOURCE
if TYPE_CHECKING:
    from typing import Callable
    from gui.goodies.goodie_items import Booster, DemountKit
    from gui.server_events.bonuses import CurrenciesBonus
MEDIUM_AWARD_SIZE = 'medium'
LARGE_AWARD_SIZE = 'large'

class SimpleGiftMachineEpicBonusFormatter(SimpleBonusFormatter):

    @classmethod
    def _getLabel(cls, bonus):
        return str(bonus.getValue()) if bonus.getValue() else None

    @classmethod
    def _getImages(cls, bonus):
        size = EPIC_AWARD_SIZE
        return {size: bonus.getName()}


class PremiumDaysHOEpicBonusFormatter(PremiumDaysEpicBonusFormatter):

    @classmethod
    def _getLabel(cls, bonus):
        count = bonus.getValue()
        if count == 1:
            label = backport.text(R.strings.holiday_ops.reward.label.premiumDay())
        else:
            label = backport.text(R.strings.holiday_ops.reward.label.premiumDays(), count=count)
        return label


class PremiumDaysGiftMachineEpicBonusFormatter(PremiumDaysHOEpicBonusFormatter):

    @classmethod
    def _getUserName(cls, bonus):
        return cls._getLabel(bonus)


class GoodiesGiftMachineEpicBonusFormatter(GoodiesBonusFormatter):

    @classmethod
    def _getImages(cls, booster):
        size = EPIC_AWARD_SIZE
        return {size: booster.getFullNameForResource()}

    @classmethod
    def _getLabel(cls, bonus):
        return str(bonus.getValue()) if bonus.getValue() else None

    @classmethod
    def _getDemountKitImages(cls, demountKit):
        size = EPIC_AWARD_SIZE
        return {size: demountKit.demountKitGuiType}


class CrewBooksGiftMachineEpicBonusFormatter(CrewBooksEpicBonusFormatter):

    @classmethod
    def _getImages(cls, item):
        size = EPIC_AWARD_SIZE
        return {size: item.getBonusIconName()}


class HORentVehiclesBonusFormatter(RentVehiclesBonusFormatter):

    @classmethod
    def _getLabel(cls, vehicle):
        return vehicle.userName


class BlueprintHOBonusFormatter(BlueprintBonusFormatter):

    def _format(self, bonuses):
        bonus = [PreformattedBonus(bonusName=bonuses.getBlueprintName(), label=self._getLabel(bonuses), userName=bonuses.formatUserNameValue(), labelFormatter=self._getLabelFormatter(bonuses), images=self._getIcons(bonuses), tooltip=bonuses.getTooltip(), align=self._getLabelAlign(bonuses), isCompensation=self._isCompensation(bonuses), specialArgs=[bonuses.getBlueprintSpecialArgs()], isSpecial=True, specialAlias=bonuses.getBlueprintSpecialAlias())]
        return bonus

    @classmethod
    def _getLabel(cls, bonuses):
        return formatCountLabel(bonuses.getCount())

    @classmethod
    def _getLabelAlign(cls, bonuses):
        return LABEL_ALIGN.RIGHT

    def _getIcons(self, bonus):
        res = {}
        iconName = bonus.getImageCategory()
        for size in AWARDS_SIZES.ALL():
            sizeFolderResId = R.images.gui.maps.icons.blueprints.fragment.dyn(size, None)
            if sizeFolderResId is None and not sizeFolderResId.exists():
                res[size] = ''
            iconResId = sizeFolderResId.dyn(iconName, None)
            if iconResId is None and not iconResId.exists():
                res[size] = ''
            res[size] = backport.image(iconResId())

        return res


class CustomizationsNYBonusFormatter(SimpleBonusFormatter):

    @classmethod
    def _getImage(cls, c11nItem, size):
        iconName = c11nItem.itemTypeName
        return RES_ICONS.getBonusIcon(size, iconName)

    def _makePostprocessTags(self, c11nItem):
        return c11nItem.itemTypeName


class ItemsGiftMachineEpicBonusFormatter(ItemsBonusFormatter):

    @classmethod
    def _getImages(cls, item):
        size = EPIC_AWARD_SIZE
        return {size: item.getGUIEmblemID()}

    @classmethod
    def _getOverlayType(cls, item):
        size = EPIC_AWARD_SIZE
        return {size: item.getOverlayType()}

    @classmethod
    def _formatBonusLabel(cls, count):
        return count


class HOCurrenciesBonusFormatter(CurrenciesBonusFormatter):

    @classmethod
    def _getLabelFormatter(cls, bonus):
        return TEXT_FORMATTERS.get(bonus.getCode(), text_styles.stats)

    def _format(self, bonus):
        tooltipData = bonus.getTooltipData()
        return [PreformattedBonus(bonusName=bonus.getName(), label=self._getLabel(bonus), userName=self._getUserName(bonus), labelFormatter=self._getLabelFormatter(bonus), images=self._getImages(bonus), tooltip=tooltipData.tooltip, isSpecial=tooltipData.isSpecial, specialAlias=tooltipData.specialAlias, specialArgs=tooltipData.specialArgs, align=self._getLabelAlign(bonus), isCompensation=self._isCompensation(bonus), highlightType=self._getHighlightType(bonus), overlayType=self._getOverlayType(bonus), highlightIcon=self._getHighlightIcon(bonus), overlayIcon=self._getOverlayIcon(bonus), compensationReason=self._getCompensationReason(bonus))]


class HORandomResourceBonusFormatter(HOCurrenciesBonusFormatter):

    @classmethod
    def _getUserName(cls, bonus):
        return i18n.makeString(QUESTS.getBonusName(bonus.getName()))

    @classmethod
    def _getLabelFormatter(cls, bonus):
        return TEXT_FORMATTERS.get(text_styles.stats)


class HOCoinBonusFormatter(TokenBonusFormatter):

    @classmethod
    def _getImages(cls, bonus):
        return {AWARDS_SIZES.SMALL: bonus.getIconBySize(AWARDS_SIZES.SMALL),
         AWARDS_SIZES.BIG: bonus.getIconBySize(AWARDS_SIZES.BIG)}

    def _format(self, bonus):
        tooltipData = bonus.getTooltipData()
        return [PreformattedBonus(bonusName=bonus.getName(), label=self._getLabel(bonus), userName=self._getUserName(bonus), labelFormatter=self._getLabelFormatter(bonus), images=self._getImages(bonus), tooltip=tooltipData.tooltip, isSpecial=tooltipData.isSpecial, specialAlias=tooltipData.specialAlias, specialArgs=tooltipData.specialArgs, align=self._getLabelAlign(bonus), isCompensation=self._isCompensation(bonus), highlightType=self._getHighlightType(bonus), overlayType=self._getOverlayType(bonus), highlightIcon=self._getHighlightIcon(bonus), overlayIcon=self._getOverlayIcon(bonus), compensationReason=self._getCompensationReason(bonus))]

    @classmethod
    def _getUserName(cls, styleID):
        return backport.text(R.strings.lootboxes.type.nyCoin())

    @classmethod
    def _getLabelFormatter(cls, bonus):
        return TEXT_FORMATTERS.get(text_styles.stats)


class HOLootBoxBonusFormatter(TokenBonusFormatter):

    def _getFormattedBonus(self, tokenID, token, bonus):
        return None if tokenID in getCoinID() else super(HOLootBoxBonusFormatter, self)._getFormattedBonus(tokenID, token, bonus)


def getHOGiftFormatterMap():
    simpleGiftMachineEpicBonusFormatter = SimpleGiftMachineEpicBonusFormatter()
    premiumDaysHOEpicBonusFormatter = PremiumDaysGiftMachineEpicBonusFormatter()
    mapping = getDefaultFormattersMap()
    mapping.update({'currencies': HOCurrenciesBonusFormatter(),
     Currency.GOLD: simpleGiftMachineEpicBonusFormatter,
     Currency.CREDITS: simpleGiftMachineEpicBonusFormatter,
     Currency.EQUIP_COIN: simpleGiftMachineEpicBonusFormatter,
     PREMIUM_ENTITLEMENTS.BASIC: premiumDaysHOEpicBonusFormatter,
     PREMIUM_ENTITLEMENTS.PLUS: premiumDaysHOEpicBonusFormatter,
     'freeXP': simpleGiftMachineEpicBonusFormatter,
     'goodies': GoodiesGiftMachineEpicBonusFormatter(),
     'crewBooks': CrewBooksGiftMachineEpicBonusFormatter(),
     'vehicles': HORentVehiclesBonusFormatter(),
     'tmanToken': TmanTemplateBonusFormatter(),
     'blueprints': BlueprintHOBonusFormatter(),
     'customizations': CustomizationsNYBonusFormatter(),
     'items': ItemsGiftMachineEpicBonusFormatter(),
     HO_RANDOM_RESOURCE: HORandomResourceBonusFormatter(),
     'hoCoinToken': HOCoinBonusFormatter(),
     'lootBox': HOLootBoxBonusFormatter()})
    return mapping


def getHOGiftAwardsPacker():
    return AwardsPacker(getHOGiftFormatterMap())
