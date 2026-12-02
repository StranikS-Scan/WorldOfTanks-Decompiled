# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/notification/decorators.py
from datetime import datetime
import typing
import BigWorld
from CurrentVehicle import g_currentVehicle
from debug_utils import LOG_ERROR
from frameworks.wulf import WindowLayer
from PlayerEvents import g_playerEvents
from gifts.gifts_common import GiftEventID
from gui.ClientUpdateManager import g_clientUpdateManager
from gui.Scaleform.daapi.settings.views import VIEW_ALIAS
from gui.Scaleform.daapi.view.common.battle_royale.br_helpers import currentHangarIsBattleRoyale
from gui.Scaleform.framework.managers.loaders import g_viewOverrider
from gui.Scaleform.locale.INVITES import INVITES
from gui.clans.formatters import ClanSingleNotificationHtmlTextFormatter, ClanMultiNotificationsHtmlTextFormatter, ClanAppActionHtmlTextFormatter
from gui.clans.settings import CLAN_APPLICATION_STATES, CLAN_INVITE_STATES
from gui.customization.shared import isVehicleCanBeCustomized
from gui.impl import backport
from gui.impl.gen import R
from gui.prb_control import prbInvitesProperty, prbEntityProperty
from gui.prb_control.formatters.invites import getPrbInviteHtmlFormatter
from gui.server_events.events_helpers import getIdxFromQuestID
from gui.shared import EVENT_BUS_SCOPE, g_eventBus
from gui.shared.events import HangarSpacesSwitcherEvent, ViewEventType
from gui.shared.gui_items import GUI_ITEM_TYPE
from gui.shared.notifications import NotificationGroup, NotificationGuiSettings, NotificationPriorityLevel
from gui.shared.utils.functions import makeTooltip
from gui.paragons.paragons_constants import MESSAGE_ICONS
from gui.notify_center.settings import NOTIFY_CENTER_DEFAULT_ICON, NOTIFY_CENTER_POP_UP_BUTTON_WIDTH
from helpers import dependency, time_utils
from items import makeIntCompactDescrByID
from items.components.c11n_constants import CustomizationType
from messenger import g_settings
from messenger.formatters.users_messages import makeFriendshipRequestText
from messenger.m_constants import PROTO_TYPE, GFNotificationTemplates
from messenger.proto import proto_getter
from messenger.proto.xmpp.xmpp_constants import XMPP_ITEM_TYPE
from notification.settings import NOTIFICATION_BUTTON_STATE, NOTIFICATION_TYPE, makePathToIcon
from skeletons.gui.battle_matters import IBattleMattersController
from skeletons.gui.game_control import IBattlePassController, ICollectionsSystemController, IMapboxController, IResourceWellController, ISeniorityAwardsController, IEarlyAccessController, IParagonsController
from skeletons.gui.impl import IGuiLoader
from skeletons.gui.game_control import IGiftSystemController
from skeletons.gui.shared import IItemsCache
from skeletons.gui.web import IWebController
if typing.TYPE_CHECKING:
    from gui.shared.events import LoadViewEvent

def _makeShowTime():
    return BigWorld.time()


_ICONS_FIELDS = ('icon', 'defaultIcon', 'bgIcon')

def _getClanName(clanInfo):
    return '[{}] {}'.format(clanInfo[1], clanInfo[0])


class _NotificationDecorator(object):
    __slots__ = ('_entityID', '_entity', '_settings', '_vo', '_isOrderChanged')

    def __init__(self, entityID, entity=None, settings=None):
        super(_NotificationDecorator, self).__init__()
        self._isOrderChanged = False
        self._entityID = entityID
        self._entity = entity
        self._settings = settings
        self._make(entity, settings)

    def __repr__(self):
        return '{0:>s}(typeID = {1:n}, entityID = {2:n})'.format(self.__class__.__name__, self.getType(), self.getID())

    def __cmp__(self, other):
        return cmp(self.getOrder(), other.getOrder()) if isinstance(other, _NotificationDecorator) else -1

    def __eq__(self, other):
        return isinstance(other, _NotificationDecorator) and self.getType() == other.getType() and self.getID() == other.getID()

    def clear(self):
        self._entityID = 0
        self._entity = None
        self._vo.clear()
        self._settings = None
        return

    def getID(self):
        return self._entityID

    def getEntity(self):
        return self._entity

    def getSavedData(self):
        return None

    def getType(self):
        return NOTIFICATION_TYPE.UNDEFINED

    @staticmethod
    def isPinned():
        return False

    def getGroup(self):
        return NotificationGroup.INFO

    def getSettings(self):
        return self._settings

    def getPriorityLevel(self):
        result = NotificationPriorityLevel.MEDIUM
        if self._settings:
            result = self._settings.priorityLevel
        return result

    def isAlert(self):
        result = False
        if self._settings:
            result = self._settings.isAlert
        return result

    def isNotify(self):
        result = False
        if self._settings:
            result = self._settings.isNotify
        return result

    def onlyNCList(self):
        result = False
        if self._settings:
            result = self._settings.onlyNCList
        return result

    def onlyPopUp(self):
        result = False
        if self._settings:
            result = self._settings.onlyPopUp
        return result

    def showAt(self):
        if self._settings:
            result = self._settings.showAt
        else:
            result = _makeShowTime()
        return result

    def isOrderChanged(self):
        return self._isOrderChanged

    def isShouldCountOnlyOnce(self):
        return False

    def update(self, entity):
        self._entity = entity

    def getListVO(self, newId=None):
        vo = self._vo.copy()
        if newId is not None:
            vo['entityID'] = newId
        return vo

    def getPopUpVO(self, newId=None):
        vo = self.getListVO(newId)
        lifeTime = 0
        if self._settings is not None:
            lifeTime = vo['message'].get('lifeTime', 0) or self._settings.lifeTime or getattr(self._settings.auxData, 'timeoutMS', 0)
        settings = g_settings.lobby.serviceChannel
        if self.getPriorityLevel() == NotificationPriorityLevel.HIGH:
            vo['lifeTime'] = lifeTime or settings.highPriorityMsgLifeTime
            vo['hidingAnimationSpeed'] = settings.highPriorityMsgAlphaSpeed
        else:
            vo['lifeTime'] = lifeTime or settings.mediumPriorityMsgLifeTime
            vo['hidingAnimationSpeed'] = settings.mediumPriorityMsgAlphaSpeed
        return vo

    def getButtonLayout(self):
        return tuple()

    def getOrder(self):
        return (self.showAt(), 0)

    def _make(self, entity=None, settings=None):
        self._vo = {}
        self._settings = settings

    def getCounterInfo(self):
        return (self.getGroup(),
         self.getType(),
         self.getID(),
         self.isShouldCountOnlyOnce())

    def decrementCounterOnHidden(self):
        return True

    def resetCounter(self):
        return True

    def getCount(self):
        pass

    def updateCounter(self):
        return False


class SearchCriteria(_NotificationDecorator):
    __slots__ = ('_typeID',)

    def __init__(self, typeID, itemID):
        super(SearchCriteria, self).__init__(itemID)
        self._typeID = typeID

    def clear(self):
        super(SearchCriteria, self).clear()
        self._typeID = 0

    def getType(self):
        return self._typeID


class MessageDecorator(_NotificationDecorator):

    def __init__(self, entityID, entity=None, settings=None, model=None):
        self._model = model
        super(MessageDecorator, self).__init__(entityID, entity, settings)

    def getSavedData(self):
        return self._vo['message'].get('savedData')

    def getType(self):
        return NOTIFICATION_TYPE.MESSAGE

    def getGroup(self):
        return self._settings.groupID

    def update(self, formatted):
        super(MessageDecorator, self).update(formatted)
        self._make(formatted)

    def getOrder(self):
        return (self.showAt(), self._entityID)

    def _make(self, formatted=None, settings=None):
        if settings:
            self._settings = settings
            if not self._settings.showAt:
                self._settings.showAt = _makeShowTime()
        message = formatted.copy() if formatted else {}
        for key in _ICONS_FIELDS:
            if key in message:
                message[key] = makePathToIcon(message[key])
            message[key] = ''

        self._vo = {'typeID': self.getType(),
         'entityID': self.getID(),
         'message': message,
         'notify': self.isNotify()}


