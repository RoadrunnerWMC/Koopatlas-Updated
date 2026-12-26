from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QWidget

from common import *

PATH_NODE_STATE_MOVEMENT = 0
PATH_NODE_STATE_LEVEL = 1
PATH_NODE_STATE_EXIT = 2
PATH_NODE_STATE_TRANSITION = 3

FIRST_PATH_NODE_STATE = PATH_NODE_STATE_MOVEMENT
LAST_PATH_NODE_STATE = PATH_NODE_STATE_TRANSITION

def _clear_layout(layout):
    if layout is None:
        return

    while True:
        item = layout.takeAt(0)

        if item is None:
            break

        if item.widget() is not None:
            x = item.widget()
            layout.removeItem(item)
            layout.removeWidget(x)
            if x is not None:
                x.setParent(None)
        elif item.layout() is not None:
            x = item.layout()
            _clear_layout(x)
            layout.removeItem(x)
            layout.removeItem(item)
            if x is not None:
                x.setParent(None)
        else:
            x = item.spacerItem()
            layout.removeItem(x)

        del x, item


class NodeEditorWidget(QtWidgets.QWidget):

    def __init__(self):
        super().__init__()
        self.node = None

        # Level
        self.world = QtWidgets.QSpinBox()
        self.world.setRange(1, 99)
        self.world.valueChanged.connect(self.setWorldNo)

        self.level = QtWidgets.QSpinBox()
        self.level.setRange(1, 99)
        self.level.valueChanged.connect(self.setLevelNo)

        self.secretExit = QtWidgets.QCheckBox()
        self.secretExit.stateChanged.connect(self.setSecretExit)
        self.secretExit.setToolTip('<b>Has Secret Exit:</b><br>This determines if the level node will turn purple when only one exit is collected.')

        # Map Change
        self.faderType = QtWidgets.QComboBox()
        self.faderType.addItems(['Fade Out', 'Circle Wipe', 'Bowser Wipe', 'Wavy Wipe Down', 'Mario Wipe', 'Circle Wipe Slow'])
        self.faderType.currentIndexChanged.connect(self.setFaderType)
        self.faderType.setToolTip('<b>Transition:</b><br>This determines which screen transition effect will be played.')

        self.destID = QtWidgets.QSpinBox()
        self.destID.setRange(1, 255)
        self.destID.valueChanged.connect(self.setDestID)
        self.destID.setToolTip('<b>Destination ID:</b><br>This is the Node ID that the player will be sent to on the destination map.')

        self.mapName = QtWidgets.QLineEdit()
        self.mapName.setText('/Maps/*.kpbin')
        self.mapName.textChanged.connect(self.setMapName)
        self.mapName.setToolTip('<b>Map Name:</b><br>This is the file path of the destination map.')

        # World Transition
        self.worldDefID = QtWidgets.QSpinBox()
        self.worldDefID.setRange(0, 255)
        self.worldDefID.valueChanged.connect(self.setWorldDefID)
        self.worldDefID.setToolTip('<b>World ID:</b><br>This determines which World Info entry will be applied in-game.')

        # Layout stuff
        frame = QtWidgets.QFrame()
        frame.setFrameStyle(QtWidgets.QFrame.Shape.HLine | QtWidgets.QFrame.Shadow.Sunken)

        sub_layout =  QtWidgets.QGridLayout()
        self.editorLayout = sub_layout

        self.iconList = [KP.icon('Through'), KP.icon('Level'), KP.icon('Exit'), KP.icon('WorldChange')]
        self.iconIdx = 0

        self.typeButton = QtWidgets.QPushButton()
        self.typeButton.setIcon(self.iconList[0])
        self.typeButton.clicked.connect(self.changeType)

        self.titleLabel = QtWidgets.QLabel('-')

        header = QtWidgets.QHBoxLayout()
        header.addWidget(self.titleLabel)
        header.addStretch(1)
        header.addWidget(self.typeButton)

        layout = QtWidgets.QVBoxLayout()
        layout.addLayout(header)
        layout.addWidget(frame)
        layout.addLayout(sub_layout)
        self.setLayout(layout)

        self.prepareLayout(0)

    def prepareLayout(self, layoutType):
        layout = self.editorLayout
        _clear_layout(layout)

        if layoutType == 0:
            layout.addWidget(QtWidgets.QLabel('<i>No settings</i>'))

        elif layoutType == 1:
            slotLayout = QtWidgets.QHBoxLayout()
            slotLayout.addWidget(self.world)
            slotLayout.addWidget(QtWidgets.QLabel('-'))
            slotLayout.addWidget(self.level)

            layout.addWidget(QtWidgets.QLabel('Level ID:'), 0, 0)
            layout.addLayout(slotLayout, 0, 1)
            layout.addWidget(QtWidgets.QLabel('Has Secret Exit:'), 1, 0)
            layout.addWidget(self.secretExit, 1, 1)

        elif layoutType == 2:
            layout.addWidget(QtWidgets.QLabel('Transition:'), 0, 0)
            layout.addWidget(self.faderType, 0, 1)
            layout.addWidget(QtWidgets.QLabel('Destination ID:'), 1, 0)
            layout.addWidget(self.destID, 1, 1)

            layout.addWidget(QtWidgets.QLabel('Map Name:'), 2, 0)
            layout.addWidget(self.mapName, 2, 1)

        elif layoutType == 3:
            layout.addWidget(QtWidgets.QLabel('World ID:'), 0, 0)
            layout.addWidget(self.worldDefID, 0, 1)

    def setNode(self, node):
        self.node = node
        layoutType = 0
        typeStr = 'Node'

        # Level node
        if node.level is not None:
            layoutType = 1
            typeStr = 'Level {0}-{1}'.format(node.level[0], node.level[1])
            self.world.setValue(node.level[0])
            self.level.setValue(node.level[1])
            self.secretExit.setChecked(node.hasSecret)

        # Map Change
        elif node.mapChange is not None:
            layoutType = 2
            typeStr = 'Exit #{0}'.format(node.mapID)

            # Koopatlas previously allowed for a value of 6, named "Glitchgasm"
            # However this type doesn't exist
            if node.transition > 5:
                node.transition = 0

            self.faderType.setCurrentIndex(node.transition)
            self.destID.setValue(node.foreignID)
            self.mapName.setText(node.mapChange)

        # World Transition
        elif node.worldDefID is not None:
            layoutType = 3
            typeStr = 'World Change'
            self.worldDefID.setValue(node.worldDefID)

        self.iconIdx = layoutType
        self.typeButton.setIcon(self.iconList[self.iconIdx])

        self.titleLabel.setText('Editing ' + typeStr)
        self.prepareLayout(layoutType)

    def changeType(self):
        self.typeButton.setIcon(self.iconList[self.iconIdx])
        self.iconIdx += 1
        if self.iconIdx > 3:
            self.iconIdx = 0

        self.stateChange(self.iconIdx)
        self.setNode(self.node)

    def stateChange(self, state):
        if self.node is None:
            return

        node = self.node
        node.transition = 0
        node.mapChange = None
        node.mapID = None
        node.foreignID = None
        node.level = None
        node.worldDefID = None

        if state == PATH_NODE_STATE_LEVEL:
            node.level = [1, 1]
            node.hasSecret = False

            self.world.setValue(1)
            self.level.setValue(1)
            self.secretExit.setChecked(False)

        elif state == PATH_NODE_STATE_EXIT:
            node.transition = 0
            node.mapChange = '/Maps/*.kpbin'
            node.foreignID = 1

            usedIDs = []
            for nodesPicker in KP.map.pathLayer.nodes:
                usedIDs.append(nodesPicker.mapID)

            i = 1
            while i in usedIDs:
                i += 1

            node.mapID = i

            self.destID.setValue(1)
            self.mapName.setText('/Maps/*.kpbin')
            self.faderType.setCurrentIndex(0)

        elif state == PATH_NODE_STATE_TRANSITION:
            node.worldDefID = 1
            self.worldDefID.setValue(1)

        self.node.qtItem._updateBoundingRect(state)
        self.node.qtItem.update()
        KP.mainWindow.pathNodeList.update()

    # Level
    def setWorldNo(self):
        self.node.level[0] = self.world.value()
        KP.mainWindow.pathNodeList.update()

    def setLevelNo(self):
        self.node.level[1] = self.level.value()
        KP.mainWindow.pathNodeList.update()

    def setSecretExit(self):
        self.node.hasSecret = self.secretExit.isChecked()
        KP.mainWindow.pathNodeList.update()

    # Map Change
    def setFaderType(self):
        self.node.transition = self.faderType.currentIndex()
        KP.mainWindow.pathNodeList.update()

    def setDestID(self):
        self.node.foreignID = self.destID.value()
        KP.mainWindow.pathNodeList.update()

    def setMapName(self):
        self.node.mapChange = self.mapName.text()
        KP.mainWindow.pathNodeList.update()

    # World Transition
    def setWorldDefID(self):
        self.node.worldDefID = self.worldDefID.value()
        KP.mainWindow.pathNodeList.update()
