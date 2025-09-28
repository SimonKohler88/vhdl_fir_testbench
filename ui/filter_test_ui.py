#!/usr/bin/python3
# -*- coding: utf-8 -*-
import logging
import os

from PyQt5.QtWidgets import QWidget, QSplitter, QVBoxLayout, QHBoxLayout, QTextEdit, QPlainTextEdit
from PyQt5.QtCore import Qt, pyqtSignal, QObject

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure
import matplotlib.image as mpimg

from direct_form.fir_test_bench.ui.test_ui import TestWidget


class MainFilterTestWidget(QWidget):
    SIG_START_TEST = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.plt_w = PlotWidget()

        # self.console_widget.setReadOnly(True)

        self.splitter = QSplitter()
        self.splitter.setOrientation(Qt.Horizontal)
        self.splitter.setOpaqueResize(False)
        self.splitter.setStretchFactor(1, 10)
        self.splitter.setStretchFactor(0, 1)

        self.splitter2 = QSplitter()
        self.splitter2.setOrientation(Qt.Vertical)
        self.splitter2.setOpaqueResize(False)
        self.splitter2.setStretchFactor(1, 10)
        self.splitter2.setStretchFactor(0, 1)

        self.console_widget = QTextEditLogger(self.splitter2)
        self.console_widget.setFormatter(logging.Formatter('%(message)s'))
        logging.getLogger().addHandler(self.console_widget)

        self.test_widget = TestWidget(self.splitter)
        self.test_widget.SIG_START_TEST.connect(self.SIG_START_TEST.emit)

        self.splitter2.addWidget(self.plt_w)
        self.splitter2.addWidget(self.console_widget.widget)

        self.splitter.addWidget(self.test_widget)
        self.splitter.addWidget(self.splitter2)

        self.lay = QHBoxLayout()
        self.lay.addWidget(self.splitter)
        self.setLayout(self.lay)

    def get_current_test(self):
        return self.test_widget.get_current_test()

    def add_test(self, test_case):
        self.test_widget.add_test(test_case)


class PlotWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout()

        self.sc = MplCanvas(self, width=5, height=4, dpi=100)
        self.toolbar = NavigationToolbar2QT(self.sc, self)

        self.__p = os.path.dirname(os.path.abspath(__file__))

        img = mpimg.imread(os.path.join(self.__p, 'bender.png'))
        self.sc.axes.imshow(img)
        self.sc.axes.set_ylabel('Awesomeness')
        self.sc.axes.set_xlabel('Insanelyness')
        lay.addWidget(self.toolbar)
        lay.addWidget(self.sc)
        self.setLayout(lay)


class MplCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = self.fig.add_subplot(111)
        super().__init__(self.fig)


class QTextEditLogger(logging.Handler, QObject):
    appendPlainText = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__()
        QObject.__init__(self)
        self.widget = QPlainTextEdit(parent)
        self.widget.setReadOnly(True)
        self.appendPlainText.connect(self.widget.appendPlainText)


    def emit(self, record):
        print('log')
        msg = self.format(record)
        self.appendPlainText.emit(msg)

    def clear(self):
        self.widget.clear()
