#!/usr/bin/python3
# -*- coding: utf-8 -*-
import tkinter as tk
import re


from PyQt5.QtWidgets import QWidget, QVBoxLayout, QListWidget, QGroupBox, QStackedWidget, QPushButton, QHBoxLayout, \
    QLabel, QLineEdit, QSpinBox


def resolve_multiplicator(charac):
    fac = 0
    match charac:
        case 'k' | 'K':
            fac = 1E3
        case 'M':
            fac = 1E6
        case 'm':
            fac = 1E-3
    if fac == 0:
        raise ValueError(f'invalid Factor: {charac}')
    return fac


class ParameterContainer(dict):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.widget = QWidget()
        self.lay = QVBoxLayout()
        self.widget.setLayout(self.lay)

    def add_parameter(self, param_instance):
        self[param_instance.name] = param_instance
        self.lay.addLayout(param_instance.lay)

    def make_gui(self, root):
        pass

    def destroy_gui(self):
        pass


class BaseParameter:
    def __init__(self):
        pass

    def validate(self):
        raise NotImplementedError()

    def value(self):
        raise NotImplementedError()



class IntParameter(BaseParameter):
    def __init__(self, name, minimum=None, maximum=None, initial=1):
        super().__init__()
        self.name = name
        self.__nameLabel = None
        self.__minimum = minimum
        self.__maximum = maximum
        self.__value = int(initial)

        self.lay = QHBoxLayout()
        self.name_lbl = QLabel(name)
        self.entry_w = QSpinBox()

        if self.__minimum is not None:
            self.entry_w.setMinimum(self.__minimum)
        else:
            self.entry_w.setMinimum(-1000000)

        if self.__maximum is not None:
            self.entry_w.setMaximum(self.__maximum)
        else:
            self.entry_w.setMaximum(1000000)
        self.entry_w.setValue(initial)

        self.lay.addWidget(self.name_lbl)
        self.lay.addWidget(self.entry_w)


    def validate(self):
        try:
            self.__value = int(self.entry_w.value())
        except ValueError:
            print(f'Could not cast to int: {self.entry_w.value()}')
            return False
        return True

    def value(self):
        return int(self.__value)



class FrequencyParameter(BaseParameter):
    def __init__(self, name, minimum=1, maximum=None, initial='12k'):
        super().__init__()
        self.name = name

        self.__minimum = minimum
        self.__maximum = maximum
        self.__value = 1

        self.lay = QHBoxLayout()
        self.name_lbl = QLabel(name)
        self.entry_w = QLineEdit()
        self.entry_w.setText(initial)
        # self.entry_w.textEdited.connect(self._edited)
        # self.entry_w..connect(self._edit_finished)

        self.lay.addWidget(self.name_lbl)
        self.lay.addWidget(self.entry_w)

    # def _edited(self):
    #     ok = self.validate()
    #     if not ok:
    #         self.entry_w.set

    def value(self):
        return self.__value

    def __resolve_groups(re, match_object):

        grp = match_object.groups()
        if grp[0] == '':
            raise ValueError(f'regex mismatch: {grp}')

        if grp[1] == '' and grp[2] == '' and grp[3] == '':
            # case  45000
            return int(grp[0])
        elif grp[1] != '' and grp[2] == '' and grp[3] == '':
            # case 45k
            fac_str = grp[1]
            fac = resolve_multiplicator(fac_str)
            num = int(grp[0])
            return int(num * fac)
        elif grp[1] != '' and grp[2] != '' and grp[3] == '':
            # case 45k6 or 75.3
            if grp[1] == '.':  # case 75.3
                return float(grp[0] + grp[1] + grp[2])
            else:  # case 45k6
                fac_str = grp[1]
                fac = resolve_multiplicator(fac_str)
                num_str = grp[0] + '.' + grp[2]
                fl = float(num_str)
                return int(fl * fac)
        elif grp[1] != '' and grp[2] != '' and grp[3] != '':
            fac_str = grp[3]
            fac = resolve_multiplicator(fac_str)
            num_str = grp[0] + '.' + grp[2]
            fl = float(num_str)
            return int(fl * fac)
        else:
            raise ValueError(f'regex mismatch: {grp}')

    def validate(self):
        txt = self.entry_w.text()
        m = re.search(r'(\d*)([kMK.]?)(\d*)([kKM]?)', txt.strip())
        try:
            frequency = self.__resolve_groups(m)
            if frequency < self.__minimum:
                print(f'freq too low. minimum: {self.__minimum}, given: {frequency}')
                return False
            if self.__maximum is not None:
                if frequency > self.__maximum:
                    print(f'freq too high. maximum: {self.__maximum}, given: {frequency}')
                    return False

            self.__value = frequency
            return True

        except ValueError as e:
            print('No good regex', e)
            return False