class RecruitReminderMessageDecorator(MessageDecorator):

    def __init__(self, entityID, message, savedData, msgPrLevel=NotificationPriorityLevel.LOW):
        entity = g_settings.msgTemplates.format('RecruitReminder', ctx={'text': message}, data={'savedData': savedData})
        settings = NotificationGuiSettings(isNotify=True, priorityLevel=msgPrLevel)
        super(RecruitReminderMessageDecorator, self).__init__(entityID, entity, settings)

    def isShouldCountOnlyOnce(self):
        return True

    def getType(self):
        return NOTIFICATION_TYPE.RECRUIT_REMINDER

    def getGroup(self):
        return NotificationGroup.OFFER

    def getSavedData(self):
        return self._vo['message'].get('savedData', {})


class EmailConfirmationReminderMessageDecorator(MessageDecorator):

    def __init__(self, entityID, message):
        entity = g_settings.msgTemplates.format('EmailConfirmationReminder', ctx={'text': message})
        settings = NotificationGuiSettings(isNotify=True)
        super(EmailConfirmationReminderMessageDecorator, self).__init__(entityID, entity, settings)

    def isShouldCountOnlyOnce(self):
        return True

    def getType(self):
        return NOTIFICATION_TYPE.EMAIL_CONFIRMATION_REMINDER

    def getGroup(self):
        return NotificationGroup.OFFER


class PsaCoinReminderMessageDecorator(MessageDecorator):

    def __init__(self, entityID, coinCount, msgPrLevel=NotificationPriorityLevel.LOW):
        entity = g_settings.msgTemplates.format('PsaCoinReminder', ctx={'count': str(coinCount)}, data={'savedData': coinCount})
        settings = NotificationGuiSettings(isNotify=True, priorityLevel=msgPrLevel)
        super(PsaCoinReminderMessageDecorator, self).__init__(entityID, entity, settings)

    def getType(self):
        return NOTIFICATION_TYPE.PSACOIN_REMINDER

    def getGroup(self):
        return NotificationGroup.OFFER

    def getSavedData(self):
        return self._vo['message'].get('savedData', 0)


class LockButtonMessageDecorator(MessageDecorator):

    def __init__(self, entityID, entity=None, settings=None, model=None):
        super(LockButtonMessageDecorator, self).__init__(entityID, entity, settings, model)
        g_eventBus.addListener(ViewEventType.LOAD_VIEW, self._viewLoaded, EVENT_BUS_SCOPE.LOBBY)
        g_playerEvents.onEnqueued += self._onEqueued
        g_playerEvents.onDequeued += self._onDequeued
        g_viewOverrider.onViewOverriden += self._onViewOverriden
        self._updateButtonsState(self.prbEntity and self.prbEntity.isInQueue())

    def clear(self):
        super(LockButtonMessageDecorator, self).clear()
        g_eventBus.removeListener(ViewEventType.LOAD_VIEW, self._viewLoaded, EVENT_BUS_SCOPE.LOBBY)
        g_playerEvents.onEnqueued -= self._onEqueued
        g_playerEvents.onDequeued -= self._onDequeued
        g_viewOverrider.onViewOverriden -= self._onViewOverriden

    def update(self, formatted):
        _NotificationDecorator.update(self, formatted)

    @prbEntityProperty
    def prbEntity(self):
        pass

    def _onEqueued(self, _):
        self._updateButtonsState(lock=True)

    def _onDequeued(self, _):
        self._updateButtonsState(lock=False)

    def _make(self, formatted=None, settings=None):
        super(LockButtonMessageDecorator, self)._make(formatted, settings)
        self._updateButtons(None)
        return

    def _getLockAliases(self):
        pass

    def _updateButtons(self, _):
        self._updateButtonsState(lock=False)

    def _viewLoaded(self, event):
        if event.alias in self._getLockAliases():
            self._updateButtonsState(lock=True)
        elif VIEW_ALIAS.LOBBY_HANGAR == event.alias:
            self._updateButtons(event)

    def _onViewOverriden(self, alias, *_):
        if VIEW_ALIAS.LOBBY_HANGAR == alias:
            self._updateButtons(None)
        return

    def _updateButtonsState(self, lock=False):
        if self._entity is None or not self._entity.get('buttonsLayout'):
            return
        else:
            state = NOTIFICATION_BUTTON_STATE.VISIBLE if lock else NOTIFICATION_BUTTON_STATE.DEFAULT
            self._entity.setdefault('buttonsStates', {}).update({'submit': state})
            if self._model is not None:
                self._model.updateNotification(self.getType(), self._entityID, self._entity, False)
            return


class C11nMessageDecorator(LockButtonMessageDecorator):
    itemsCache = dependency.descriptor(IItemsCache)

    def __init__(self, entityID, entity=None, settings=None, model=None):
        super(C11nMessageDecorator, self).__init__(entityID, entity, settings, model)
        g_clientUpdateManager.addCallbacks({'inventory': self._updateButtons,
         'cache.vehsLock': self._updateButtons})
        g_eventBus.addListener(HangarSpacesSwitcherEvent.SWITCH_TO_HANGAR_SPACE, self._changeHangarSpace, EVENT_BUS_SCOPE.LOBBY)

    def clear(self):
        super(C11nMessageDecorator, self).clear()
        g_clientUpdateManager.removeObjectCallbacks(self)
        g_eventBus.removeListener(HangarSpacesSwitcherEvent.SWITCH_TO_HANGAR_SPACE, self._changeHangarSpace, EVENT_BUS_SCOPE.LOBBY)

    def _updateButtons(self, *_):
        self._updateButtonsState(lock=self._getIsLocked())

    def _changeHangarSpace(self, *args, **kwargs):
        self._updateButtonsState(lock=self._getIsLocked())

    def _getLockAliases(self):
        return (VIEW_ALIAS.HERO_VEHICLE_PREVIEW,) + super(C11nMessageDecorator, self)._getLockAliases()

    def _getIsLocked(self):
        isLocked = True
        vehicle = self._getVehicle()
        if not currentHangarIsBattleRoyale() and vehicle is not None and vehicle.isCustomizationEnabled():
            isLocked = self._entity.get('savedData', {}).get('toStyle', False) and not isVehicleCanBeCustomized(vehicle, GUI_ITEM_TYPE.STYLE)
        return isLocked

    def _getVehicle(self):
        vehicle = None
        if self.itemsCache is not None and self.itemsCache.isSynced():
            savedData = self._entity.get('savedData')
            if savedData is not None:
                vehicleIntCD = savedData.get('vehicleIntCD')
                if vehicleIntCD is not None:
                    vehicle = self.itemsCache.items.getItemByCD(vehicleIntCD)
        return vehicle


class C11nProgressiveItemDecorator(C11nMessageDecorator):
    lockedButtonTooltip = makeTooltip(body=backport.text(R.strings.vehicle_customization.progressiveItemReward.gotoCustomizationButton.disabled.tooltip()))

    def _updateButtonsState(self, lock=False):
        super(C11nProgressiveItemDecorator, self)._updateButtonsState(lock)
        self.__setTooltip(lock)

    def __setTooltip(self, isLocked):
        if self._entity is None:
            return
        else:
            buttonsLayout = self._entity.get('buttonsLayout')
            if isLocked and not buttonsLayout[0].get('tooltip'):
                tooltip = self.lockedButtonTooltip
                buttonsLayout[0]['tooltip'] = tooltip
            if not isLocked and buttonsLayout[0].get('tooltip'):
                buttonsLayout[0]['tooltip'] = ''
            return


