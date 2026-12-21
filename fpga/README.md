# FPGA (ZedBoard, Zynq-7000 XC7Z020)

Digital side of the neuron (phase 3): weight registers, pulse-width synapse drivers, spike counter, learning-rule state machine, and UART/ARM logging.

| Folder | Contents |
|---|---|
| `rtl/` | Verilog sources |
| `tb/` | Testbenches (checked against the Python model) |
| `constraints/` | `.xdc` pin constraints (Pmod JA–JD, bank 13 at 3.3 V) |
| `sw/` | Bare-metal C for the ARM cores (logging, weight readout) |
| `vivado/` | Tcl script that recreates the Vivado project (`build.tcl`); the generated project itself is not committed |

To rebuild: open Vivado, `cd` to `fpga/vivado`, then `source build.tcl`.
