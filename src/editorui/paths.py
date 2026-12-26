from common import *
from .editorcommon import *
import weakref

from .nodeeditor import *

class KPEditorNode(KPEditorItem):
    SNAP_TO = (12,12)


    def __init__(self, node):
        KPEditorItem.__init__(self)
        self.setFlag(self.ItemIsSelectable, True)

        node.qtItem = self
        self._nodeRef = weakref.ref(node)

        self.setZValue(101)

        self._boundingRect = QtCore.QRectF(-24, -24, 48, 48)
        self._levelRect = self._boundingRect
        self._stopRect = QtCore.QRectF(-12, -12, 24, 24)
        self._worldChangeRect = QtCore.QRectF(-14, -15, 32, 32)  # slightly offset to account for the arrow in the corner of the image
        self._tinyRect = QtCore.QRectF(-6, -6, 12, 12)
        self.isLayerSelected = False

        if not hasattr(KPEditorNode, 'SELECTION_PEN'):
            KPEditorNode.SELECTION_PEN = QtGui.QPen(Qt.blue, 1, Qt.DotLine)

        if node.level:
            initialState = PATH_NODE_STATE_LEVEL
        elif node.mapChange is not None:
            initialState = PATH_NODE_STATE_EXIT
        elif node.worldDefID is not None:
            initialState = PATH_NODE_STATE_TRANSITION
        else:
            initialState = PATH_NODE_STATE_MOVEMENT

        self._updatePosition()
        self._updateBoundingRect(initialState)


    def itemChange(self, change, value):
        if change == QtWidgets.QGraphicsItem.ItemSelectedHasChanged:
            KP.mainWindow.nodeEditorDock.setVisible(value)
            KP.mainWindow.nodeEditor.setNode(self._nodeRef())

        return KPEditorItem.itemChange(self, change, value)


    def _updatePosition(self):
        self.ignoreMovement = True

        node = self._nodeRef()
        x, y = node.position
        self.setPos(x+12, y+12)

        self.ignoreMovement = False


    def _updateBoundingRect(self, state):
        if state == PATH_NODE_STATE_MOVEMENT:
            self._boundingRect = QtCore.QRectF(-12, -12, 24, 24)
        elif state == PATH_NODE_STATE_LEVEL:
            self._boundingRect = QtCore.QRectF(-20, -16, 40, 32)
        elif state == PATH_NODE_STATE_EXIT:
            self._boundingRect = QtCore.QRectF(-20, -16, 40, 32)
        elif state == PATH_NODE_STATE_TRANSITION:
            self._boundingRect = QtCore.QRectF(-16, -13, 32, 26)


    def _itemMoved(self, oldX, oldY, newX, newY):
        node = self._nodeRef()
        node.position = (newX-12, newY-12)

        for exit in node.exits:
            exit.qtItem.updatePosition()


    def setLayerSelected(self, selected):
        self.isLayerSelected = selected
        self.update()


    def paint(self, painter, option, widget):
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        node = self._nodeRef()

        selectionRect = None

        if node.level:
            painter.setBrush(QtGui.QColor(0, 0, 0, 0))
            painter.setPen(QtGui.QColor(0, 0, 0, 0))
            pix = QtGui.QPixmap("Resources/BlackLevel.png")
            painter.drawPixmap(-pix.width()//2, -pix.height()//2, pix)
            selectionRect = self._boundingRect.adjusted(1,5,-1,-5)

        elif node.mapChange is not None:
            painter.setBrush(QtGui.QColor(0, 0, 0, 0))
            painter.setPen(QtGui.QColor(0, 0, 0, 0))
            pix = QtGui.QPixmap("Resources/ExitWorld.png")
            painter.drawPixmap(-pix.width()//2, -pix.height()//2, pix)

            textPath = QtGui.QPainterPath()
            font = QtGui.QFont("Times", 22)
            font.setStyleStrategy(QtGui.QFont.ForceOutline)
            textPath.addText(-6, 3, font, str(node.mapID))

            painter.setBrush(QtGui.QColor(140, 140, 255))
            pen = QtGui.QPen(QtGui.QColor(80, 80, 255))
            pen.setWidth(1)
            pen.setStyle(Qt.SolidLine)
            painter.setPen(pen)
            painter.drawPath(textPath)

            selectionRect = self._boundingRect.adjusted(1,5,-1,-5)

        elif node.worldDefID is not None:
            painter.setBrush(QtGui.QColor(0, 0, 0, 0))
            painter.setPen(QtGui.QColor(0, 0, 0, 0))
            painter.drawPixmap(self._worldChangeRect.topLeft(), QtGui.QPixmap("Resources/WorldChange.png"))
            selectionRect = self._worldChangeRect

        elif len(node.exits) != 2:
            if self.isLayerSelected:
                brush = QtGui.QBrush(QtGui.QColor(255, 40, 40))
            else:
                brush = QtGui.QBrush(QtGui.QColor(255, 220, 220))
            painter.setPen(QtGui.QColor(255, 255, 255))
            painter.setBrush(brush)
            painter.drawEllipse(self._stopRect)
            selectionRect = self._stopRect.adjusted(-1,-1,1,1)

        else:
            if self.isLayerSelected:
                brush = QtGui.QBrush(QtGui.QColor(255, 40, 40))
            else:
                brush = QtGui.QBrush(QtGui.QColor(255, 255, 255))
            painter.setPen(QtGui.QColor(255, 255, 255))
            painter.setBrush(brush)
            painter.drawEllipse(self._tinyRect)
            selectionRect = self._tinyRect.adjusted(-1,-1,1,1)


        if self.isSelected():
            painter.setPen(self.SELECTION_PEN)
            painter.setBrush(QtGui.QColor(0,0,0,0))
            painter.drawEllipse(selectionRect)


    def remove(self, withItem=False):
        node = self._nodeRef()
        layer = KP.map.pathLayer

        try:
            layer.nodes.remove(node)
        except ValueError:
            pass

        KP.mainWindow.pathNodeList.removeLayer(node)

        if len(node.exits) == 2:
            # let's try to join the two!
            pathOne, pathTwo = node.exits
            pathOneL = KP.mainWindow.pathNodeList.findLayerFor(pathOne)
            pathTwoL = KP.mainWindow.pathNodeList.findLayerFor(pathTwo)

            start1, end1 = pathOne._startNodeRef(), pathOne._endNodeRef()
            start2, end2 = pathTwo._startNodeRef(), pathTwo._endNodeRef()

            if start1 == node:
                start = end1
            else:
                start = start1

            if start2 == node:
                end = end2
            else:
                end = start2

            # make sure no path already exists between these nodes
            nope = False

            for pathToCheck in start.exits:
                if pathToCheck._startNodeRef() == end:
                    nope = True
                elif pathToCheck._endNodeRef() == end:
                    nope = True

            if not nope:
                joinedPath = KPPath(start, end, pathOne)

                # if both paths have the same tileset, just use that one
                if pathOneL.tileset == pathTwoL.tileset:
                    tileset = pathOneL.tileset
                else:
                    tileset = None

                if KP.mainWindow.pathNodeList.addLayer(joinedPath, False, tileset=tileset):
                    layer.paths.append(joinedPath)
                    item = KPEditorPath(joinedPath)
                    self.scene().addItem(item)

            for path in (pathOne, pathTwo):
                path.qtItem.remove(True)
        else:
            # we can't join them so just nuke them
            for exit in node.exits[:]:
                exit.qtItem.remove(True)

        if withItem:
            self.scene().removeItem(self)


class KPEditorPath(QtWidgets.QGraphicsLineItem):

    def __init__(self, path):
        QtWidgets.QGraphicsLineItem.__init__(self)

        self.setFlag(self.ItemIsSelectable, True)

        self.setZValue(100)

        startNode = path._startNodeRef().qtItem
        endNode = path._endNodeRef().qtItem

        startNode.update()
        endNode.update()

        self._startNodeRef = weakref.ref(startNode)
        self._endNodeRef = weakref.ref(endNode)
        self._pathRef = weakref.ref(path)
        self.isLayerSelected = False

        path.qtItem = self

        if not hasattr(KPEditorPath, 'PEN'):
            KPEditorPath.BRUSH = QtGui.QBrush(QtGui.QColor(255, 255, 255, 140))
            KPEditorPath.PEN = QtGui.QPen(KPEditorPath.BRUSH, 8, Qt.SolidLine, Qt.RoundCap)
        self.setPen(KPEditorPath.PEN)

        if not hasattr(KPEditorPath, 'SELECTION_PEN'):
            KPEditorPath.SELECTION_PEN = QtGui.QPen(Qt.blue, 1, Qt.DotLine)

        self.updatePosition()

    def mousePressEvent(self, event):
        if event.button() != Qt.LeftButton:
            return
        if QtWidgets.QApplication.keyboardModifiers() != QtCore.Qt.ControlModifier:
            return

        # modify the unlock settings
        from unlock import KPUnlockSpecDialog

        dlg = KPUnlockSpecDialog('path', 'unlocked')

        if hasattr(self._pathRef(), 'unlockSpec'):
            dlg.setSpec(self._pathRef().unlockSpec)

        result = dlg.exec_()
        if result == QtWidgets.QDialog.Accepted:
            print("New spec:", dlg.spec)
            self._pathRef().unlockSpec = dlg.spec


    def updatePosition(self):
        path = self._pathRef()

        sn = path._startNodeRef()
        en = path._endNodeRef()
        if sn is None or en is None:
            return

        x1, y1 = path._startNodeRef().position
        x2, y2 = path._endNodeRef().position

        originLine = QtCore.QLineF(x1+12, y1+12, x2+12, y2+12)
        self.setPos(originLine.pointAt(0.5))
        dy = originLine.dy()/2
        dx = originLine.dx()/2

        self.setLine(QtCore.QLineF(-dx, -dy, dx, dy))


    def setLayerSelected(self, selected):
        self.isLayerSelected = selected
        self.update()


    def itemChange(self, change, value):
        if change == QtWidgets.QGraphicsItem.ItemSelectedHasChanged:
            KP.mainWindow.pathEditorDock.setVisible(value)
            KP.mainWindow.pathEditor.setPath(self._pathRef())

        return QtWidgets.QGraphicsLineItem.itemChange(self, change, value)


    def paint(self, painter, option, widget):

        painter.setRenderHint(QtGui.QPainter.Antialiasing)

        if self.isLayerSelected:
            brush = QtGui.QBrush(QtGui.QColor(255, 40, 40, 200))
            pen = QtGui.QPen(brush, 12, Qt.SolidLine, Qt.RoundCap)
            painter.setPen(pen)
            painter.setBrush(brush)
        else:
            painter.setPen(KPEditorPath.PEN)

        painter.drawLine(self.line())

        if self.isSelected():
            painter.setPen(self.SELECTION_PEN)
            painter.setBrush(QtGui.QColor(0,0,0,0))
            painter.drawPath(self.shape())


    def remove(self, withItem=False):
        if hasattr(self, 'hasBeenRemovedAlready'):
            return

        self.hasBeenRemovedAlready = True

        path = self._pathRef()
        layer = KP.map.pathLayer
        KP.mainWindow.pathNodeList.removeLayer(path)

        layer.paths.remove(path)

        for ref in (self._startNodeRef, self._endNodeRef):
            node = ref()._nodeRef()
            try:
                node.exits.remove(path)
                node.qtItem.update()
            except ValueError:
                pass

        if withItem:
            self.scene().removeItem(self)