class C2DProgressionStyleDecorator(C11nMessageDecorator):

    def __init__(self, entityID, entity=None, settings=None, model=None):
        super(C2DProgressionStyleDecorator, self).__init__(entityID, entity, settings, model)
        g_currentVehicle.onChanged += self._updateButtons

    def clear(self):
        g_currentVehicle.onChanged -= self._updateButtons
        super(C2DProgressionStyleDecorator, self).clear()

    def _getIsLocked(self):
        isLocked = super(C2DProgressionStyleDecorator, self)._getIsLocked()
        if isLocked:
            return isLocked
        style = self.itemsCache.items.getItemByCD(makeIntCompactDescrByID('customizationItem', CustomizationType.STYLE, self._entity['savedData']['styleID']))
        return not style.mayInstall(self._getVehicle())

    def _getVehicle(self):
        return g_currentVehicle.item if self.itemsCache is not None and self.itemsCache.isSynced() else None


class PrbInviteDecorator(_NotificationDecorator):
    __slots__ = ('_createdAt',)

    @prbInvitesProperty
    def prbInvites(self):
        return None

    def __init__(self, invite):
        self._createdAt = invite.getCreateTime()
        super(PrbInviteDecorator, self).__init__(invite.clientID, invite)

    def clear(self):
        self._createdAt = 0
        super(PrbInviteDecorator, self).clear()

    def getSavedData(self):
        return self.getID()

    def getType(self):
        return NOTIFICATION_TYPE.INVITE

    def getGroup(self):
        return NotificationGroup.INVITE

    def update(self, entity):
        super(PrbInviteDecorator, self).update(entity)
        self._make(entity)

    def getOrder(self):
        return (self.showAt(), self._createdAt)

    def _make(self, invite=None, settings=None):
        invite = invite or self.prbInvites.getInvite(self._entityID)
        if not invite:
            LOG_ERROR('Invite not found', self._entityID)
            self._vo = {}
            self._settings = NotificationGuiSettings(False, NotificationPriorityLevel.LOW, showAt=_makeShowTime())
            return
        if not invite.showAt or invite.isActive():
            if invite.showAt > 0:
                self._isOrderChanged = True
            invite.showAt = _makeShowTime()
        if invite.isActive():
            self._settings = NotificationGuiSettings(True, NotificationPriorityLevel.HIGH, showAt=invite.showAt)
        else:
            self._settings = NotificationGuiSettings(False, NotificationPriorityLevel.LOW, showAt=invite.showAt)
        formatter = getPrbInviteHtmlFormatter(invite)
        canAccept = formatter.canAcceptInvite(invite)
        canDecline = self.prbInvites.canDeclineInvite(invite)
        if canAccept or canDecline:
            submitState = cancelState = NOTIFICATION_BUTTON_STATE.VISIBLE
            if canAccept:
                submitState |= NOTIFICATION_BUTTON_STATE.ENABLED
            if canDecline:
                cancelState |= NOTIFICATION_BUTTON_STATE.ENABLED
        else:
            submitState = cancelState = 0
        message = g_settings.msgTemplates.format('invite', ctx={'text': formatter.getText(invite)}, data={'timestamp': invite.createTime,
         'icon': formatter.getIconPath(invite, pathMaker=makePathToIcon),
         'defaultIcon': makePathToIcon('prebattleInviteIcon'),
         'buttonsStates': {'submit': submitState,
                           'cancel': cancelState}})
        message = formatter.updateTooltips(invite, canAccept, message)
        self._vo = {'typeID': self.getType(),
         'entityID': self.getID(),
         'message': message,
         'notify': self.isNotify(),
         'auxData': []}


class FriendshipRequestDecorator(_NotificationDecorator):
    __slots__ = ('_receivedAt',)

    def __init__(self, user):
        self._receivedAt = None
        super(FriendshipRequestDecorator, self).__init__(user.getID(), entity=user, settings=NotificationGuiSettings(True, NotificationPriorityLevel.HIGH, showAt=_makeShowTime()))
        return

    @proto_getter(PROTO_TYPE.XMPP)
    def proto(self):
        return None

    def getType(self):
        return NOTIFICATION_TYPE.FRIENDSHIP_RQ

    def getGroup(self):
        return NotificationGroup.INVITE

    def getOrder(self):
        return (self.showAt(), self._receivedAt)

    def update(self, user):
        super(FriendshipRequestDecorator, self).update(user)
        self._make(user=user, settings=NotificationGuiSettings(False, NotificationPriorityLevel.LOW, showAt=self.showAt()))

    def _make(self, user=None, settings=None):
        if settings:
            self._settings = settings
        contacts = self.proto.contacts
        if user.getItemType() in XMPP_ITEM_TYPE.SUB_PENDING_ITEMS:
            self._receivedAt = user.getItem().receivedAt()
        canCancel, error = contacts.canCancelFriendship(user)
        if canCancel:
            canApprove, error = contacts.canApproveFriendship(user)
        else:
            canApprove = False
        if canApprove or canCancel:
            submitState = cancelState = NOTIFICATION_BUTTON_STATE.VISIBLE
            if canApprove:
                submitState |= NOTIFICATION_BUTTON_STATE.ENABLED
            if canCancel:
                cancelState |= NOTIFICATION_BUTTON_STATE.ENABLED
            self._settings.isNotify = True
            self._settings.priorityLevel = NotificationPriorityLevel.HIGH
        else:
            submitState = cancelState = NOTIFICATION_BUTTON_STATE.HIDDEN
        message = g_settings.msgTemplates.format('friendshipRequest', ctx={'text': makeFriendshipRequestText(user, error)}, data={'timestamp': self._receivedAt,
         'icon': makePathToIcon('friendshipIcon'),
         'buttonsStates': {'submit': submitState,
                           'cancel': cancelState}})
        self._vo = {'typeID': self.getType(),
         'entityID': self.getID(),
         'message': message,
         'notify': self.isNotify(),
         'auxData': []}


class NotifyCenterPopUpDecorator(_NotificationDecorator):
    __slots__ = ('_itemName', '__receivedAt')

    def __init__(self, entityID, item, offset=0, receivedAt=None):
        super(NotifyCenterPopUpDecorator, self).__init__(entityID, item, NotificationGuiSettings(item.isNotify(), item.getPriority(), showAt=_makeShowTime() + offset))
        self.__receivedAt = receivedAt

    def getType(self):
        return NOTIFICATION_TYPE.NOTIFY_CENTER_POP_UP

    def getGroup(self):
        return self.getEntity().getGroup()

    def getOrder(self):
        timeCriteria = self.__receivedAt or self.showAt()
        return (timeCriteria, self._entityID)

    def getSavedData(self):
        return self._itemName

    def update(self, item):
        super(NotifyCenterPopUpDecorator, self).update(item)
        self._make(item)

    def _make(self, item=None, settings=None):
        self._itemName = item.getName()
        if settings:
            self._settings = settings
        layout, states = self._makeButtonsLayout(item)
        topic = item.getTopic()
        if topic:
            topic = g_settings.htmlTemplates.format('notificationsCenterTopic', ctx={'topic': topic})
        body = item.getBody()
        note = item.getNote()
        if note:
            body += g_settings.htmlTemplates.format('notificationsCenterNote', ctx={'note': note})
        bgSource, (_, bgHeight) = item.getLocalBG()
        message = g_settings.msgTemplates.format('notifyCenterNotification_v2', ctx={'topic': topic,
         'body': body}, data={'icon': makePathToIcon(item.getLocalIcon()),
         'defaultIcon': makePathToIcon(NOTIFY_CENTER_DEFAULT_ICON),
         'bgIcon': {None: makePathToIcon(bgSource)},
         'bgIconHeight': bgHeight,
         'buttonsLayout': layout,
         'buttonsStates': states})
        self._vo = {'typeID': self.getType(),
         'entityID': self.getID(),
         'message': message,
         'notify': self.isNotify(),
         'auxData': []}
        return

    def _makeButtonsLayout(self, item):
        layout = []
        states = {}
        seq = ['submit', 'cancel']
        for _, button in enumerate(item.getButtons()):
            if not seq:
                LOG_ERROR('Button is ignored to display', button)
                continue
            buttonType = seq.pop(0)
            layout.append({'label': button.label,
             'type': buttonType,
             'action': button.action,
             'width': NOTIFY_CENTER_POP_UP_BUTTON_WIDTH})
            if button.visible:
                state = NOTIFICATION_BUTTON_STATE.ENABLED | NOTIFICATION_BUTTON_STATE.VISIBLE
            else:
                state = NOTIFICATION_BUTTON_STATE.HIDDEN
            states[buttonType] = state

        return (layout, states)


