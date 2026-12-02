# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: scripts/client/gui/impl/gen/view_models/views/lobby/customization_resource/customization_resource_video_reward_view_model.py
from frameworks.wulf import ViewModel

class CustomizationResourceVideoRewardViewModel(ViewModel):
    __slots__ = ('onClose', 'onStarted')

    def __init__(self, properties=0, commands=2):
        super(CustomizationResourceVideoRewardViewModel, self).__init__(properties=properties, commands=commands)

    def _initialize(self):
        super(CustomizationResourceVideoRewardViewModel, self)._initialize()
        self.onClose = self._addCommand('onClose')
        self.onStarted = self._addCommand('onStarted')
