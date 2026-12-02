# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/lobby/user_missions/__init__.py
from __future__ import absolute_import

def registerUmgPresenters():
    from gui.impl.gen import R
    from gui.shared.system_factory import registerDynamicUmgIntroPresenters, registerDynamicUmgInfoPagePresenters, registerDynamicUmgWinbackPresenters
    from holiday_ops.gui.impl.lobby.user_missions.presenters.info_page_presenter import InfoPagePresenter
    from holiday_ops.gui.impl.lobby.user_missions.presenters.intro_presenter import IntroPresenter
    from holiday_ops.gui.impl.lobby.user_missions.presenters.winback_intro_presenter import WinbackIntroPresenter
    userMissions = R.aliases.holiday_ops.user_missions
    registerDynamicUmgIntroPresenters(userMissions.HoIntro(), IntroPresenter)
    registerDynamicUmgInfoPagePresenters(userMissions.InfoPage(), InfoPagePresenter)
    registerDynamicUmgWinbackPresenters(userMissions.WinbackIntro(), WinbackIntroPresenter)


def registerHolidayBanner():
    from gui.impl.lobby.user_missions.hangar_widget.event_banners.event_banners_container import EventBannersContainer
    from gui.prb_control import prb_utils
    from holiday_ops.gui.impl.lobby.user_missions.presenters.holiday_banner import HolidayEventBanner
    EventBannersContainer().registerEventBanner(HolidayEventBanner)
    prb_utils.addBannerEntryPointValidatorMethod(HolidayEventBanner.NAME, HolidayEventBanner.isEntryPointAvailable, 'HolidayOpsPersonality')
    from gui.shared.system_factory import registerUserMissionPlugins
    from holiday_ops.gui.impl.lobby.user_missions.presenters.hangar_banner_presenter import HangarBannerPresenter
    registerUserMissionPlugins((HangarBannerPresenter,))