class _ClanBaseDecorator(_NotificationDecorator):
    __slots__ = ('_createdAt',)

    def __init__(self, entityID, entity=None, settings=None):
        self._createdAt = time_utils.getCurrentTimestamp()
        super(_ClanBaseDecorator, self).__init__(entityID, entity, settings)

    def clear(self):
        self._createdAt = 0
        super(_ClanBaseDecorator, self).clear()

    def getOrder(self):
        return (self.showAt(), self._createdAt)

    def getSavedData(self):
        return self.getID()

    def getGroup(self):
        return NotificationGroup.INVITE


class _ClanDecorator(_ClanBaseDecorator):
    clanCtrl = dependency.descriptor(IWebController)

    def __init__(self, entityID, entity=None, settings=None):
        self._settings = None
        super(_ClanDecorator, self).__init__(entityID, entity, settings)
        return

    def update(self, entity):
        super(_ClanBaseDecorator, self).update(entity)
        self._make(entity)

    def _make(self, entity=None, settings=None):
        if self._settings is None:
            self._settings = NotificationGuiSettings(True, NotificationPriorityLevel.MEDIUM, showAt=_makeShowTime())
        formatter = self._getFormatter()
        message = g_settings.msgTemplates.format(self._getTemplateId(), ctx={'text': self._getText(formatter, entity)}, data={'timestamp': self._createdAt,
         'icon': makePathToIcon('clanInviteIcon'),
         'defaultIcon': makePathToIcon('InformationIcon'),
         'buttonsStates': self._getButtonsStates(entity)})
        self._vo = {'typeID': self.getType(),
         'entityID': self.getID(),
         'message': message,
         'notify': self.isNotify(),
         'auxData': []}
        return

    def _getFormatter(self):
        raise NotImplementedError

    def _getText(self, formatter, entity):
        return formatter.getText(entity)

    def _getTemplateId(self):
        raise NotImplementedError

    def _getButtonsStates(self, entity):
        raise NotImplementedError


class _ClanSingleDecorator(_ClanDecorator):

    def __init__(self, entityID, entity=None, settings=None):
        self._state = self._getDefState()
        super(_ClanSingleDecorator, self).__init__(entityID, entity, settings)

    def setState(self, value):
        self._state = value

    def _getDefState(self):
        raise NotImplementedError


class ClanSingleAppDecorator(_ClanSingleDecorator):

    def __init__(self, entityID, entity=None, settings=None, userName=None):
        self.__userName = userName
        self.__isInClanEnterCooldown = False
        super(ClanSingleAppDecorator, self).__init__(entityID, entity, settings)

    def setUserName(self, value):
        self.__userName = value

    def setClanEnterCooldown(self, value):
        self.__isInClanEnterCooldown = value

    def getUserName(self):
        return self.__userName

    def getType(self):
        return NOTIFICATION_TYPE.CLAN_APP

    def getAccountID(self):
        return self._entity.getAccountID()

    def getApplicationID(self):
        return self._entity.getApplicationID()

    def _getTemplateId(self):
        pass

    def _getDefState(self):
        return CLAN_APPLICATION_STATES.ACTIVE

    def _getFormatter(self):
        return ClanSingleNotificationHtmlTextFormatter('appTitle', 'appComment', 'showUserProfileAction')

    def _getButtonsStates(self, entity):
        if self._state in (CLAN_APPLICATION_STATES.ACCEPTED, CLAN_APPLICATION_STATES.DECLINED) or not self.clanCtrl.getAccountProfile().getMyClanPermissions().canHandleClanInvites() or not self.clanCtrl.isEnabled() or self.__isInClanEnterCooldown:
            submit = cancel = NOTIFICATION_BUTTON_STATE.HIDDEN
        elif not self.clanCtrl.isAvailable():
            submit = cancel = NOTIFICATION_BUTTON_STATE.VISIBLE
        else:
            submit = cancel = NOTIFICATION_BUTTON_STATE.DEFAULT
        return {'submit': submit,
         'cancel': cancel}

    def _getText(self, formatter, entity):
        if self.__isInClanEnterCooldown:
            stateStr = INVITES.CLANS_STATE_APP_ERROR_INCLANENTERCOOLDOWN
            isWarning = True
        else:
            stateStr = '#invites:clans/state/app/%s' % self._state
            isWarning = False
        return formatter.getText((self.__userName, stateStr, isWarning))


class ClanSingleInviteDecorator(_ClanSingleDecorator):

    def getInviteID(self):
        return self._entity.getInviteId()

    def getClanID(self):
        return self._entity.getClanId()

    def getClanAbbrev(self):
        return self._entity.getClanTag()

    def getType(self):
        return NOTIFICATION_TYPE.CLAN_INVITE

    def _getTemplateId(self):
        pass

    def _getDefState(self):
        return CLAN_INVITE_STATES.ACTIVE

    def _getFormatter(self):
        return ClanSingleNotificationHtmlTextFormatter('inviteTitle', 'inviteComment', 'showClanProfileAction')

    def _getButtonsStates(self, entity):
        if self._state in (CLAN_INVITE_STATES.ACCEPTED, CLAN_INVITE_STATES.DECLINED) or self.clanCtrl.getAccountProfile().isInClan() or not self.clanCtrl.isEnabled() or self.__isInClanEnterCooldown():
            submit = cancel = NOTIFICATION_BUTTON_STATE.HIDDEN
        elif not self.clanCtrl.isAvailable():
            submit = cancel = NOTIFICATION_BUTTON_STATE.VISIBLE
        else:
            submit = cancel = NOTIFICATION_BUTTON_STATE.DEFAULT
        return {'submit': submit,
         'cancel': cancel}

    def _getText(self, formatter, entity):
        if self.__isInClanEnterCooldown():
            isWarning = True
            stateStr = INVITES.CLANS_STATE_INVITE_ERROR_INCLANENTERCOOLDOWN
        else:
            isWarning = False
            stateStr = '#invites:clans/state/invite/%s' % self._state
        return formatter.getText((_getClanName((entity.getClanName(), entity.getClanTag())), stateStr, isWarning))

    def __isInClanEnterCooldown(self):
        profile = self.clanCtrl.getAccountProfile()
        return not profile.isInClan() and profile.isInClanEnterCooldown()


class _ClanMultiDecorator(_ClanDecorator):

    def _getButtonsStates(self, entity):
        if not self.clanCtrl.isEnabled():
            submit = NOTIFICATION_BUTTON_STATE.HIDDEN
        elif not self.clanCtrl.isAvailable():
            submit = NOTIFICATION_BUTTON_STATE.VISIBLE
        else:
            submit = NOTIFICATION_BUTTON_STATE.DEFAULT
        return {'submit': submit}


