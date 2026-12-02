# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/readers.py
from __future__ import absolute_import
import contextlib
from past.builtins import intern
from typing import Dict, List, Optional, Any
import ResMgr
from holiday_ops_common.items.components import SlotDescriptor, VariadicDiscountDescriptor, ToyTransformation, ToyModelOverride
from holiday_ops_common.exception import HOSoftException
from holiday_ops_common.ho_constants import TOY_TYPES, OBJECT_MIN_LEVEL, OBJECT_MAX_LEVEL, DEFAULT_OBJECT_UNLOCK_LEVEL

@contextlib.contextmanager
def openSection(path):
    try:
        yield ResMgr.openSection(path)
    finally:
        ResMgr.purge(path)


def _readSlotSection(section):
    cfg = {'id': section.readInt('id')}
    cfg['type'] = slotType = section.readString('type')
    if slotType not in TOY_TYPES:
        raise HOSoftException("Wrong slot type '%s'" % slotType)
    cfg['unlockLevelID'] = levelID = section.readInt('unlockLevelID', DEFAULT_OBJECT_UNLOCK_LEVEL)
    if not OBJECT_MIN_LEVEL <= levelID <= OBJECT_MAX_LEVEL:
        raise HOSoftException('Invalid level id: {}'.format(levelID))
    return cfg


def readSlots(xmlPath):
    cache = None
    with openSection(xmlPath) as section:
        if section is None:
            raise HOSoftException("Can't open '%s'" % xmlPath)
        subsections = section['slots'].values()
        numSlots = len(subsections)
        cache = [None] * numSlots
        for slotSec in subsections:
            cfg = _readSlotSection(slotSec)
            slotID = cfg['id']
            if not 0 <= slotID < numSlots:
                raise HOSoftException('Wrong slotID {}, {}'.format(slotID, numSlots))
            if cache[slotID] is not None:
                raise HOSoftException("Repeated slotID '%d'" % slotID)
            cache[slotID] = SlotDescriptor(cfg)

    return cache


def _readToyTransformationNode(node):
    toyTransformation = ToyTransformation(transform=node.readMatrix('transform') if node.has_key('transform') else None, modelOverride=ToyModelOverride.createModel(node))
    return (node.readString('node'), node.readString('object'), toyTransformation)


def _readToyTransformationsSection(section):
    nodes = {}
    for subSection in section.values():
        if subSection.name == 'node':
            nodeName, objectName, transformation = _readToyTransformationNode(subSection)
            nodes[intern(objectName), intern(nodeName)] = transformation

    return (section.readString('name'), nodes)


def buildVariadicDiscountsCache(xmlPath):
    section = ResMgr.openSection(xmlPath)
    if section is None:
        raise HOSoftException("Can't open '%s'" % xmlPath)
    cache = {}
    for vdSec in section.values():
        cfg = _readVariadicDiscount(vdSec)
        vdID = cfg['id']
        if vdID in cache:
            raise HOSoftException("Repeated variadic discount ID '%s'" % vdID)
        cache[vdID] = VariadicDiscountDescriptor(cfg['id'], cfg['firstGoodieId'], cfg['lastGoodieId'], cfg['level'])

    return cache


def _readVariadicDiscount(section):
    cfg = {}
    cfg['id'] = section.readString('id')
    cfg['firstGoodieId'] = section.readInt('firstGoodieId')
    cfg['lastGoodieId'] = section.readInt('lastGoodieId')
    cfg['level'] = section.readInt('level')
    return cfg
