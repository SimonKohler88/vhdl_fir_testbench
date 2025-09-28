#!/usr/bin/python3
# -*- coding: utf-8 -*-

import numpy as np
import scipy

from .base_test_class import TestCase

from .gui_parameter import FrequencyParameter, IntParameter


class TestCase_PulseSweep(TestCase):
    def __init__(self, fig, axes):
        super().__init__(fig, axes)
        self.name = 'Pulse Sweep'

        self.parameters.add_parameter(FrequencyParameter('f_start [Hz]', initial='200'))
        self.parameters.add_parameter(FrequencyParameter('f_stop [Hz]', initial='10k'))
        self.parameters.add_parameter(IntParameter('steps', initial=10))
        self.parameters.add_parameter(IntParameter('Amplitude +', initial=2 ** self.input_vector_width // 2 - 1))
        self.parameters.add_parameter(IntParameter('Amplitude -', initial=0))

        self.freq_time_stamp = None

    def make_data(self, f_s, repetition):
        f_start = self.parameters['f_start [Hz]'].value()
        f_stop = self.parameters['f_stop [Hz]'].value()
        f_step = self.parameters['steps'].value()
        ampl_p = self.parameters['Amplitude +'].value()
        ampl_m = self.parameters['Amplitude -'].value()

        frequencies = np.linspace(f_start, f_stop, f_step, endpoint=True)
        num_periods = 1

        sig = np.array([])
        for each_f in frequencies:
            n = int(1 / each_f / (1 / f_s))
            s = np.zeros(n)
            s[:n // 2] = ampl_p
            s[n // 2:] = ampl_m

            for i in range(num_periods):
                sig = np.append(sig, s)
        sig_len = len(sig)
        t_sig = np.arange(0, sig_len / f_s, 1 / f_s)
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
