# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/common/holiday_ops_common/items/collectibles_readers.py
from __future__ import absolute_import
from past.builtins import intern
import BigWorld
from holiday_ops_common.exception import HOSoftException
from holiday_ops_common.ho_constants import YEARS_INFO, ToyDropSources

def _readCollections(section):
    cfg = {}
    for name, subsection in section.items():
        cfg[name] = _readCollection(subsection)

    return cfg


def _readCollection(section):
    cfg = {intern('isEnabled'): False,
     intern('toys'): {}}
    domains = section.readString('domains', '')
    if not domains:
        return cfg
    domainList = domains.split()
    if BigWorld.component not in domainList:
        return cfg
    isEnabled = cfg['isEnabled'] = section.readBool('isEnabled', False)
    if not isEnabled:
        return cfg
    cfg['toys'] = _readToys(section['toys'], section.name)
    return cfg


def _readToys(section, collectionName=None):
    cfg = {}
    for _, subsection in section.items():
        toy = _readToy(subsection, collectionName)
        cfg[toy['id']] = toy

    return cfg


def _readToy(section, collectionName=None):
    cfg = {intern('collection'): collectionName} if collectionName else {}
    toyData = {intern(name):(section.readInt(name) if name == 'id' else intern(section.readString(name))) for name, subsection in section.items()}
    if collectionName and collectionName != 'defaultToys':
        if collectionName == YEARS_INFO.CURRENT_YEAR_STR:
            if toyData['dropSource'] not in ToyDropSources.ALL:
                raise HOSoftException('Invalid dropSource {}'.format(toyData['dropSource']))
    cfg.update(toyData)
    return cfg
