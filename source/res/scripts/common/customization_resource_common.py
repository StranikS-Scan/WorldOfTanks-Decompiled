# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/common/customization_resource_common.py
CUSTOMIZATION_RESOURCE_CURRENCY_CODE = 'paintcoin'

def getCustomizationResourceExchangePrice(priceGroups, priceGroupTags):
    priceGroupTags = frozenset(priceGroupTags)
    tagMatches = [ group for group in priceGroups if frozenset(group['tags']) and frozenset(group['tags']).issubset(priceGroupTags) ]
    return tagMatches[0]['price'] if len(tagMatches) == 1 else 0
