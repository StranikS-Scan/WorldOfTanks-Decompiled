# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/HolidayOpsPersonality.py
from __future__ import absolute_import
import logging
from functools import partial
from constants_utils import addBattleProgressCategory, addBonusMerger, addBonusReaders
from gui.Scaleform.framework.entities.View import ViewKey
from gui.impl.gen import R
from gui.prb_control.prb_utils import initScaleformGuiTypes
from gui.shared.system_factory import registerSpecialQuestsCheckers, registerLootBoxInfoPage, registerDynamicRandomHangarPresenters, registerQuestBuilder, registerC11nMessageLockAliases, registerLootBoxMainView, registerDynamicPetPromoInfoPresenters
from holiday_ops.constants import CELEBRITY_QUEST_GROUP
from holiday_ops.gui import ho_constants as gui_ho_constants
from holiday_ops.gui import registerHolidayOpsBonuses, registerHolidayOpsTextFormatters
from holiday_ops.gui.Scaleform import registerHolidayOpsScaleform
from holiday_ops.gui.battle_control.controllers.repository import registerHolidayOpsBattleRepo
from holiday_ops.gui.battle_results.economics.financial_report_packers import registerFinancialPackers
from holiday_ops.gui.battle_results.records import registerHOReplayRecordMap
from holiday_ops.gui.game_control import registerHolidayOpsControllers, registerHolidayOpsAwardControllers, registerHolidayOpsSMTypes, registerHolidayOpsTypes
from holiday_ops.gui.ho_constants import VIEW_ALIAS
from holiday_ops.gui.impl.lobby import registerHolidayOpsUtilWebAPI, registerHOLobby
from holiday_ops.gui.impl.lobby.battle_results.missions_progress.ho_pbs_challenge_progress import registerHoPbsProgressionPresenter
from holiday_ops.gui.impl.lobby.presenters.vignette_presenter import VignettePresenter
from holiday_ops.gui.impl.lobby.user_missions import registerUmgPresenters, registerHolidayBanner
from holiday_ops.gui.impl.lobby.presenters.pet_promo_info_presenter import PetPromoInfoPresenter
from holiday_ops.gui.server_events.event_helpers import isCelebrityQuest
from holiday_ops.gui.server_events.event_items import CelebrityQuestBuilder
from holiday_ops.gui.shop import registerShopBuyGold
from holiday_ops.messenger import registerHOFormatters
from holiday_ops.notification import registerHONotifications
from holiday_ops_common import ho_constants
from holiday_ops.gui.impl.lobby.helpers import registerHOBonusPackers
from holiday_ops_common.bonus_reader import readBonusHOToy
from holiday_ops_common.ho_constants import CurrentHOConstants, YEARS_INFO
from holiday_ops_common.optional_bonuses import mergeToys
from system_events import g_systemEvents
_logger = logging.getLogger(__name__)

def preInit():
    _logger.debug('preInit personality: %s', __name__)
    from holiday_ops_services_config import updateFestivityConfig, updateServicesConfig
    g_systemEvents.onFestivityConfigReady += updateFestivityConfig
    g_systemEvents.onDependencyConfigReady += updateServicesConfig
    initScaleformGuiTypes(gui_ho_constants, __name__)
    addBattleProgressCategory(ho_constants.BATTLE_PROGRESS_CATEGORY, __name__)
    registerHolidayOpsBattleRepo()
    registerHolidayOpsControllers()
    registerHolidayOpsAwardControllers()
    registerHolidayOpsSMTypes()
    registerHolidayOpsTypes()
    registerHolidayOpsTextFormatters()
    registerHolidayOpsBonuses()
    registerHOFormatters()
    registerHONotifications()
    registerHolidayOpsScaleform()
    registerHolidayOpsUtilWebAPI()
    registerSpecialQuestsCheckers(CELEBRITY_QUEST_GROUP, isCelebrityQuest)
    registerQuestBuilder(CelebrityQuestBuilder)
    registerFinancialPackers()
    registerHOBonusPackers()
    registerHOLobby()
    registerC11nMessageLockAliases(R.views.holiday_ops.mono.holiday_ops.main())
    registerShopBuyGold(__name__)
    addBonusReaders({CurrentHOConstants.TOY_BONUS: partial(readBonusHOToy, year=YEARS_INFO.CURRENT_YEAR)}, __name__)
    addBonusMerger({CurrentHOConstants.TOYS: mergeToys}, __name__)
    registerHOReplayRecordMap()
    registerLootBoxMainView(lambda : True, ViewKey(VIEW_ALIAS.HO_LOOT_BOXES_MAIN_VIEW))
    registerLootBoxInfoPage(lambda : True, ViewKey(VIEW_ALIAS.HO_LOOT_BOXES_INFO_VIEW))
    hangar = R.aliases.holiday_ops.hangar
    registerDynamicRandomHangarPresenters(hangar.Vignette(), VignettePresenter)
    registerDynamicPetPromoInfoPresenters(R.aliases.holiday_ops.pet_system.PromoInfo(), PetPromoInfoPresenter)
    registerUmgPresenters()
    registerHoPbsProgressionPresenter()
    registerHolidayBanner()


def init():
    from holiday_ops_common.items import collectibles, holiday_ops
    collectibles.init()
    holiday_ops.init()


def start():
    pass


def fini():
    from holiday_ops_services_config import updateFestivityConfig, updateServicesConfig
    g_systemEvents.onFestivityConfigReady -= updateFestivityConfig
    g_systemEvents.onDependencyConfigReady -= updateServicesConfig
