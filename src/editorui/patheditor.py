from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QWidget

from common import *
from unlock import KPUnlockSpecDialog

PathAnimationList = [
    'Walk', 'WalkSand', 'WalkSnow', 'WalkWater',
    'Jump', 'JumpSand', 'JumpSnow', 'LaunchStarRight',
    'Ladder', 'LadderLeft', 'LadderRight', 'Fall',
    'Swim', 'Run', 'Pipe', 'Door',
    'Land', 'EnterCaveUp', 'LaunchStarLeft', 'Invisible'
]

PathAnimationNamesList = [
    'Walk', 'Walk (Sand)', 'Walk (Snow)', 'Walk (Water)',
    'Jump', 'Jump (Sand)', 'Jump (Snow)', 'Launch Star (Right)',
    'Ladder', 'Ladder (Left)', 'Ladder (Right)', 'Fall',
    'Swim', 'Run', 'Pipe', 'Door',
    'Land', 'Enter Cave (Up)', 'Launch Star (Left)', 'Invisible'
]

PathAnimationNotesList = [
    None, None, None, None,
    None, None, None, None,
    None, None, None, None,
    None, None, None, None,
    None, None, 'Added in Newer 1.01', None
]


class PathEditorWidget(QtWidgets.QWidget):

    def __init__(self):
        super().__init__()
        self.path = None

        self.unlockButton = QtWidgets.QPushButton()
        self.unlockButton.setText('Edit Unlock Conditions')
        self.unlockButton.setIcon(KP.icon('SecretKey'))
        self.unlockButton.clicked.connect(self.showUnlock)

        self.speed = QtWidgets.QDoubleSpinBox()
        self.speed.setMinimum(0.0)
        self.speed.setMaximum(256.0)
        self.speed.setDecimals(2)
        self.speed.setSingleStep(0.05)
        self.speed.setValue(1.0)
        self.speed.valueChanged.connect(self.setSpeed)

        headerLayout = QtWidgets.QHBoxLayout()
        headerLayout.addWidget(QtWidgets.QLabel("Speed:"))
        headerLayout.addWidget(self.speed)

        layout = QtWidgets.QGridLayout()

        # Make a button group for our animations
        self.animButtonGroup = QtWidgets.QButtonGroup()

        i = 0
        j = 2
        id = 0
        for anim, name, note in zip(PathAnimationList, PathAnimationNamesList, PathAnimationNotesList):
            newButton = QtWidgets.QPushButton(QtGui.QIcon("Resources/Anm/" + anim), "")
            newButton.setCheckable(True)
            newButton.setIconSize(QtCore.QSize(38, 38))

            tooltip = name
            if note:
                tooltip += '\n\nNote: ' + note

            newButton.setToolTip(tooltip)

            self.animButtonGroup.addButton(newButton, id)
            layout.addWidget(newButton, j, i % 4)

            if id == 0:
                newButton.setChecked(True)

            id += 1
            i += 1
            if i == 4:
                i = 0
                j += 1

        # Connections
        if QtCompatVersion > 0x50000:
            self.animButtonGroup.idReleased.connect(self.setPathAnim)
        else:
            self.animButtonGroup.buttonReleased[int].connect(self.setPathAnim)

        layout.addLayout(headerLayout, 0, 0, 1, 4)
        layout.addWidget(self.unlockButton, 1, 0, 1, 4)
        self.setLayout(layout)

    def setPath(self, path):
        self.path = path

        self.speed.setValue(path.movementSpeed)
        self.animButtonGroup.button(path.animation).setChecked(True)

    def setSpeed(self, speed):
        self.path.movementSpeed = speed
        self.path.qtItem.update()

    def setPathAnim(self, buttonID):
        self.path.animation = buttonID
        self.path.qtItem.update()

    def showUnlock(self):
        dlg = KPUnlockSpecDialog('path', 'unlocked')

        if hasattr(self.path, 'unlockSpec'):
            dlg.setSpec(self.path.unlockSpec)

        result = dlg.exec_()
        if result == QtWidgets.QDialog.Accepted:
            self.path.unlockSpec = dlg.spec
