#!/usr/bin/python3
# -*- coding: utf-8 -*-
import sys

import os
import logging

from PyQt5.QtWidgets import (QApplication, QMainWindow)
from PyQt5.QtCore import QSettings, pyqtSignal
from PyQt5.QtGui import QIcon

from ui.main_ui import Ui_MainWindow
from vhdl_test import VhdlTester

#  Workaround to show correct Icon in Taskbar
import ctypes

myappid = 'SK_Dev.FilterTester'  # arbitrary string
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)


class Application(QMainWindow):

    def __init__(self, **kw):
        super().__init__()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        this_path = os.path.dirname(os.path.abspath(__file__))

        self.setWindowIcon(QIcon(os.path.join(this_path, 'ui', 'filter_symbol.png')))

        initial_f = self.ui.mainToolBar.filename_var

        self.current_test = None

        self.hdl_tester = VhdlTester(self.ui.filter_test_widget.plt_w.sc.fig,
                                     self.ui.filter_test_widget.plt_w.sc.axes)
        self.hdl_tester.set_file_to_test(initial_f)

        for each in self.hdl_tester.tests:
            self.ui.filter_test_widget.add_test(each)

        self.ui.filter_test_widget.SIG_START_TEST.connect(self.on_test_single)
        self.ui.mainToolBar.SIG_NEW_FILE.connect(self.on_file_changed)

        logging.info('Hallo')

    def on_file_changed(self, new_file):
        self.hdl_tester.set_file_to_test(new_file)

    def on_test_single(self):
        self.clear_terminal()

        test_name = self.ui.filter_test_widget.get_current_test()
        self.current_test = self.current_test = self.hdl_tester.get_test_instance_by_name(test_name)

        if self.current_test is not None:
            self.append_to_terminal_text(f'Testing {self.current_test.name}')

            self.hdl_tester.perform_test(self.current_test.name)
            self.ui.filter_test_widget.plt_w.sc.draw_idle()

        else:
            self.append_to_terminal_text(f'No Test Selected')
            return

    def dev_func(self):
        self.freq.validate()

    def test_all(self):
        self.append_to_terminal_text('Not implemented yet')

    def clear_terminal(self):
        self.ui.filter_test_widget.console_widget.clear()

    def append_to_terminal_text(self, text):
        # self.SIG_APPEND_TEXT.emit(text)
        pass
    #
    # def __on_append_text(self, text):
    #     self.ui.filter_test_widget.console_widget.append(text)


def catch_exceptions(cls, exception, traceback):
    sys.__excepthook__(cls, exception, traceback)


def main():
    # a new app instance
    app = QApplication(sys.argv)
    form = Application()
    form.show()
    # without this, the script exits immediately.
    sys.exit(app.exec_())


if __name__ == '__main__':
    # old_hook = sys.excepthook
    sys.excepthook = catch_exceptions
    main()
