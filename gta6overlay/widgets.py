from PyQt5 import QtCore, QtGui, QtWidgets

ACCENT = "#6d7cff"

QSS = """
QWidget { color: #e7e9ee; font-family: 'Segoe UI Variable Text', 'Segoe UI', 'Inter', sans-serif; font-size: 9pt; }
QWidget#root { background: #14161b; }
QLabel { background: transparent; }
QLabel#title { font-size: 13pt; font-weight: 600; }
QLabel#h2 { font-size: 10pt; font-weight: 600; }
QLabel#muted { color: #8b93a3; font-size: 8pt; }
QLabel#big { font-size: 20pt; font-weight: 600; }
QFrame#card, QFrame#group { background: #1b1e25; border: 1px solid #272b35; border-radius: 10px; }
QFrame#banner { background: #232a4a; border: 1px solid #3a4590; border-radius: 10px; }
QFrame#sep { background: #272b35; max-height: 1px; min-height: 1px; border: none; }
QPushButton { border-radius: 7px; padding: 6px 14px; border: 1px solid #2c303b; background: #1b1e25; color: #c9cdd8; }
QPushButton:hover { background: #242836; border-color: #3a4052; }
QPushButton:disabled { color: #596070; background: #181a20; }
QPushButton#primary { background: #6d7cff; border-color: #6d7cff; color: #ffffff; font-weight: 600; }
QPushButton#primary:hover { background: #8290ff; border-color: #8290ff; }
QPushButton#primary:disabled { background: #2c3358; border-color: #2c3358; color: #7b83ad; }
QPushButton#youtube { background: #e5453d; border-color: #e5453d; color: #ffffff; font-weight: 600; padding: 9px 14px; }
QPushButton#youtube:hover { background: #f05a52; border-color: #f05a52; }
QPushButton#donate { background: #f2b544; border-color: #f2b544; color: #20190a; font-weight: 600; padding: 9px 14px; }
QPushButton#donate:hover { background: #f7c565; border-color: #f7c565; }
QPushButton#danger { color: #ff8b8b; }
QPushButton#danger:hover { background: #2e1d22; border-color: #5a2b33; }
QPushButton#mini { padding: 2px 9px; border-radius: 6px; font-size: 8pt; }
QFrame#chip { background: #1b1e25; border: 1px solid #272b35; border-radius: 8px; }
QFrame#chip:hover { background: #222633; border-color: #3a4052; }
QFrame#chip[on="true"] { background: #232948; border: 1px solid #6d7cff; }
QFrame#chip[on="true"]:hover { background: #2a3158; }
QLineEdit#search { background: #1b1e25; border: 1px solid #2c303b; border-radius: 9px; padding: 8px 12px; }
QLineEdit#search:focus { border-color: #6d7cff; }
QPushButton#gbtn { text-align: left; border: none; background: transparent; font-weight: 600; padding: 2px 0; }
QPushButton#gbtn:hover { background: transparent; }
QComboBox { background: #14161b; border: 1px solid #2c303b; border-radius: 7px; padding: 5px 10px; min-height: 18px; }
QComboBox:hover { border-color: #3a4052; }
QComboBox QAbstractItemView { background: #1b1e25; border: 1px solid #2c303b; selection-background-color: #6d7cff;
                              outline: 0; padding: 2px; }
QSlider::groove:horizontal { height: 4px; background: #2a2e3a; border-radius: 2px; }
QSlider::sub-page:horizontal { background: #6d7cff; border-radius: 2px; }
QSlider::handle:horizontal { background: #ffffff; width: 14px; height: 14px; margin: -5px 0; border-radius: 7px; }
QSlider::sub-page:horizontal:disabled { background: #3a3f4b; }
QSlider::handle:horizontal:disabled { background: #6b7280; }
QProgressBar { background: #232733; border: none; border-radius: 4px; max-height: 8px; min-height: 8px;
               text-align: center; color: transparent; }
QProgressBar::chunk { background: #6d7cff; border-radius: 4px; }
QTabBar { background: transparent; }
QTabBar::tab { background: transparent; color: #8b93a3; padding: 9px 4px; border: none;
               border-bottom: 2px solid #272b35; font-weight: 600; }
QTabBar::tab:selected { color: #ffffff; border-bottom: 2px solid #6d7cff; }
QTabBar::tab:hover:!selected { color: #c9cdd8; border-bottom: 2px solid #3a4052; }
QAbstractScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }
QScrollBar:vertical { background: transparent; width: 8px; margin: 2px 0; }
QScrollBar::handle:vertical { background: #333846; border-radius: 3px; min-height: 28px; }
QScrollBar::handle:vertical:hover { background: #454c5e; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: none; }
QToolTip { background: #1b1e25; color: #e7e9ee; border: 1px solid #2c303b; padding: 3px 6px; }
QMessageBox, QFileDialog, QColorDialog { background: #14161b; }
"""


