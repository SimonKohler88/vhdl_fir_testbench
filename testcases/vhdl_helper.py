#!/usr/bin/python3
# -*- coding: utf-8 -*-

import re
import numpy as np

TAB = '    '

class VhdlIO:
    def __init__(self, name, direction, typ):
        self.name = name.strip()
        self.direction = direction
        self.typ = typ
        self.width = 1
        if 'vector' in typ:
            txt = self.typ[self.typ.find('(') + 1: self.typ.find('downto')]
            self.width = int(txt) + 1

    def __str__(self):
        return f'{self.name} {self.direction} {self.typ}'

    def __repr__(self):
        return f'({id(self)} {self.name} {self.direction} {self.typ})'

    def as_defined(self):
        return f'{self.name} : {self.direction} {self.typ}'

    def as_internal_signal_definition(self):
        return f'signal {self.name}_i : {self.typ};\n'

    def as_internal_name(self):
        return f'{self.name}_i'


class VhdlEntity:
    def __init__(self, filename):
        self.name = None
        self.__io = {}
        self.__gen = {}
        self.__archs = []
        self.__file = filename
        self.__parse_entity(filename)

    @property
    def io(self):
        return self.__io

    @property
    def gen(self):
        return self.__gen

    @property
    def archs(self):
        return self.__archs

    def __parse_entity(self, filename):
        with open(filename, 'r') as f:
            txt = f.read()
        txt = txt.lower()

        # find whole entity
        res = re.findall(r'(?<=entity)(.*)(?=end entity)', txt, re.DOTALL)
        if len(res) == 0:
            raise IndexError('No entity found')
        ent_raw = res[0]

        if 'generic' in ent_raw:
            # TODO: parse generics
            pass

        # get all input/output lines
        port_pattern = r'([a-z_0-9]+(?:(?:\b[\s\t]*:[\s\t]*in\b)|(?:\b[\s\t]*:[\s\t]*out\b))[\s\t].+(?::=|;| |\n|-))'
        ports = re.findall(port_pattern, ent_raw)
        # print(ports)
        for port in ports:
            # find name, direction and type
            pattern = r'[\s\t]*([a-z_]+)[\s\t]*:[\s\t]*((?:\bin\b)|(?:\bout\b))[\s\t]*([a-z_()0-9 ]+)'
            ports = re.findall(pattern, port)

            if len(ports[0]) != 3:
                raise IndexError(f'Invalid number of args found: {port}')

            nm = ports[0][0]
            direction = ports[0][1]
            typ = ports[0][2]
            self.__io[nm] = VhdlIO(nm, direction, typ)

        arches = re.findall(r'architecture[\s]+([a-z_0-9]+)[\s]+of', txt)
        self.__archs = arches

        nm = re.findall(r'entity[\s]+([a-z_0-9]+)[\s]+is', txt)
        self.name = nm[0]

    def as_component(self):
        s = f'component {self.name} is port (\n'
        for k, v in self.__io.items():
            s += TAB + f'{v.as_defined()};\n'
        s = s[:-2]
        s += '\n);\nend component;\n'
        return s

    def as_instance(self, inst_name):
        s = f'{inst_name} : {self.name}\nport map(\n'
        for k, v in self.__io.items():
            s += TAB + f'{v.name} => {v.as_internal_name()},\n'
        s = s[:-2]
        s += '\n);'
        return s

    def all_signal_definitions(self):
        s = ''
        for k, v in self.__io.items():
            s += v.as_internal_signal_definition()
        return s


