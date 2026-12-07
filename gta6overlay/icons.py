import numpy as np
from PyQt5 import QtCore, QtGui

from . import config as C


def _tint(pixmap, grey_mix, alpha):
    image = pixmap.toImage().convertToFormat(QtGui.QImage.Format_ARGB32)
    w, h = image.width(), image.height()
    ptr = image.bits()
    ptr.setsize(image.byteCount())
    arr = np.frombuffer(ptr, np.uint8).reshape(h, image.bytesPerLine() // 4, 4)[:, :w].copy()
    lum = (arr[..., 0] * 0.114 + arr[..., 1] * 0.587 + arr[..., 2] * 0.299)[..., None]
    arr[..., :3] = (arr[..., :3] * (1 - grey_mix) + lum * grey_mix).astype(np.uint8)
    arr[..., 3] = (arr[..., 3] * alpha).astype(np.uint8)
    out = QtGui.QImage(arr.data, w, h, arr.strides[0], QtGui.QImage.Format_ARGB32).copy()
    return QtGui.QPixmap.fromImage(out)


def shape_pixmap(shape, color, size):
    pm = QtGui.QPixmap(size, size)
    pm.fill(QtCore.Qt.transparent)
    p = QtGui.QPainter(pm)
    p.setRenderHint(QtGui.QPainter.Antialiasing)
    p.setBrush(QtGui.QColor(color))
    p.setPen(QtGui.QPen(QtGui.QColor(0, 0, 0, 200), max(1.0, size / 12)))
    r = size / 2 - max(1.5, size / 10)
    c = size / 2
    pts = C.SHAPE_POINTS.get(shape)
    if pts is None:
        p.drawEllipse(QtCore.QPointF(c, c), r, r)
    else:
        p.drawPolygon(QtGui.QPolygonF([QtCore.QPointF(c + ux * r, c + uy * r) for ux, uy in pts]))
    p.end()
    return pm


class IconBook:
    STATES = {"on": (0.0, 1.0), "off": (1.0, 0.38), "found": (1.0, 0.5)}

    def __init__(self, data_dir, catalog, colors):
        self.dir = data_dir
        self.catalog = catalog
        self.colors = colors
        self._source = {}
        self._cache = {}

    def has_icon(self, i):
        return self._load(i) is not None

    def _load(self, i):
        if i not in self._source:
            rel = self.catalog.set_icons[i]
            pm = QtGui.QPixmap(str(self.dir / rel)) if rel else QtGui.QPixmap()
            self._source[i] = None if pm.isNull() else pm
        return self._source[i]

    def invalidate(self, i):
        for key in [k for k in self._cache if k[0] == i]:
            del self._cache[key]

    def pixmap(self, i, size, state="on"):
        size = int(size)
        key = (i, size, state)
        pm = self._cache.get(key)
        if pm is None:
            src = self._load(i)
            if src is None:
                gi = int(self.catalog.set_gidx[i])
                pm = shape_pixmap(self.catalog.group_shapes[gi], self.colors[i], size)
            else:
                pm = src.scaled(size, size, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
            mix, alpha = self.STATES[state]
            if state != "on":
                pm = _tint(pm, mix, alpha)
            self._cache[key] = pm
        return pm
