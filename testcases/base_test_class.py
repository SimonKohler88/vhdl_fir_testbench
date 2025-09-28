#!/usr/bin/python3
# -*- coding: utf-8 -*-
import logging
import subprocess

import numpy as np

from .gui_parameter import ParameterContainer
from .vhdl_helper import generate_testbench


class TestCase:
    def __init__(self, fig, axes, input_vector_width=12):
        self.fig = fig
        self.axes = axes
        self.parameters = ParameterContainer()
        self.__sim_time = '6ms'
        self.repetitions = 1
        self.input_vector_width = input_vector_width

    def make_data(self, f_s: np.array, repetition) -> tuple[np.array, np.array, str]:
        raise NotImplementedError()

    def evaluate_output(self, t_orig: np.array, t_arr: np.array, data_in: np.array, data_out: np.array, f_s,
                        repetition):
        raise NotImplementedError()

    def make_plot(self):
        raise NotImplementedError()

    def evaluate_input(self):
        for k, v in self.parameters.items():
            v.validate()

    def pre_test_func(self):
        pass

    def parse_output_file_and_evaluate(self, t, output_file: str, data_in: np.array, f_s, repetition):
        def twos_complement(hexstr, bits):
            value = int(hexstr, 16)
            if value & (1 << (bits - 1)):
                value -= 1 << bits
            return value

        with open(output_file, 'r') as f:
            out_lines = f.readlines()

        arr = []
        l_arr = len(out_lines)
        for i, line in enumerate(out_lines):
            if 'X' in line:
                logging.warning(f'Warning: X in line {i}/{l_arr}')
                arr.append(np.nan)
            else:
                num = twos_complement(line.strip(), self.input_vector_width)
                arr.append(num)

        t_arr = np.linspace(0, len(arr) / f_s, len(arr))
        self.fig.clear()
        self.evaluate_output(t, t_arr, data_in, np.array(arr), f_s, repetition)

    def test(self, file, output_file, f_s):
        self.evaluate_input()

        self.pre_test_func()

        for i in range(self.repetitions):
            t, sig, self.__sim_time = self.make_data(f_s, i)

            tb_file = generate_testbench(file, self.__sim_time, sig, output_file, f_s)
            tb_name = tb_file.split('.')[0]

            # execute ghdl
            cmd_1 = ['ghdl', '-a', '--std=08', file, tb_file]
            logging.info(', '.join(cmd_1))
            result = subprocess.run(cmd_1)

            logging.info(f'Returncode: {result.returncode}')
            logging.info(f'Stdout: {result.stdout}')
            logging.info(f'Stderr: {result.stderr}')

            cmd = ['ghdl', '-r', '--std=08', '--time-resolution=ns', tb_name, '--wave=func.vcd',
                   f'--stop-time={self.__sim_time}'.replace(' ', '')]
            logging.info(', '.join(cmd))
            result = subprocess.run(cmd)
            logging.info(f'Returncode: {result.returncode}')
            logging.info(f'Stdout: {result.stdout}')
            logging.info(f'Stderr: {result.stderr}')

            self.parse_output_file_and_evaluate(t, output_file, sig, f_s, i)
        self.make_plot()

        logging.info('Done')