class ClanAppsDecorator(_ClanMultiDecorator):

    def getType(self):
        return NOTIFICATION_TYPE.CLAN_APPS

    def _getTemplateId(self):
        pass

    def _getFormatter(self):
        return ClanMultiNotificationsHtmlTextFormatter('appsTitle', 'multiAppsCommon', 'showClanSettingsAction')


class ClanInvitesDecorator(_ClanMultiDecorator):

    def getType(self):
        return NOTIFICATION_TYPE.CLAN_INVITES

    def _getTemplateId(self):
        pass

    def _getFormatter(self):
        return ClanMultiNotificationsHtmlTextFormatter('invitesTitle', 'multiAppsCommon', 'showClanSettingsAction')


class _ClassBaseActionDecorator(_ClanBaseDecorator):

    def __init__(self, entityID, actionType, userName=None, settings=None):
        self._actionType = actionType
        super(_ClassBaseActionDecorator, self).__init__(entityID, userName, settings)

    def _getName(self, entity):
        raise NotImplementedError

    def _make(self, entity=None, settings=None):
        self._settings = NotificationGuiSettings(True, NotificationPriorityLevel.MEDIUM, showAt=_makeShowTime())
        name = self._getName(entity)
        formatter = ClanAppActionHtmlTextFormatter(self._actionType)
        message = g_settings.msgTemplates.format('clanSimple', ctx={'text': formatter.getText(name)}, data={'timestamp': self._createdAt,
         'icon': makePathToIcon('clanInviteIcon'),
         'defaultIcon': makePathToIcon('InformationIcon')})
        self._vo = {'typeID': self.getType(),
         'entityID': self.getID(),
         'message': message,
         'notify': self.isNotify(),
         'auxData': []}


class ClanAppActionDecorator(_ClassBaseActionDecorator):

    def getType(self):
        return NOTIFICATION_TYPE.CLAN_APP_ACTION

    def _getName(self, clanInfo):
        return _getClanName(clanInfo)


class ClanInvitesActionDecorator(_ClassBaseActionDecorator):

    def setUserName(self, value):
        self._entity = value

    def getType(self):
        return NOTIFICATION_TYPE.CLAN_INVITE_ACTION

    def update(self, formatted):
        super(ClanInvitesActionDecorator, self).update(formatted)
        self._make(formatted)

    def _getName(self, entity):
        return entity


class ProgressiveRewardDecorator(_NotificationDecorator):
    ENTITY_ID = 0

    def __init__(self):
        super(ProgressiveRewardDecorator, self).__init__(self.ENTITY_ID)

    def getType(self):
        return NOTIFICATION_TYPE.PROGRESSIVE_REWARD

    def getGroup(self):
        return NotificationGroup.OFFER

    def update(self, entity):
        super(ProgressiveRewardDecorator, self).update(entity)
        self._make(entity)

    def decrementCounterOnHidden(self):
        return False

    def _make(self, entity=None, settings=None):
        self._settings = NotificationGuiSettings(isNotify=True, priorityLevel=NotificationPriorityLevel.MEDIUM)
        message = g_settings.msgTemplates.format('ProgressiveRewardNotification', data={'icon': makePathToIcon('InformationIcon')})
        self._vo = {'typeID': self.getType(),
         'entityID': self.getID(),
         'message': message,
         'notify': self.isNotify(),
         'auxData': []}


class MissingEventsDecorator(_NotificationDecorator):
    ENTITY_ID = 0

    def __init__(self, count):
        super(MissingEventsDecorator, self).__init__(self.ENTITY_ID, count)

    def getType(self):
        return NOTIFICATION_TYPE.MISSING_EVENTS

    def getGroup(self):
        return NotificationGroup.OFFER

    @staticmethod
    def isPinned():
        return True

    def update(self, entity):
        super(MissingEventsDecorator, self).update(entity)
        self._make(entity)

    def decrementCounterOnHidden(self):
        return False

    def _make(self, entity=None, settings=None):
        self._settings = NotificationGuiSettings(isNotify=True, priorityLevel=NotificationPriorityLevel.HIGH)
        message = g_settings.msgTemplates.format('MissingEventsNotification', ctx={'count': entity})
        message['icon'] = makePathToIcon(message['icon'])
        self._vo = {'typeID': self.getType(),
         'entityID': self.getID(),
         'message': message,
         'notify': self.isNotify(),
         'auxData': []}


class BattlePassSwitchChapterReminderDecorator(MessageDecorator):

    def __init__(self, entityID, message):
        super(BattlePassSwitchChapterReminderDecorator, self).__init__(entityID, self.__makeEntity(message), self.__makeSettings())

    def isShouldCountOnlyOnce(self):
        return True

    def getGroup(self):
        return NotificationGroup.OFFER

    def getType(self):
        return NOTIFICATION_TYPE.BATTLE_PASS_SWITCH_CHAPTER_REMINDER

    def __makeEntity(self, message):
        return g_settings.msgTemplates.format('BattlePassSwitchChapterReminder', ctx={'text': message})

    def __makeSettings(self):
        return NotificationGuiSettings(isNotify=True, priorityLevel=NotificationPriorityLevel.LOW)


class BattlePassLockButtonDecorator(MessageDecorator):
    __battlePassController = dependency.descriptor(IBattlePassController)

    def __init__(self, entityID, entity=None, settings=None, model=None):
        super(BattlePassLockButtonDecorator, self).__init__(entityID, entity, settings, model)
        self.__battlePassController.onBattlePassSettingsChange += self.__update
        self.__battlePassController.onSeasonStateChanged += self.__update

    def clear(self):
        self.__battlePassController.onBattlePassSettingsChange -= self.__update
        self.__battlePassController.onSeasonStateChanged -= self.__update
        super(BattlePassLockButtonDecorator, self).clear()

    def _make(self, formatted=None, settings=None):
        self.__updateEntityButtons()
        super(BattlePassLockButtonDecorator, self)._make(formatted, settings)

    def __updateEntityButtons(self):
        if self._entity is None:
            return
        else:
            buttonsLayout = self._entity.get('buttonsLayout')
            if not buttonsLayout:
                return
            if self.__battlePassController.isActive():
                state, tooltip = NOTIFICATION_BUTTON_STATE.DEFAULT, ''
            else:
                state = NOTIFICATION_BUTTON_STATE.VISIBLE
                tooltip = makeTooltip(body=backport.text(R.strings.system_messages.battlePass.switch_pause.body()))
            buttonsStates = self._entity.get('buttonsStates')
            if buttonsStates is None:
                return
            buttonsStates['submit'] = state
            buttonsLayout[0]['tooltip'] = tooltip
            return

    def __update(self, *_):
        self.__updateEntityButtons()
        if self._model is not None:
            self._model.updateNotification(self.getType(), self._entityID, self._entity, False)
        return


class MapboxButtonDecorator(MessageDecorator):
    __mapboxCtrl = dependency.descriptor(IMapboxController)

    def __init__(self, entityID, entity=None, settings=None, model=None):
        super(MapboxButtonDecorator, self).__init__(entityID, entity, settings, model)
        self.__mapboxCtrl.onPrimeTimeStatusUpdated += self.__update

    def clear(self):
        self.__mapboxCtrl.onPrimeTimeStatusUpdated -= self.__update
        super(MapboxButtonDecorator, self).clear()

    def _make(self, formatted=None, settings=None):
        self.__updateButtons()
        super(MapboxButtonDecorator, self)._make(formatted, settings)

    def __updateButtons(self):
        if self._entity is None:
            return
        else:
            buttonsLayout = self._entity.get('buttonsLayout')
            buttonsStates = self._entity.get('buttonsStates')
            if not buttonsLayout or buttonsStates is None:
                return
            if self.__mapboxCtrl.isActive():
                state, tooltip = NOTIFICATION_BUTTON_STATE.DEFAULT, ''
            else:
                state = NOTIFICATION_BUTTON_STATE.VISIBLE
                tooltip = makeTooltip(body=backport.text(R.strings.mapbox.buttonDisable.tooltip()))
            buttonsStates['submit'] = state
            buttonsLayout[0]['tooltip'] = tooltip
            return

    def __update(self, *_):
        self.__updateButtons()
        if self._model is not None:
            self._model.updateNotification(self.getType(), self._entityID, self._entity, False)
        return