class NoWheelComboBox(QtWidgets.QComboBox):
    def wheelEvent(self, event):
        event.ignore()


class NoWheelSlider(QtWidgets.QSlider):
    def wheelEvent(self, event):
        event.ignore()


def muted(text, wrap=True):
    label = QtWidgets.QLabel(text)
    label.setObjectName("muted")
    label.setWordWrap(wrap)
    return label


def separator():
    line = QtWidgets.QFrame()
    line.setObjectName("sep")
    return line


class Switch(QtWidgets.QAbstractButton):
    def __init__(self, checked=False):
        super().__init__()
        self.setCheckable(True)
        self.setChecked(checked)
        self.setFixedSize(32, 18)
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self._partial = False

    def setPartial(self, value):
        if value != self._partial:
            self._partial = value
            self.update()

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        if not self.isEnabled():
            track, cx = QtGui.QColor("#2a2e3a"), (self.width() - 9 if self.isChecked() else 9)
        elif self._partial:
            track, cx = QtGui.QColor("#454d99"), self.width() / 2
        elif self.isChecked():
            track, cx = QtGui.QColor(ACCENT), self.width() - 9
        else:
            track, cx = QtGui.QColor("#3a3f4b"), 9
        p.setPen(QtCore.Qt.NoPen)
        p.setBrush(track)
        p.drawRoundedRect(QtCore.QRectF(0, 0, self.width(), self.height()), 9, 9)
        p.setBrush(QtGui.QColor("#ffffff" if self.isEnabled() else "#7b8190"))
        p.drawEllipse(QtCore.QPointF(cx, 9), 6.5, 6.5)


class Card(QtWidgets.QFrame):
    def __init__(self, title=None, subtitle=None):
        super().__init__()
        self.setObjectName("card")
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        self.body = QtWidgets.QVBoxLayout(self)
        self.body.setContentsMargins(14, 12, 14, 12)
        self.body.setSpacing(10)
        if title:
            head = QtWidgets.QLabel(title)
            head.setObjectName("h2")
            self.body.addWidget(head)
        if subtitle:
            self.body.addWidget(muted(subtitle))

    def add(self, widget):
        self.body.addWidget(widget)
        return widget

    def add_layout(self, layout):
        self.body.addLayout(layout)
        return layout


class ToggleRow(QtWidgets.QWidget):
    clicked = QtCore.pyqtSignal(bool)

    def __init__(self, title, subtitle=None, checked=False):
        super().__init__()
        lay = QtWidgets.QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        col = QtWidgets.QVBoxLayout()
        col.setSpacing(0)
        self.title = QtWidgets.QLabel(title)
        col.addWidget(self.title)
        self.subtitle = None
        if subtitle:
            self.subtitle = muted(subtitle)
            col.addWidget(self.subtitle)
        self.switch = Switch(checked)
        self.switch.clicked.connect(self.clicked)
        lay.addLayout(col, 1)
        lay.addWidget(self.switch, 0, QtCore.Qt.AlignVCenter)

    def set_checked(self, value):
        if self.switch.isChecked() != value:
            self.switch.setChecked(value)

    def set_subtitle(self, text):
        if self.subtitle is not None:
            self.subtitle.setText(text)


class MiniToggle(QtWidgets.QWidget):
    clicked = QtCore.pyqtSignal(bool)

    def __init__(self, title, tip="", checked=False):
        super().__init__()
        lay = QtWidgets.QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(7)
        self.title = QtWidgets.QLabel(title)
        self.switch = Switch(checked)
        self.switch.clicked.connect(self.clicked)
        lay.addWidget(self.title)
        lay.addWidget(self.switch)
        self.setToolTip(tip)

    def set_checked(self, value):
        if self.switch.isChecked() != value:
            self.switch.setChecked(value)

    def set_subtitle(self, text):
        self.setToolTip(text)


