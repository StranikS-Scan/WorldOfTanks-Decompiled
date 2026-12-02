# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: grinch_progression/scripts/client/grinch_progression/gui/server_events/token_style_resources.py
from __future__ import absolute_import
import logging
import typing
from gui.impl import backport
from grinch_progression.gui.utils import GRINCH_TOKEN_STYLES, getGrinchTokenDescription, getGrinchTokenImage, getGrinchTokenName
_logger = logging.getLogger(__name__)
if typing.TYPE_CHECKING:
    from typing import Optional

class GrinchTokenStyleResources(object):
    __slots__ = ('_styleID',)

    def __init__(self, styleID):
        self._styleID = styleID

    def getImage(self, size):
        resource = getGrinchTokenImage(size, self._styleID)
        if resource is None:
            _logger.warning('Token style %s has no image resource for size %s, the icon will not be drawn', self._styleID, size)
            return
        else:
            return backport.image(resource)

    def getTitle(self):
        return getGrinchTokenName(self._styleID)

    def getDescription(self):
        return getGrinchTokenDescription(self._styleID)


def registerGrinchTokenStyleResources():
    from gui.shared.system_factory import registerTokenStyleResources
    for styleID in GRINCH_TOKEN_STYLES:
        registerTokenStyleResources(styleID, GrinchTokenStyleResources(styleID))