class ResourceWellLockButtonDecorator(MessageDecorator):
    __resourceWell = dependency.descriptor(IResourceWellController)

    def __init__(self, entityID, entity=None, settings=None, model=None):
        super(ResourceWellLockButtonDecorator, self).__init__(entityID, entity, settings, model)
        self.__resourceWell.onEventUpdated += self.__update

    def clear(self):
        self.__resourceWell.onEventUpdated -= self.__update

    def _make(self, formatted=None, settings=None):
        self.__updateEntityButtons()
        super(ResourceWellLockButtonDecorator, self)._make(formatted, settings)

    def __updateEntityButtons(self):
        if self._entity is None:
            return
        else:
            if self.__resourceWell.isActive():
                state = NOTIFICATION_BUTTON_STATE.DEFAULT
            else:
                state = NOTIFICATION_BUTTON_STATE.VISIBLE
            self._entity['buttonsStates'] = {'submit': state}
            return

    def __update(self, *_):
        self.__updateEntityButtons()
        if self._model is not None:
            self._model.updateNotification(self.getType(), self._entityID, self._entity, False)
        return


class ResourceWellStartDecorator(ResourceWellLockButtonDecorator):

    def __init__(self, entityID, message, model):
        super(ResourceWellStartDecorator, self).__init__(entityID, self.__makeEntity(message), self.__makeSettings(), model)

    def getType(self):
        return NOTIFICATION_TYPE.RESOURCE_WELL_START

    def __makeEntity(self, message):
        return g_settings.msgTemplates.format('ResourceWellStartSysMessage', ctx=message)

    def __makeSettings(self):
        return NotificationGuiSettings(isNotify=True, priorityLevel=NotificationPriorityLevel.HIGH)


class TradingCaravanDecorator(MessageDecorator):
    __OVERLAYS = (WindowLayer.FULLSCREEN_WINDOW, WindowLayer.OVERLAY, WindowLayer.TOP_WINDOW)
    __gui = dependency.descriptor(IGuiLoader)

    def getGroup(self):
        return NotificationGroup.INFO

    def _makeSettings(self):
        return NotificationGuiSettings(isNotify=True, priorityLevel=self.__getPriority())

    def __getPriority(self):
        windows = self.__gui.windowsManager.findWindows(lambda w: w.layer in self.__OVERLAYS)
        return NotificationPriorityLevel.LOW if windows else NotificationPriorityLevel.MEDIUM


class TradingCaravanRefillDecorator(TradingCaravanDecorator):

    def __init__(self, entityID, message):
        super(TradingCaravanRefillDecorator, self).__init__(entityID, self.__makeEntity(message), self._makeSettings())

    def getType(self):
        return NOTIFICATION_TYPE.TRADING_CARAVAN_REFILL

    def __makeEntity(self, message):
        return g_settings.msgTemplates.format('TradingCaravanRefillSysMessage', ctx=message)


class CustomNotificationsDecorator(MessageDecorator):
    __OVERLAYS = (WindowLayer.FULLSCREEN_WINDOW, WindowLayer.OVERLAY, WindowLayer.TOP_WINDOW)
    __gui = dependency.descriptor(IGuiLoader)

    def getGroup(self):
        return NotificationGroup.INFO

    def _makeSettings(self):
        return NotificationGuiSettings(isNotify=True, priorityLevel=self.__getPriority())

    def __getPriority(self):
        windows = self.__gui.windowsManager.findWindows(lambda w: w.layer in self.__OVERLAYS)
        return NotificationPriorityLevel.LOW if windows else NotificationPriorityLevel.MEDIUM


class CustomNotificationsStartDecorator(CustomNotificationsDecorator):

    def __init__(self, entityID, message):
        super(CustomNotificationsStartDecorator, self).__init__(entityID, self.__makeEntity(message), self._makeSettings())

    def getType(self):
        return NOTIFICATION_TYPE.CUSTOM_NOTIFICATIONS

    def __makeEntity(self, message):
        return g_settings.msgTemplates.format('CustomNotificationSysMessage', ctx=message)


class IntegratedAuctionDecorator(MessageDecorator):
    __OVERLAYS = (WindowLayer.FULLSCREEN_WINDOW, WindowLayer.OVERLAY, WindowLayer.TOP_WINDOW)
    __gui = dependency.descriptor(IGuiLoader)

    def __init__(self, entityID):
        super(IntegratedAuctionDecorator, self).__init__(entityID, self._makeEntity(), self._makeSettings())

    def getGroup(self):
        return NotificationGroup.INFO

    def _makeEntity(self):
        raise NotImplementedError

    def _makeSettings(self):
        return NotificationGuiSettings(isNotify=True, priorityLevel=self.__getPriority())

    def __getPriority(self):
        windows = self.__gui.windowsManager.findWindows(lambda w: w.layer in self.__OVERLAYS)
        return NotificationPriorityLevel.LOW if windows else NotificationPriorityLevel.MEDIUM


class IntegratedAuctionStageStartDecorator(IntegratedAuctionDecorator):

    def getType(self):
        return NOTIFICATION_TYPE.AUCTION_STAGE_START

    def _makeEntity(self):
        title = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageStart.title())
        text = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageStart.text())
        return g_settings.msgTemplates.format('IntegratedAuctionStageStart', ctx={'title': title,
         'text': text})


class IntegratedAuctionStageFinishDecorator(IntegratedAuctionDecorator):

    def getType(self):
        return NOTIFICATION_TYPE.AUCTION_STAGE_FINISH

    def _makeEntity(self):
        title = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageFinish.title())
        text = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageFinish.text())
        return g_settings.msgTemplates.format('IntegratedAuctionStageFinish', ctx={'title': title,
         'text': text})


class BlackMarketAuctionDecorator(MessageDecorator):
    __OVERLAYS = (WindowLayer.FULLSCREEN_WINDOW, WindowLayer.OVERLAY, WindowLayer.TOP_WINDOW)
    __gui = dependency.descriptor(IGuiLoader)

    def __init__(self, entityID):
        super(BlackMarketAuctionDecorator, self).__init__(entityID, self._makeEntity(), self._makeSettings())

    def getGroup(self):
        return NotificationGroup.INFO

    def _makeEntity(self):
        raise NotImplementedError

    def _makeSettings(self):
        return NotificationGuiSettings(isNotify=True, priorityLevel=self.__getPriority())

    def __getPriority(self):
        windows = self.__gui.windowsManager.findWindows(lambda w: w.layer in self.__OVERLAYS)
        return NotificationPriorityLevel.LOW if windows else NotificationPriorityLevel.MEDIUM


class BlackMarketVehicleAuctionStageStartDecorator(BlackMarketAuctionDecorator):

    def getType(self):
        return NOTIFICATION_TYPE.BLACK_MARKET_STAGE_START

    def _makeEntity(self):
        title = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageStart.title())
        text = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageStart.text())
        return g_settings.msgTemplates.format('BlackMarketVehicleAuctionStageStart', ctx={'title': title,
         'text': text})


