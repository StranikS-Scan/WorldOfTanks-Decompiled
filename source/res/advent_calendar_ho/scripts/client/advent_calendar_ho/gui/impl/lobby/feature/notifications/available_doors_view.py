# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: advent_calendar_ho/scripts/client/advent_calendar_ho/gui/impl/lobby/feature/notifications/available_doors_view.py
from __future__ import absolute_import
from advent_calendar.gui.impl.lobby.feature.notifications.available_doors_view import AvailableDoorsView as BaseAvailableDoorsView
from gui.impl import backport
from gui.impl.gen import R

class AvailableDoorsView(BaseAvailableDoorsView):
    _DESCRIPTION_RESOURCE = 'coui://advent_calendar_ho/gui/gameface/_dist/production/mono/plugins/lobby/advent_calendar_notification_description/advent_calendar_notification_description.js'
    _BACKGROUND_RESOURCE = 'coui://advent_calendar_ho/gui/gameface/_dist/production/mono/plugins/lobby/advent_calendar_notification_background/advent_calendar_notification_background.js'

    @property
    def rewardImagePath(self):
        return backport.image(R.images.advent_calendar_ho.gui.maps.icons.advent_calendar.notifications.reward())
