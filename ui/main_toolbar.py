#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os

from PyQt5.QtWidgets import (QToolBar, QToolButton, QAction, QMenu, QLabel,
                             QSizePolicy, QWidget, QComboBox, QFileDialog, QMessageBox)
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtCore import Qt, pyqtSignal


class MainToolBar(QToolBar):
    SIG_NEW_FILE = pyqtSignal(str)

    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle('Main Toolbar')
        self.app = parent

        self.actionList = []
        self.actionTriggered.connect(self.__onActionTriggered)

        this_p = os.path.abspath(os.path.dirname(__file__))

        act = QAction()
        act.setIcon(QIcon(os.path.join(this_p, 'Open.png')))
        act.triggered.connect(self.__on_file_open)
        self.addAction(act)
        self.actionList.append(act)

        self.file_label = QLabel()

        self.addWidget(self.file_label)

        self.filename_var = r'D:\fpga_fir_fun\test_board\quartus\my_vhdl\FIR\offline_fir_tests\direct_form\my_fir_direct.vhdl'
        self.file_label.setText(self.filename_var)

    def __on_file_open(self):
        # Loading a .vhdl or .hdl
        s = '(*.vhdl; *.hdl);;'

        file, ext = QFileDialog.getOpenFileName(self, 'Load VHDL File',
                                                '../', s, '(*.vhdl)')

        if file != '':

            try:
                self.file_label.setText(file)
                self.filename_var = file
                self.SIG_NEW_FILE.emit(file)

            except FileNotFoundError:
                errorMsg = QMessageBox()
                errorMsg.setIcon(QMessageBox.Critical)

                errorMsg.setText(f'File Not Found:\n{file}')

                errorMsg.setWindowTitle("Error")
                errorMsg.exec()
                return

    def triggerAction(self, index):
        if index > len(self.actionList):
            return
        self.actionList[index - 1].triggered.emit()
        self.actionList[index - 1].setChecked(True)

    def __onActionTriggered(self, action):
        for each in self.actions():
            if each == action:
                continue
            each.setChecked(False)

    def addTab(self, icon, tooltip, callback, *args):
        act = QAction()
        act.setIcon(QIcon(f'{icon}'))
        act.setToolTip(tooltip)
        act.setCheckable(True)
        act.triggered.connect(callback)
        self.addAction(act)
        self.actionList.append(act)

    def addSpacer(self):
        self.spacer = QWidget()
        self.spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.addWidget(self.spacer)

    def addExitAction(self):
        # Exit-Button
        self.acQuit = QAction()
        self.acQuit.setIcon(QIcon(self.app.picPath + 'Exit.ico'))
        self.acQuit.setToolTip("Close Program")
        self.acQuit.triggered.connect(self.app.quit)
        self.addAction(self.acQuit)

    def addSettingsAction(self):
        # special handled, since global and icon at the end of the Toolbar
        self.acSettings = QAction()
        self.acSettings.setIcon(QIcon(self.app.picPath + 'settings.png'))
        self.acSettings.setToolTip("Global Settings")
        self.acSettings.triggered.connect(self.app.setSettingsTab)
        self.addAction(self.acSettings)
