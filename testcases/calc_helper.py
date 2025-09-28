#!/usr/bin/python3
# -*- coding: utf-8 -*-

import numpy as np


def fft(data_in, delta_t):
    N_in = len(data_in)
    yf_in = np.fft.fftshift(np.fft.fft(data_in))
    xf_in = np.fft.fftshift(np.fft.fftfreq(N_in, delta_t))
    y_f = yf_in[N_in // 2:]
    phase = np.angle(y_f)
    yf_in_norm = 2 / N_in * np.abs(yf_in[N_in // 2:])
    return xf_in[N_in // 2:], yf_in_norm, phase

