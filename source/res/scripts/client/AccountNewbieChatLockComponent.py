# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/AccountNewbieChatLockComponent.py
import BigWorld

class AccountNewbieChatLockComponent(BigWorld.StaticScriptComponent):

    @property
    def chatLocked(self):
        from account_helpers.newbie_chat_lock import isNewbieChatLocked
        return isNewbieChatLocked()
