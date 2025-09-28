#!/usr/bin/python3
# -*- coding: utf-8 -*-
import os
import logging

import testcases.test_registration as test_reg


class VhdlTester:
    def __init__(self, fig, axes):
        self.tests = [cls(fig, axes) for cls in test_reg.available_tests]

        self.file_to_test = None
        self.working_dir = None
        self.output_file = '../temp_out.txt'
        self.f_s = 125e3

    def set_file_to_test(self, file):
        if file is not None:
            self.file_to_test = file
            self.working_dir = os.path.dirname(file)

    def perform_test(self, test_name):
        if self.file_to_test is None:
            return False
        tst_inst = [n for n in self.tests if n.name == test_name][0]
        success = tst_inst.test(self.file_to_test, self.output_file, self.f_s)

    def get_test_instance_by_name(self, name):
        tst_inst = [n for n in self.tests if n.name == name][0]
        return tst_inst


