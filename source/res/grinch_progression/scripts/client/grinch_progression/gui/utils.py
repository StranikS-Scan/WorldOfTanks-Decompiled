# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/gui/utils.py
from __future__ import absolute_import
from gui.impl import backport
from gui.impl.gen import R
GRINCH_TOKEN_STYLES = ('grinch', 'ny_gp')
GRINCH_TOKEN_STYLE_BY_ID = {'grinch:token': 'grinch'}
GRINCH_PROGRESSION_QUEST_PREFIX = 'grinch:progression:'

def getGrinchTokenImage(size, iconName):
    resource = R.images.grinch_progression.gui.maps.icons.quests.tokens.dyn(size).dyn(iconName)
    return resource() if resource.isValid() else None


def getGrinchTokenName(iconName):
    return backport.text(R.strings.grinch_progression.tokenTooltip.name.dyn(iconName)())


def getGrinchTokenDescription(iconName):
    return backport.text(R.strings.grinch_progression.tokenTooltip.description.dyn(iconName)())
