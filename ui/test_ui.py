#!/usr/bin/python3
# -*- coding: utf-8 -*-

import os

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QListWidget, QGroupBox, QStackedWidget, QPushButton, QHBoxLayout, \
    QListWidgetItem, QSpacerItem, QSizePolicy

from PyQt5.QtCore import pyqtSignal


class TestWidget(QWidget):
    SIG_START_TEST = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.__p = os.path.dirname(os.path.abspath(__file__))

        self.lay = QVBoxLayout(self)

        self.test_list = QListWidget(self)
        self.test_list.setMaximumHeight(400)

        self.lay.addWidget(self.test_list)

        self.parameter_group = QGroupBox(self)
        self.parameter_group.setTitle('Test Parameters')
        self.param_lay = QHBoxLayout(self.parameter_group)
        self.lay.addWidget(self.parameter_group)

        self.test_parameter = QStackedWidget(self)
        self.param_lay.addWidget(self.test_parameter)

        self.spacer = QSpacerItem(0, 0, QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.lay.addSpacerItem(self.spacer)

        self.do_single_test_btn = QPushButton('Test')
        self.lay.addWidget(self.do_single_test_btn)

        self.test_list.currentItemChanged.connect(self.on_current_changed)

        self.do_single_test_btn.clicked.connect(self._on_single_test)

    def _on_single_test(self):
        self.SIG_START_TEST.emit()

    def add_test(self, test_case):
        pass
        print(test_case, test_case.name, type(test_case.name))
        self.test_list.addItem(str(test_case.name))
        self.test_parameter.addWidget(test_case.parameters.widget)

    def on_current_changed(self, *args, **kwargs):
        ind = self.test_list.currentIndex()
        self.test_parameter.setCurrentIndex(ind.row())
        print(args, kwargs)

    def get_current_test(self):
        ind = self.test_list.currentItem()
        return ind.text()

if __name__ == '__main__':
    pass
