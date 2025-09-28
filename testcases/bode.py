#!/usr/bin/python3
# -*- coding: utf-8 -*-

import numpy as np

from .base_test_class import TestCase
from .calc_helper import fft
from .gui_parameter import FrequencyParameter, IntParameter


class TestCase_Bode(TestCase):
    def __init__(self, fig, axes):
        super().__init__(fig, axes)
        self.name = 'Bode'
        # self.parameters.add_parameter(FrequencyParameter('f_s [Hz]', initial='125k'))
        self.parameters.add_parameter(FrequencyParameter('f_start [Hz]', initial='200'))
        self.parameters.add_parameter(FrequencyParameter('f_stop [Hz]', initial='10k'))
        self.parameters.add_parameter(IntParameter('steps', initial=10))
        self.parameters.add_parameter(IntParameter('Amplitude', initial=1024))
        # self.parameters.add_parameter(IntParameter('End time', initial=5))

        self.frequencies = None
        self.results = []

    def pre_test_func(self):
        f_start = self.parameters['f_start [Hz]'].value()
        f_stop = self.parameters['f_stop [Hz]'].value()
        f_step = self.parameters['steps'].value()
        self.frequencies = np.linspace(f_start, f_stop, f_step, endpoint=True)
        self.repetitions = len(self.frequencies)
        self.results = []

    def make_data(self, f_s, repetition):

        f_ampl = self.parameters['Amplitude'].value()
        freq = self.frequencies[repetition]

        num_periods = 3
        t_total = 1 / freq * num_periods
        d_t = num_periods / freq / 1000
        t = np.arange(0, num_periods / freq, d_t)
        w = np.pi * 2 * freq
        s = f_ampl * np.sin(w * t)

        t_interp = np.arange(0, t[-1], 1 / f_s)
        sig_ex_interp = np.interp(t_interp, t, s)

        sig_out = np.int16(sig_ex_interp)
        # print(len(t_interp), len(sig_out), t_total)
        return t_interp, sig_out, f'{int(t_total * 1e6)} us'

    def evaluate_output(self, t_orig, t_arr, in_data, out_data, f_s, repetition):
        self.results.append((t_orig, t_arr, in_data, out_data, f_s))

    def make_plot(self):

        f_ampl = self.parameters['Amplitude'].value()
        self.axes = self.fig.subplot_mosaic('AA\nBB\nCC')
        axA = self.axes['A']
        axB = self.axes['B']
        axC = self.axes['C']

        bode_f = []
        bode_val = []
        bode_phase = []

        for i, (t_orig, t_arr, in_data, out_data, f_s) in enumerate(self.results):

            current_f = self.frequencies[i]

            first_period_t = 1 / current_f

            idx_cut = (np.abs(t_orig - first_period_t)).argmin()

            in_data_cut = in_data[idx_cut:]
            out_data_cut = out_data[idx_cut:]
            t_arr_cut = t_arr[idx_cut:]
            t_orig_cut = t_orig[idx_cut:]

            calc_phase = True

            in_diff = np.diff(in_data_cut)
            in_neg_diff = np.where(in_diff < 0, 1, 0)
            in_neg_diff_diff = np.diff(in_neg_diff)
            bin_in_pos_edge = np.where(in_neg_diff_diff > 0, 1, 0)
            in_idx_first_pos_edge = np.where(bin_in_pos_edge == 1)[0]

            if len(in_idx_first_pos_edge) > 0:
                in_idx_first_pos_edge = in_idx_first_pos_edge[0]
            else:
                calc_phase = False

            out_diff = np.diff(out_data_cut)
            out_neg_diff = np.where(out_diff < 0, 1, 0)
            out_neg_diff_diff = np.diff(out_neg_diff)
            bin_out_pos_edge = np.where(out_neg_diff_diff > 0, 1, 0)
            out_idx_first_pos_edge = np.where(bin_out_pos_edge == 1)[0]

            if calc_phase and len(out_idx_first_pos_edge) > 0:
                out_idx_first_pos_edge = out_idx_first_pos_edge[0]
            else:
                calc_phase = False

            if calc_phase:
                print(in_idx_first_pos_edge, out_idx_first_pos_edge)
                t_in_first_pos_edge = t_orig_cut[in_idx_first_pos_edge]
                t_out_first_pos_edge = t_orig_cut[out_idx_first_pos_edge]
                delta_t = t_in_first_pos_edge - t_out_first_pos_edge
                print(delta_t)

                phase = delta_t * 2 * np.pi / first_period_t
                bode_phase.append(phase)
            else:
                bode_phase.append(np.nan)

            max_amplitude_in = np.max(in_data_cut)
            max_amplitude_out = np.max(out_data_cut)

            val = 10 * np.log10(max_amplitude_out ** 2 / max_amplitude_in ** 2)

            bode_f.append(current_f)

            bode_val.append(val)

            if i == 1:
                axA.plot(t_orig_cut, in_data_cut, label='input')
                axA.plot(t_arr_cut, out_data_cut, label='output')
                axA.set_title(f'Time signal at {current_f:.2f} Hz')

                axA.plot(t_orig_cut[:-2], bin_in_pos_edge * f_ampl)
                axA.plot(t_arr_cut[:-2], bin_out_pos_edge * f_ampl)

        axB.set_xscale('log')
        axB.plot(bode_f, bode_val)

        axB.set_ylabel(r'$|\frac{A_{out}}{A_{in}}|_{dB}$')
        axB.set_title('Magnitude')

        phase_n = np.rad2deg(np.array(bode_phase))
        phase_n = np.where(phase_n < -360, phase_n + 360, phase_n)
        phase_n = np.where(phase_n > 360, phase_n - 360, phase_n)
        axC.plot(bode_f, np.rad2deg(np.array(bode_phase)))
        axC.plot(bode_f, phase_n)

        axC.set_xscale('log')
        axC.sharex(axB)
        axC.set_ylim([-370, 370])
        axC.set_xlabel('frequency [Hz]')
        axC.set_ylabel('phase [deg]')
        axC.set_title('Phase')

        self.fig.tight_layout()
