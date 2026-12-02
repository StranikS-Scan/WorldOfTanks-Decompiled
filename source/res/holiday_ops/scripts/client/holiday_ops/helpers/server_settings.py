# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/helpers/server_settings.py
from __future__ import absolute_import
import logging
from Event import EventManager, Event
from helpers import dependency
from holiday_ops_common.configs.battle_bonuses_config import BattleBonusesConfig
from holiday_ops_common.configs.celebrity_config import CelebrityConfig
from holiday_ops_common.configs.sack_owner_config import SackOwnerConfig
from holiday_ops_common.configs.general_config import GeneralConfig
from holiday_ops_common.configs.gift_machine_config import GiftMachineConfig
from holiday_ops_common.configs.guests_quests_config import GuestsQuestsConfig
from holiday_ops_common.configs.marketplace_config import MarketplaceConfig
from holiday_ops_common.configs.objects_config import ObjectsConfig
from holiday_ops_common.configs.piggy_bank_config import PiggyBankConfig
from holiday_ops_common.configs.resource_collecting_config import ResourceCollectingConfig
from holiday_ops_common.configs.mastery_challenge_reward_config import MasteryChallengeRewardConfig
from holiday_ops_common.settings import CONFIG_NAME as HO_CONFIG_NAME, BattleBonusesConsts, GeneralConsts, CelebrityConsts, MarketplaceConsts, GuestsQuestsConsts, ObjectsConsts, GiftMachineConsts, ResourceCollectingConsts, PiggyBankConsts, SackOwnerConsts, MasteryChallengeRewardConsts
from skeletons.gui.lobby_context import ILobbyContext
_logger = logging.getLogger(__name__)

class HolidayOpsServerSettings(object):
    __lobbyContext = dependency.descriptor(ILobbyContext)

    def __init__(self):
        super(HolidayOpsServerSettings, self).__init__()
        self.__hoConfig = {}
        self.__serverSettings = self.__lobbyContext.getServerSettings()
        self.__setInitialValues()
        self.__lobbyContext.onServerSettingsChanged += self.__onServerSettingsChanged
        if self.__serverSettings is not None:
            self.__serverSettings.onServerSettingsChange += self.__update
        self.__eventsManager = EventManager()
        self.onServerSettingsChanged = Event(self.__eventsManager)
        return

    def getBattleBonusConfig(self):
        return BattleBonusesConfig(self.__getHOConfig(BattleBonusesConsts.CONFIG_NAME))

    def getCelebrityConfig(self):
        return CelebrityConfig(self.__getHOConfig(CelebrityConsts.CONFIG_NAME))

    def getMarketplaceConfig(self):
        return MarketplaceConfig(self.__getHOConfig(MarketplaceConsts.CONFIG_NAME))

    def getGuestsQuestsConfig(self):
        return GuestsQuestsConfig(self.__getHOConfig(GuestsQuestsConsts.CONFIG_NAME))

    def getObjectsConfig(self):
        return ObjectsConfig(self.__getHOConfig(ObjectsConsts.CONFIG_NAME))

    def getGeneralConfig(self):
        return GeneralConfig(self.__getHOConfig(GeneralConsts.CONFIG_NAME))

    def getGiftMachineConfig(self):
        return GiftMachineConfig(self.__getHOConfig(GiftMachineConsts.CONFIG_NAME))

    def getResourceCollectingConfig(self):
        return ResourceCollectingConfig(self.__getHOConfig(ResourceCollectingConsts.CONFIG_NAME))

    def getPiggyBank(self):
        return PiggyBankConfig(self.__getHOConfig(PiggyBankConsts.CONFIG_NAME))

    def getSackOwnerConfig(self):
        return SackOwnerConfig(self.__getHOConfig(SackOwnerConsts.CONFIG_NAME))

    def getMasteryChallengeRewardConfig(self):
        return MasteryChallengeRewardConfig(self.__getHOConfig(MasteryChallengeRewardConsts.CONFIG_NAME))

    def fini(self):
        self.__lobbyContext.onServerSettingsChanged -= self.__onServerSettingsChanged
        if self.__serverSettings is not None:
            self.__serverSettings.onServerSettingsChange -= self.__update
        self.__serverSettings = None
        self.__eventsManager.clear()
        return

    def __onServerSettingsChanged(self, serverSettings):
        if self.__serverSettings is not None:
            self.__serverSettings.onServerSettingsChange -= self.__update
        self.__serverSettings = serverSettings
        self.__serverSettings.onServerSettingsChange += self.__update
        return

    def __getHOConfig(self, configName):
        return self.__hoConfig.get(configName, {})

    def __setInitialValues(self):
        settings = self.__serverSettings.getSettings()
        if HO_CONFIG_NAME in settings:
            _logger.debug(HO_CONFIG_NAME, settings[HO_CONFIG_NAME])
            self.__hoConfig = settings[HO_CONFIG_NAME]

    def __update(self, serverSettingsDiff):
        if HO_CONFIG_NAME in serverSettingsDiff:
            self.__hoConfig = serverSettingsDiff[HO_CONFIG_NAME]
            self.onServerSettingsChanged(serverSettingsDiff)
