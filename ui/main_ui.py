#!/usr/bin/python3
# -*- coding: utf-8 -*-

import os

from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget, QLabel)
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import QCoreApplication, QMetaObject, Qt
from PyQt5.QtGui import QPixmap


from .main_toolbar import MainToolBar
from .filter_test_ui import MainFilterTestWidget
from PyQt5.QtGui import QPixmap

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("VHDL Filter Tester")
        MainWindow.resize(1009, 669)

        self.mainToolBar = MainToolBar(MainWindow)
        self.mainToolBar.setObjectName("mainToolBar")
        self.mainToolBar.setOrientation(Qt.Horizontal)
        MainWindow.addToolBar(Qt.TopToolBarArea, self.mainToolBar)

        self.filter_test_widget = MainFilterTestWidget()

        self.stackedWidget = QStackedWidget()

        self.lbl = QLabel('hallo')
        # self.stackedWidget.addWidget(self.lbl)
        self.stackedWidget.addWidget(self.filter_test_widget)
        self.stackedWidget.setCurrentIndex(0)


        MainWindow.setCentralWidget(self.stackedWidget)
        # QMetaObject.connectSlotsByName(MainWindow)


if __name__ == '__main__':
    pass