class VhdlOscillator:
    def __init__(self, data_array, vector_bit_width, vector_name, trigger_name, trigger_wait_time):
        self.data_array = data_array
        self.vector_bit_width = vector_bit_width
        self.vector_name = vector_name
        self.trigger_name = trigger_name
        self.trigger_wait_time = trigger_wait_time

    def make_signal_definition(self):
        s = f'constant SIGNAL_LENGTH: integer:= {len(self.data_array) - 1};\n'
        s += f'type sig_t is array (0 to {len(self.data_array) - 1}) '
        s += f'of std_logic_vector({self.vector_bit_width - 1} downto 0);\n'
        s += f'signal sig: sig_t := (\n'

        row_width = 8
        bin_rep = np.vectorize(np.binary_repr)(self.data_array, self.vector_bit_width)

        for i, each in enumerate(self.data_array):
            s += f'"{bin_rep[i]}",'

            if i != 0 and (i + 1) % row_width == 0:
                s += '\n'

        if s.endswith('\n'):
            s = s[:-2]
        else:
            s = s[:-1]

        s += f'\n);\n\n'
        return s

    def make_process(self, fs_clock):
        s = 'sig_stim_p: process is\n variable cnt: integer:=0;\nbegin\n'
        s += TAB + f"{self.vector_name} <= (others=>'0');\n"
        s += TAB + f"{self.trigger_name} <= '0';\n"
        s += 'while enable loop\n'
        s += TAB + f'wait until rising_edge({fs_clock});\n'
        s += TAB + f'{self.vector_name} <= sig(cnt);\n'
        s += TAB + f"{self.trigger_name} <= '1';\n"
        s += TAB + f'wait for {self.trigger_wait_time};\n'
        s += TAB + f"{self.trigger_name} <= '0';\n\n"
        s += TAB + "if cnt = SIGNAL_LENGTH then\n"
        s += TAB + TAB + f'cnt := 0;\n'
        s += TAB + f'else\n'
        s += TAB + TAB + f'cnt := cnt + 1;\n'
        s += TAB + f'end if;\n'
        s += 'end loop;\n'
        s += 'end process;\n'
        return s


def generate_testbench(file, sim_time, sig, outfile, fs):
    entity = VhdlEntity(file)
    tb_name = f'{entity.name}_tb_test'

    # data_array, vector_bit_width, clock, vector_name, trigger_name, trigger_wait_time
    sig_inst = VhdlOscillator(sig, 12, 'ADC_val_i',
                              trigger_name='ADC_valid_i', trigger_wait_time='10 ns')

    # write testbench
    tb_s = '-- Autogenerated\n\nlibrary IEEE;\nuse IEEE.std_logic_1164.all;\nuse IEEE.numeric_std.all;\n\n'
    tb_s += 'library std;\nuse std.textio.all;\n\n'

    # entity name
    tb_s += f'entity {tb_name} is\nend entity;\n\n'

    # architecture
    tb_s += f'architecture tb_arch of {tb_name} is\n\n'

    # component
    tb_s += entity.as_component()

    # component signals
    tb_s += entity.all_signal_definitions()

    # clock stuff
    t_fs = 1 / fs * 1e6
    fs_clock = f'clk_fs_i'
    tb_s += 'constant c_cycle_time : time := 10 ns;\n'
    tb_s += f'constant c_cycle_time_fs : time := {round(t_fs, 0)} us;\nsignal {fs_clock} : std_logic;\n'
    tb_s += 'signal enable: boolean:=true;\n\n'

    # output file
    tb_s += f'file output_file : text open write_mode is "./{outfile}";\n\n'

    # oscillator signals

    tb_s += sig_inst.make_signal_definition()

    tb_s += 'begin\n\n'

    # dut instance
    tb_s += entity.as_instance('dut')

    # clocks
    tb_s += f"""
-- 100MHz
p_system_clk : process
begin
    while enable loop
        clk_i <= '0';
        wait for c_cycle_time/2;
        clk_i <= '1';
        wait for c_cycle_time/2;
    end loop;
    wait;  -- don't do it again
end process;

-- sampling frequency
p_system_clk_fs : process
begin
    while enable loop
        {fs_clock} <= '0';
        wait for c_cycle_time_fs/2;
        {fs_clock} <= '1';
        wait for c_cycle_time_fs/2;
    end loop;
    wait;  -- don't do it again
end process;

"""
    # store stream
    tb_s += """
p_store_stream: process(all)
    variable v_output_line : line;
begin
    if rising_edge(clk_i) then
        if SPI_valid_i = '1'then
            write(v_output_line, to_hstring(SPI_val_i));
            writeline(output_file, v_output_line);
        end if;
    end if;
end process p_store_stream;


"""

    # oscillator process

    tb_s += sig_inst.make_process(fs_clock)

    # main stim proc

    tb_s += f"""
stim_main_proc: process
begin
    enable <= true;
    rst_i <= '0';
    wait for 15 ns;
    rst_i <= '1';
    wait for {sim_time};
    enable <= false;
    wait;
end process;
"""

    tb_s += 'end architecture;'

    f_out_name = f'{tb_name}.vhdl'
    with open(f_out_name, 'w') as f:
        f.write(tb_s)
    return f_out_name

