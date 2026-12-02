# Python bytecode 2.7 (decompiled from Python 2.7)
# Embedded file name: holiday_ops/scripts/client/holiday_ops/gui/impl/gen/view_models/views/lobby/holiday_ops/views/base/ho_scene_rotatable_view.py
from frameworks.wulf import ViewModel

class HoSceneRotatableView(ViewModel):
    __slots__ = ('onMouseOver3dScene', 'onMoveSpace')

    def __init__(self, properties=1, commands=2):
        super(HoSceneRotatableView, self).__init__(properties=properties, commands=commands)

    def getIsMoveSpaceEnable(self):
        return self._getBool(0)

    def setIsMoveSpaceEnable(self, value):
        self._setBool(0, value)

    def _initialize(self):
        super(HoSceneRotatableView, self)._initialize()
        self._addBoolProperty('isMoveSpaceEnable', True)
        self.onMouseOver3dScene = self._addCommand('onMouseOver3dScene')
        self.onMoveSpace = self._addCommand('onMoveSpace')