class BlackMarketVehicleAuctionStageFinishDecorator(BlackMarketAuctionDecorator):

    def getType(self):
        return NOTIFICATION_TYPE.BLACK_MARKET_STAGE_FINISH

    def _makeEntity(self):
        title = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageFinish.title())
        text = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageFinish.text())
        return g_settings.msgTemplates.format('BlackMarketVehicleAuctionStageFinish', ctx={'title': title,
         'text': text})


class BlackMarketAuctionStageStartDecorator(BlackMarketAuctionDecorator):

    def getType(self):
        return NOTIFICATION_TYPE.BLACK_MARKET_STAGE_START

    def _makeEntity(self):
        title = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageStart.title())
        text = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageStart.text())
        return g_settings.msgTemplates.format('BlackMarketAuctionStageStart', ctx={'title': title,
         'text': text})


class BlackMarketAuctionStageFinishDecorator(BlackMarketAuctionDecorator):

    def getType(self):
        return NOTIFICATION_TYPE.BLACK_MARKET_STAGE_FINISH

    def _makeEntity(self):
        title = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageFinish.title())
        text = backport.text(R.strings.messenger.serviceChannelMessages.integratedAuction.stageFinish.text())
        return g_settings.msgTemplates.format('BlackMarketAuctionStageFinish', ctx={'title': title,
         'text': text})


class SeniorityAwardsDecorator(MessageDecorator):
    __seniorityAwardCtrl = dependency.descriptor(ISeniorityAwardsController)

    def __init__(self, entityID, notificationType, savedData, model, template, priority, useCounterOnce=True):
        self.__notificationType = notificationType
        self.__useCounterOnce = useCounterOnce
        entity = g_settings.msgTemplates.format(template, data={'linkageData': savedData})
        settings = NotificationGuiSettings(isNotify=True, priorityLevel=priority, groupID=self.getGroup())
        super(SeniorityAwardsDecorator, self).__init__(entityID, entity=entity, settings=settings, model=model)

    def getType(self):
        return self.__notificationType

    def getGroup(self):
        return NotificationGroup.OFFER

    def getSavedData(self):
        return self._entity.get('linkageData')

    def isShouldCountOnlyOnce(self):
        return self.__useCounterOnce

    @staticmethod
    def isPinned():
        return True

    def decrementCounterOnHidden(self):
        return False

    def _make(self, entity=None, settings=None):
        self.__updateEntityButtons()
        super(SeniorityAwardsDecorator, self)._make(entity, settings)

    def __updateEntityButtons(self):
        if self._entity is None:
            return
        else:
            buttonsLayout = self._entity.get('buttonsLayout')
            if not buttonsLayout:
                return
            buttonsStates = self._entity.get('buttonsStates')
            state = self._getButtonState()
            buttonsStates['submit'] = state
            return

    def _getButtonState(self):
        state = NOTIFICATION_BUTTON_STATE.VISIBLE
        if self.__seniorityAwardCtrl.timeLeft > 0:
            state |= NOTIFICATION_BUTTON_STATE.ENABLED
        return state


class CollectionsLockButtonDecorator(MessageDecorator):
    __collectionsSystem = dependency.descriptor(ICollectionsSystemController)

    def __init__(self, entityID, entity=None, settings=None, model=None):
        super(CollectionsLockButtonDecorator, self).__init__(entityID, entity, settings, model)
        self.__collectionsSystem.onServerSettingsChanged += self.__update

    def clear(self):
        self.__collectionsSystem.onServerSettingsChanged -= self.__update
        super(CollectionsLockButtonDecorator, self).clear()

    def _make(self, formatted=None, settings=None):
        self.__updateEntityButtons()
        super(CollectionsLockButtonDecorator, self)._make(formatted, settings)

    def __updateEntityButtons(self):
        if self._entity is None:
            return
        else:
            if self.__collectionsSystem.isEnabled():
                state = NOTIFICATION_BUTTON_STATE.DEFAULT
            else:
                state = NOTIFICATION_BUTTON_STATE.VISIBLE
            self._entity['buttonsStates'] = {'submit': state}
            return

    def __update(self, *_):
        self.__updateEntityButtons()
        if self._model is not None:
            self._model.updateNotification(self.getType(), self._entityID, self._entity, False)
        return


class WotPlusIntroViewMessageDecorator(MessageDecorator):
    ENTITY_ID = 0

    def __init__(self):
        entity = g_settings.msgTemplates.format('WotPlusIntroAnnouncement')
        settings = NotificationGuiSettings(isNotify=True, priorityLevel=NotificationPriorityLevel.LOW)
        super(WotPlusIntroViewMessageDecorator, self).__init__(self.ENTITY_ID, entity, settings)

    def getType(self):
        return NOTIFICATION_TYPE.WOT_PLUS_INTRO

    def getGroup(self):
        return NotificationGroup.OFFER


class BattleMattersReminderDecorator(MessageDecorator):
    __battleMattersController = dependency.descriptor(IBattleMattersController)

    def __init__(self, entityID, notificationType, savedData, model, template, priority, useCounterOnce=True):
        self.__notificationType = notificationType
        self.__useCounterOnce = useCounterOnce
        entity = g_settings.msgTemplates.format(template, data={'linkageData': savedData})
        settings = NotificationGuiSettings(isNotify=True, priorityLevel=priority, groupID=self.getGroup())
        super(BattleMattersReminderDecorator, self).__init__(entityID, entity=entity, settings=settings, model=model)
        self._subscribe()

    def clear(self):
        self._unsubscribe()
        super(BattleMattersReminderDecorator, self).clear()

    def getType(self):
        return self.__notificationType

    def getGroup(self):
        return NotificationGroup.OFFER

    def isShouldCountOnlyOnce(self):
        return self.__useCounterOnce

    def getSavedData(self):
        return self._entity.get('linkageData', {})

    @staticmethod
    def isPinned():
        return True

    def decrementCounterOnHidden(self):
        return True

    def _subscribe(self):
        events = self._getEvents()
        for event, handler in events:
            event += handler

    def _unsubscribe(self):
        events = self._getEvents()
        for event, handler in events:
            event -= handler

    def _getEvents(self):
        return ((self.__battleMattersController.onStateChanged, self.__onStateChanged),)

    def __onStateChanged(self):
        self.__update()

    def __update(self):
        if not self.__battleMattersController.isEnabled() and self._model is not None:
            self._model.removeNotification(self.getType(), self._entityID)
            return
        else:
            self.__updateEntityButtons()
            if self._model is not None:
                self._model.updateNotification(self.getType(), self._entityID, self._entity, False)
            return

    def _make(self, entity=None, settings=None):
        self.__updateEntityButtons()
        super(BattleMattersReminderDecorator, self)._make(entity, settings)

    def __updateEntityButtons(self):
        if self._entity is None:
            return
        else:
            buttonsLayout = self._entity.get('buttonsLayout')
            if not buttonsLayout:
                return
            buttonsStates = self._entity.get('buttonsStates', {})
            if buttonsStates is None:
                return
            state, tooltip = self._getButtonState()
            buttonsStates['submit'] = state
            buttonsLayout[0]['tooltip'] = tooltip
            return

    def _getButtonState(self):
        state = NOTIFICATION_BUTTON_STATE.VISIBLE
        tooltip = ''
        if self.__battleMattersController.isActive():
            state |= NOTIFICATION_BUTTON_STATE.ENABLED
        return (state, tooltip)


class GiftSystemOperationsFactory(object):
    __giftsController = dependency.descriptor(IGiftSystemController)
    __OPENED_DECORATORS = {}
    __SENT_DECORATORS = {}

    @classmethod
    def createGiftOpenedDecorator(cls, clientID, model, ctx):
        lootboxID = ctx['lootbox'].getID()
        eventID = cls.__giftsController.getSettings().itemToEventID.get(lootboxID, GiftEventID.UNKNOWN)
        return cls.__OPENED_DECORATORS.get(eventID, cls.__createNothing)(clientID, model, ctx)

    @classmethod
    def createGiftSentDecorator(cls, clientID, model, ctx):
        return cls.__SENT_DECORATORS.get(ctx['eventID'], cls.__createNothing)(clientID, model, ctx)

    @classmethod
    def __createNothing(cls, *_):
        return None


