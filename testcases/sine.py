#!/usr/bin/python3
# -*- coding: utf-8 -*-

import numpy as np
import scipy

from .base_test_class import TestCase
from .calc_helper import fft
from .gui_parameter import FrequencyParameter, IntParameter


class TestCase_Sine(TestCase):
    def __init__(self, fig, axes):
        super().__init__(fig, axes)
        self.name = 'Sine'
        self.parameters.add_parameter(FrequencyParameter('f_1 [Hz]', initial='500'))
        self.parameters.add_parameter(FrequencyParameter('f_2 [Hz]', initial='30k'))
        self.parameters.add_parameter(IntParameter('Amp. f_1', initial=1024))
        self.parameters.add_parameter(IntParameter('Amp. f_2', initial=100))
        self.parameters.add_parameter(IntParameter('sim time[ms]', initial=1))

    def make_data(self, f_s, repetition):
        # f_sig = 500
        f_sig = self.parameters['f_1 [Hz]'].value()
        f_2 = self.parameters['f_2 [Hz]'].value()
        a_f1 = self.parameters['Amp. f_1'].value()
        a_f2 = self.parameters['Amp. f_2'].value()
        sim_time_ms = self.parameters['sim time[ms]'].value()
        # f_2 = 50000
        t_sig = np.linspace(0, 1 / f_sig, 1024)
        A = a_f1
        B = a_f2
        w_sig_A = 2 * np.pi * f_sig
        w_sig_B = 2 * np.pi * f_2

        sig = (A * np.sin(w_sig_A * t_sig) + B * np.sin(w_sig_B * t_sig)) # + A
        t_interp = np.arange(0, t_sig[-1], 1 / f_s)
        sig_ex_interp = np.interp(t_interp, t_sig, sig)

        sig_out = np.int16(sig_ex_interp)
        return t_interp, sig_out, f'{sim_time_ms} ms'

    def evaluate_output(self, t_orig, t_arr, in_data, out_data, f_s, repetition):
        arr = out_data
        # arr = [int(line, 16) if not 'X' in line else np.nan for line in out_lines]
        t_arr = np.linspace(0, len(arr) / f_s, len(arr))

        self.axes = self.fig.subplot_mosaic('AACC\nBBDD')
        axA = self.axes['A']
        axB = self.axes['B']
        axC = self.axes['C']
        axD = self.axes['D']

        t_in = np.arange(0, len(in_data) / f_s, 1 / f_s)
        axA.plot(t_in, in_data)
        axA.set_title('Input time signal')

        axC.plot(t_arr, arr, label='out')
        axC.set_title('Output time signal')

        ## FFT input Signal

        x_f, y_f, _ = fft(in_data, t_in[1] - t_in[0])
        y_f[0] = 0  # not interessted in DC
        axB.stem(x_f, y_f)
        axB.set_title('FFT of interpolated signal')

        ## FFT filtered Signal

        x_f_fil, y_f_fil, _ = fft(arr, 1/f_s)
        y_f_fil[0] = 0  # not interessted in DC
        axD.stem(x_f_fil, y_f_fil)
        axD.set_title('FFT of filtered signal')

        # N_out = len(arr)
        # T_out = 1 / f_s
        #
        # yf_out = scipy.fftpack.fft(arr)
        # xf_out = np.linspace(0, f_s / 2, N_out // 2)
        # yf_out_norm = 2 / N_out * np.abs(yf_out[:N_out // 2])
        # # yf_out_norm[0] = yf_out_norm[0] / 2
        # yf_out_norm[0] = 0  # not interrested in DC
        # axD.plot(xf_out, yf_out_norm)
        # axD.set_title('FFT of output signal')

        self.fig.tight_layout()
        # plt.show()

    def make_plot(self):
        pass