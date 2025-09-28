#!/usr/bin/python3
# -*- coding: utf-8 -*-

import numpy as np
import scipy

from .base_test_class import TestCase

from .gui_parameter import FrequencyParameter, IntParameter


class TestCase_StepResponse(TestCase):
    def __init__(self, fig, axes):
        super().__init__(fig, axes)
        self.name = 'Step Response'

        self.parameters.add_parameter(IntParameter('data length', initial=100))
        self.parameters.add_parameter(IntParameter('step at [data n]', initial=10))
        self.parameters.add_parameter(IntParameter('Amplitude', initial=2 ** self.input_vector_width // 2 - 1))

        self.freq_time_stamp = None

    def make_data(self, f_s, repetition):
        # f_sig = 500
        d_len = self.parameters['data length'].value()
        step_n = self.parameters['step at [data n]'].value()
        ampl = self.parameters['Amplitude'].value()

        t_sig = np.arange(0, d_len / f_s, 1 / f_s)
        sig = np.zeros(len(t_sig))
        sig[step_n:] = ampl

        sig_out = np.int16(sig)
        t_tot = max(1, int(t_sig[-1] * 1e6))
        return t_sig, sig_out, f'{t_tot} us'

    def evaluate_output(self, t_orig, t_arr, in_data, out_data, f_s, repetition):
        arr = out_data

        self.axes = self.fig.subplot_mosaic('AA\nCC')
        axA = self.axes['A']
        axC = self.axes['C']

        axA.plot(t_orig, in_data)
        axA.set_title('Input time signal')

        axC.plot(t_arr, arr, label='out')
        axC.set_title('Output time signal')

        self.fig.tight_layout()

    def make_plot(self):
        pass