class SliderRow(QtWidgets.QWidget):
    changed = QtCore.pyqtSignal(int)

    def __init__(self, title, lo, hi, value, fmt="{}", hint=None):
        super().__init__()
        self.fmt = fmt
        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        top = QtWidgets.QHBoxLayout()
        self.title = QtWidgets.QLabel(title)
        self.value = QtWidgets.QLabel(fmt.format(value))
        self.value.setObjectName("muted")
        top.addWidget(self.title)
        top.addStretch(1)
        top.addWidget(self.value)
        lay.addLayout(top)
        self.slider = NoWheelSlider(QtCore.Qt.Horizontal)
        self.slider.setRange(lo, hi)
        self.slider.setValue(value)
        self.slider.valueChanged.connect(self._moved)
        lay.addWidget(self.slider)
        if hint:
            lay.addWidget(muted(hint))

    def _moved(self, v):
        self.value.setText(self.fmt.format(v))
        self.changed.emit(v)

    def set_value(self, v):
        if self.slider.value() != v:
            self.slider.blockSignals(True)
            self.slider.setValue(v)
            self.slider.blockSignals(False)
            self.value.setText(self.fmt.format(v))

    def setEnabled(self, enabled):
        super().setEnabled(enabled)
        self.title.setStyleSheet("" if enabled else "color: #596070;")


class ComboRow(QtWidgets.QWidget):
    picked = QtCore.pyqtSignal(object)

    def __init__(self, title, items=(), extra=None, hint=None):
        super().__init__()
        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        lay.addWidget(QtWidgets.QLabel(title))
        row = QtWidgets.QHBoxLayout()
        row.setSpacing(8)
        self.combo = NoWheelComboBox()
        self.combo.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.combo.setMinimumContentsLength(12)
        row.addWidget(self.combo, 1)
        if extra is not None:
            row.addWidget(extra)
        lay.addLayout(row)
        if hint:
            lay.addWidget(muted(hint))
        self.set_items(items)
        self.combo.activated.connect(lambda i: self.picked.emit(self.combo.itemData(i)))

    def set_items(self, items, current=None):
        self.combo.blockSignals(True)
        self.combo.clear()
        for label, data in items:
            self.combo.addItem(label, data)
        self.set_current(current)
        self.combo.blockSignals(False)

    def set_current(self, data):
        i = self.combo.findData(data)
        if i >= 0:
            self.combo.setCurrentIndex(i)


class SetChip(QtWidgets.QFrame):
    toggled = QtCore.pyqtSignal(bool)
    colour_requested = QtCore.pyqtSignal()
    only_requested = QtCore.pyqtSignal()

    def __init__(self, name):
        super().__init__()
        self.setObjectName("chip")
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        self.setCursor(QtCore.Qt.PointingHandCursor)
        self.setFixedHeight(38)
        self.name = name
        self.on = None
        lay = QtWidgets.QHBoxLayout(self)
        lay.setContentsMargins(7, 0, 9, 0)
        lay.setSpacing(8)
        self.icon = QtWidgets.QLabel()
        self.icon.setFixedSize(26, 26)
        self.icon.setAlignment(QtCore.Qt.AlignCenter)
        self.label = QtWidgets.QLabel()
        self.label.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        self.count = QtWidgets.QLabel("")
        self.count.setObjectName("muted")
        lay.addWidget(self.icon)
        lay.addWidget(self.label, 1)
        lay.addWidget(self.count)
        self.setToolTip(f"{name}\nClick to show or hide. Right-click for more.")
        self._elide()

    def _elide(self):
        metrics = self.label.fontMetrics()
        width = max(20, self.label.width())
        self.label.setText(metrics.elidedText(self.name, QtCore.Qt.ElideRight, width))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._elide()

    def set_on(self, on):
        if on != self.on:
            self.on = on
            self.setProperty("on", on)
            self.style().unpolish(self)
            self.style().polish(self)
            self.label.setStyleSheet("" if on else "color: #7d8596;")

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            self.toggled.emit(not self.on)

    def contextMenuEvent(self, event):
        menu = QtWidgets.QMenu(self)
        menu.addAction("Show only this", self.only_requested.emit)
        menu.addAction("Change colour...", self.colour_requested.emit)
        menu.exec_(event.globalPos())


