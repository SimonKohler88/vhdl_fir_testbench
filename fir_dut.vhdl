library IEEE;
use IEEE.std_logic_1164.all;
use IEEE.numeric_std.all;

entity my_fir is
port (
    clk : in std_logic;
    rst :in std_logic;

    ADC_valid: in std_logic;
    ADC_val: in std_logic_vector(11 downto 0);
    ADC_err: in std_logic_vector(1 downto 0);

    SPI_valid: out std_logic;
    SPI_val: out std_logic_vector(25 downto 0);
    SPI_err: out std_logic_vector(1 downto 0);

    dbg_out: out std_logic_vector(31 downto 0)
); end entity;

architecture my_arch of my_fir is

    constant FILTER_TAPS : integer := 60;
    -- constant FILTER_TAPS : integer := 48;
    constant INPUT_WIDTH : integer range 8 to 32 := 12;
    constant COEFF_WIDTH : integer range 8 to 32 := 16;
    constant OUTPUT_WIDTH : integer range 8 to 32 := 12; -- This should be < (Input+Coeff width-1)
    -- constant WAITING_TIME : integer := 10;
    constant ADDR_WIDTH : integer range 8 to 32 := 8;


    type input_registers is array(0 to FILTER_TAPS-1) of signed(INPUT_WIDTH-1 downto 0);
    signal delay_line_s  : input_registers := (others=>(others=>'0'));

    type coefficients is array (0 to FILTER_TAPS-1) of signed( COEFF_WIDTH-1 downto 0);
    signal coeff_s: coefficients :=(
    -- 500Hz Blackman LPF
    x"0000", x"0001", x"0005", x"000C",
    x"0016", x"0025", x"0037", x"004E",
    x"0069", x"008B", x"00B2", x"00E0",
    x"0114", x"014E", x"018E", x"01D3",
    x"021D", x"026A", x"02BA", x"030B",
    x"035B", x"03AA", x"03F5", x"043B",
    x"047B", x"04B2", x"04E0", x"0504",
    x"051C", x"0528", x"0528", x"051C",
    x"0504", x"04E0", x"04B2", x"047B",
    x"043B", x"03F5", x"03AA", x"035B",
    x"030B", x"02BA", x"026A", x"021D",
    x"01D3", x"018E", x"014E", x"0114",
    x"00E0", x"00B2", x"008B", x"0069",
    x"004E", x"0037", x"0025", x"0016",
    x"000C", x"0005", x"0001", x"0000");

    --     x"0FFF", x"0FFF", x"0FFF", x"0FFF",
    -- x"00FF", x"000F");
    signal fsclk_q : std_logic := '0';
    signal fsclk : std_logic := '0';

    type state_machine is (idle_st, active_st);
    signal state : state_machine := idle_st;

    signal counter : integer range 0 to FILTER_TAPS-1 := FILTER_TAPS-1;

    signal output       : signed(INPUT_WIDTH+COEFF_WIDTH-1 downto 0) := (others=>'0');
    signal accumulator  : signed(INPUT_WIDTH+COEFF_WIDTH-1 downto 0) := (others=>'0');

    signal data_o : std_logic_vector(11 downto 0);
    signal data_i : std_logic_vector(11 downto 0);

    signal valid_out: std_logic;

begin
    SPI_val <= "00000000000000" & data_o;
    fsclk <= ADC_valid;
    SPI_err <= ADC_err;

    data_i <= ADC_val;
    -- data_o <= std_logic_vector(output(INPUT_WIDTH+COEFF_WIDTH-2 downto INPUT_WIDTH+COEFF_WIDTH-OUTPUT_WIDTH-1));

    SPI_valid <= valid_out;
    process(clk)
    variable sum_v : signed(INPUT_WIDTH+COEFF_WIDTH-1 downto 0) := (others=>'0');
    begin

    if rising_edge(clk) then
        fsclk_q <= fsclk;

        case state is
        when idle_st =>
            if fsclk = '1' and fsclk_q = '0' then
                state <= active_st;
            end if;

        when active_st =>
            -- Counter
            if counter > 0 then
                counter <= counter - 1;
            else
                counter <= FILTER_TAPS-1;
                state <= idle_st;
            end if;

            -- Delay line shifting
            if counter > 0 then
                delay_line_s(counter) <= delay_line_s(counter-1);
            else
                delay_line_s(counter) <= signed(data_i);
            end if;

            -- MAC operations
            if counter > 0 then
                sum_v := delay_line_s(counter)*coeff_s(counter);
                accumulator <= accumulator + sum_v;
            else
                accumulator <= (others=>'0');
                sum_v := delay_line_s(counter)*coeff_s(counter);
                output <= accumulator + sum_v;
            end if;


        end case;
        if counter=0 and state=active_st then
            valid_out <= '1';
            data_o <= std_logic_vector(signed(output(INPUT_WIDTH+COEFF_WIDTH-2 downto INPUT_WIDTH+COEFF_WIDTH-OUTPUT_WIDTH-1)));
        else
            valid_out <= '0';
            data_o <= (others=>'0');
        end if;
    end if;

    end process;

	dbg_out <= (others=>'0');

end architecture my_arch;