class EarlyAccessDecorator(MessageDecorator):
    __earlyAccessController = dependency.descriptor(IEarlyAccessController)

    def __init__(self, entityID, entity=None, settings=None, model=None):
        super(EarlyAccessDecorator, self).__init__(entityID, entity, settings, model)
        self.__earlyAccessController.onFeatureStateChanged += self.__update
        self.__earlyAccessController.onUpdated += self.__update

    def _make(self, entity=None, settings=None):
        self.__updateEntityButtons()
        super(EarlyAccessDecorator, self)._make(entity, settings)

    def clear(self):
        self.__earlyAccessController.onFeatureStateChanged -= self.__update
        self.__earlyAccessController.onUpdated -= self.__update

    def __update(self, *args):
        if not self.__earlyAccessController.isEnabled() and self._model is not None:
            self._model.removeNotification(self.getType(), self._entityID)
            return
        else:
            self.__updateEntityButtons()
            if self._model is not None:
                self._model.updateNotification(self.getType(), self._entityID, self._entity, False)
            return

    def __updateEntityButtons(self):
        if self._entity is None:
            return
        else:
            buttonsLayout = self._entity.get('buttonsLayout')
            buttonsStates = self._entity.get('buttonsStates')
            if not buttonsLayout or buttonsStates is None:
                return
            if not self.__earlyAccessController.isQuestActive():
                state = NOTIFICATION_BUTTON_STATE.VISIBLE
            else:
                state = NOTIFICATION_BUTTON_STATE.DEFAULT
            buttonsStates['submit'] = state
            return


class ParagonsMessageDecorator(MessageDecorator):
    __ctrl = dependency.descriptor(IParagonsController)
    _chapter = None
    _level = None
    _isVehicleReceived = False

    @property
    def featureIsInactive(self):
        return not self.__ctrl.isEnabled or self.__ctrl.isPaused

    def __init__(self, entityID, entity=None, settings=None, model=None):
        super(ParagonsMessageDecorator, self).__init__(entityID, entity, settings, model)
        auxData = settings.auxData
        if auxData:
            self._chapter = auxData.get('chapter')
            self._level = auxData.get('level')
            self._isVehicleReceived = False
        self.__ctrl.onSelectedRewardMarked += self.__onSelectedRewardMarked
        self.__ctrl.onSettingsChanged += self.__onSettingsChanged

    def clear(self):
        self.__ctrl.onSelectedRewardMarked -= self.__onSelectedRewardMarked
        self.__ctrl.onSettingsChanged -= self.__onSettingsChanged
        super(ParagonsMessageDecorator, self).clear()

    def _make(self, formatted=None, settings=None):
        self.__updateButtons()
        super(ParagonsMessageDecorator, self)._make(formatted, settings)

    def __updateButtons(self):
        if self._entity is None or not self._entity.get('buttonsLayout'):
            return
        else:
            state = NOTIFICATION_BUTTON_STATE.DEFAULT | NOTIFICATION_BUTTON_STATE.VISIBLE
            if self._isVehicleReceived or self.featureIsInactive:
                state = NOTIFICATION_BUTTON_STATE.HIDDEN
            buttonsStates = self._entity.get('buttonsStates')
            if buttonsStates is None:
                self._entity.setdefault('buttonsStates', {}).update({'submit': state})
            else:
                buttonsStates['submit'] = state
            return

    def __onSelectedRewardMarked(self, chapter, level, _):
        self.__update(chapter, level, True)

    def __onSettingsChanged(self, _):
        self.__update(self._chapter, self._level, False)

    def __update(self, chapter, level, isVehicleReceived):
        if self._chapter != chapter or self._level != level:
            return
        else:
            self._isVehicleReceived = isVehicleReceived
            if self._model is not None:
                self._model.updateNotification(self.getType(), self._entityID, self._entity, False)
            return


class ParagonsAchievementDecorator(MessageDecorator):

    def _make(self, formatted=None, settings=None):
        self._settings = NotificationGuiSettings(isNotify=True, priorityLevel=NotificationPriorityLevel.HIGH)
        iconGetter = MESSAGE_ICONS.get(settings.messageType)
        if iconGetter is not None:
            pathToIcon = backport.image(iconGetter())
            formatted['icon'] = pathToIcon
        self._vo = {'typeID': self.getType(),
         'entityID': self.getID(),
         'message': formatted,
         'notify': self.isNotify()}
        return


class BattleMattersAwardsDecorator(MessageDecorator):
    __battleMattersController = dependency.descriptor(IBattleMattersController)

    def __init__(self, entityID, entity=None, settings=None, model=None):
        self.__questIdx = settings.auxData.get('questIdx') if settings else None
        super(BattleMattersAwardsDecorator, self).__init__(entityID, entity, settings, model)
        self.__battleMattersController.onFinish += self.__update
        return

    def clear(self):
        self.__battleMattersController.onFinish -= self.__update
        super(BattleMattersAwardsDecorator, self).clear()

    def _make(self, formatted=None, settings=None):
        self.__updateEntityButtons()
        super(BattleMattersAwardsDecorator, self)._make(formatted, settings)

    def __update(self):
        self.__updateEntityButtons()
        if self._model is not None:
            self._model.updateNotification(self.getType(), self._entityID, self._entity, False)
        return

    def __updateEntityButtons(self):
        if self._entity is None:
            return
        else:
            buttonsLayout = self._entity.get('buttonsLayout')
            if not buttonsLayout:
                return
            buttonsStates = self._entity.get('buttonsStates')
            state = self._getButtonState()
            buttonsStates['submit'] = state
            return

    def _getButtonState(self):
        finalQuest = self.__battleMattersController.getFinalQuest()
        if finalQuest and getIdxFromQuestID(finalQuest.getID()) == self.__questIdx:
            return NOTIFICATION_BUTTON_STATE.HIDDEN
        return NOTIFICATION_BUTTON_STATE.DEFAULT if not self.__battleMattersController.isFinished() else NOTIFICATION_BUTTON_STATE.VISIBLE


class ParagonsCoinsCustomMessageDecorator(MessageDecorator):
    _VIEW_TIMEOUT = 6000
    _TEMPLATE = GFNotificationTemplates.CUSTOM_PARAGONS_COINS_NOTIFICATION

    def __init__(self, entityID, count, isParagonsEntryPointAvailable, model=None):
        self.__count = count
        self.__isParagonsEntryPointAvailable = isParagonsEntryPointAvailable
        entity = self.__makeEntity()
        settings = NotificationGuiSettings(isNotify=True, priorityLevel=NotificationPriorityLevel.MEDIUM, lifeTime=self._VIEW_TIMEOUT, groupID=NotificationGroup.OFFER)
        super(ParagonsCoinsCustomMessageDecorator, self).__init__(entityID, entity, settings, model=model)

    def getType(self):
        return NOTIFICATION_TYPE.PARAGONS_COINS

    def __makeEntity(self):
        self.__updatedTime = datetime.utcnow()
        return g_settings.msgTemplates.format(self._TEMPLATE, data={'linkageData': {'count': self.__count,
                         'isParagonsEntryPointAvailable': self.__isParagonsEntryPointAvailable}})

    def updateCount(self, count):
        self.__count = count
        self._entity = self.__makeEntity()

    def updateAvailability(self, isParagonsEntryPointAvailable):
        self.__isParagonsEntryPointAvailable = isParagonsEntryPointAvailable
        self._entity = self.__makeEntity()