class GroupSection(QtWidgets.QFrame):
    COLUMNS = 2

    def __init__(self, engine, group, ids, collapsed, on_change, on_pick):
        super().__init__()
        self.engine, self.group, self.ids = engine, group, ids
        self.collapsed, self.on_change, self.on_pick = collapsed, on_change, on_pick
        self.filtering = False
        self.visible_ids = list(ids)
        self.setObjectName("group")
        self.setAttribute(QtCore.Qt.WA_StyledBackground, True)
        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        head = QtWidgets.QWidget()
        hl = QtWidgets.QHBoxLayout(head)
        hl.setContentsMargins(12, 8, 10, 8)
        hl.setSpacing(6)
        self.btn = QtWidgets.QPushButton()
        self.btn.setObjectName("gbtn")
        self.btn.setCursor(QtCore.Qt.PointingHandCursor)
        self.btn.clicked.connect(self.toggle_open)
        self.count = QtWidgets.QLabel("")
        self.count.setObjectName("muted")
        self.all_btn = QtWidgets.QPushButton("All")
        self.none_btn = QtWidgets.QPushButton("None")
        for b, on in ((self.all_btn, True), (self.none_btn, False)):
            b.setObjectName("mini")
            b.setCursor(QtCore.Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, on=on: self._bulk(on))
        hl.addWidget(self.btn, 1)
        hl.addWidget(self.count)
        hl.addWidget(self.all_btn)
        hl.addWidget(self.none_btn)
        lay.addWidget(head)

        self.body = QtWidgets.QWidget()
        self.grid = QtWidgets.QGridLayout(self.body)
        self.grid.setContentsMargins(10, 0, 10, 10)
        self.grid.setSpacing(6)
        for c in range(self.COLUMNS):
            self.grid.setColumnStretch(c, 1)
        self.chips = {}
        for i in ids:
            chip = SetChip(engine.catalog.set_names[i])
            chip.toggled.connect(lambda on, i=i: self._chip_toggled(i, on))
            chip.colour_requested.connect(lambda i=i: self.on_pick(i))
            chip.only_requested.connect(lambda i=i: self._only(i))
            self.chips[i] = chip
            self.restyle(i)
        self._layout_chips()
        lay.addWidget(self.body)
        self._apply_open()

    def _layout_chips(self):
        for chip in self.chips.values():
            self.grid.removeWidget(chip)
            chip.setVisible(False)
        for n, i in enumerate(self.visible_ids):
            self.grid.addWidget(self.chips[i], n // self.COLUMNS, n % self.COLUMNS)
            self.chips[i].setVisible(True)

    def apply_filter(self, matching):
        if matching is None:
            self.filtering = False
            self.visible_ids = list(self.ids)
            self.setVisible(True)
        else:
            self.filtering = True
            self.visible_ids = [i for i in self.ids if i in matching]
            self.setVisible(bool(self.visible_ids))
        self._layout_chips()
        self._apply_open()

    def _apply_open(self):
        opened = self.filtering or self.group not in self.collapsed
        self.body.setVisible(opened)
        self.btn.setText(("v  " if opened else ">  ") + self.group)

    def toggle_open(self):
        if self.filtering:
            return
        if self.group in self.collapsed:
            self.collapsed.remove(self.group)
        else:
            self.collapsed.append(self.group)
        self._apply_open()
        self.on_change()

    def _chip_toggled(self, i, on):
        self.engine.set_enabled(i, on)
        self.on_change()
        self.refresh(None)

    def _bulk(self, on):
        self.engine.set_many_enabled(self.visible_ids, on)
        self.on_change()
        self.refresh(None)

    def _only(self, i):
        eng = self.engine
        eng.set_many_enabled(range(len(eng.catalog.set_names)), False)
        eng.set_enabled(i, True)
        self.on_change()
        self.refresh(None)

    def restyle(self, i):
        icons = self.engine.icons
        if icons is not None:
            icons.invalidate(i)
            self.chips[i].icon.setPixmap(icons.pixmap(i, 24, "on" if self.engine.set_on[i] else "off"))

    def refresh(self, got):
        eng = self.engine
        for i in self.ids:
            chip, state = self.chips[i], bool(eng.set_on[i])
            if chip.on != state or not chip.icon.pixmap():
                chip.set_on(state)
                if eng.icons is not None:
                    chip.icon.setPixmap(eng.icons.pixmap(i, 24, "on" if state else "off"))
        if got is not None:
            total = eng.catalog.set_totals()
            for i in self.ids:
                text = f"{got[i]}/{total[i]}"
                if self.chips[i].count.text() != text:
                    self.chips[i].count.setText(text)
            self.count.setText(f"{sum(got[i] for i in self.ids)}/{sum(total[i] for i in self.ids)}")
