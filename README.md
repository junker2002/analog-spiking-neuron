# Analog Spiking Neuron with FPGA On-Chip Learning

An analog **leaky integrate-and-fire (LIF) neuron** built from discrete parts on a breadboard, with synaptic weights and a learning rule running on a **ZedBoard (Zynq-7000)** FPGA. The neuron is trained on the hardware to tell apart two groups of 2x2 input patterns. A Python model and an LTspice simulation set the reference, and every gap between model, simulation and measurement is explained.

> **Status:** 🚧 In progress (started December 2026, planned to finish end of February 2027)

## Why this project

- **Analog design in practice:** op-amp integrators and summing amplifiers, comparators with hysteresis, analog switches, RC time constants, and the non-idealities that come with them (offset, leakage, charge injection, noise, mismatch).
- **Neuromorphic computing:** spiking neurons, synaptic weights and learning rules implemented in real hardware rather than software.
- **Mixed-signal interfacing:** an FPGA driving and reading an analog circuit.

## System overview

```
            ZedBoard (Zynq-7000)                        Breadboard
 ┌──────────────────────────────────────┐      ┌───────────────────────────────┐
 │ weight registers                     │      │                               │
 │   │                                  │ PWM  │  summing     comparator       │
 │   ▼                                  │─────▶│  integrator ─▶ w/ hysteresis ─┼──┐
 │ pulse-width synapse drivers ─────────┼─────▶│  (leak R‖C)        │          │  │
 │                                      │      │       ▲            ▼          │  │
 │ learning-rule FSM ◀── spike counter ◀┼──────┼───────┼──── CD4066 reset ◀───┼──┘
 │   │                                  │ spike│       └────────────┘          │
 │   ▼                                  │      └───────────────────────────────┘
 │ ARM / UART logging ──▶ PC            │
 └──────────────────────────────────────┘
```

1. Each input pattern is encoded as pulses whose width is set by a stored weight.
2. The analog integrator sums the pulses while a leak resistor drains the membrane voltage.
3. When the membrane crosses threshold, the comparator fires a spike and a CD4066 switch resets the capacitor.
4. The FPGA counts spikes, compares the output with the target class and updates the weights (perceptron rule; STDP as an extension).

## Repository layout

| Folder | Contents |
|---|---|
| [`model/`](model/) | Python behavioural model of the LIF neuron and learning rule |
| [`ltspice/`](ltspice/) | LTspice schematics and simulations of the neuron circuit |
| [`fpga/`](fpga/) | Verilog RTL, testbenches, constraints and Vivado build script for the ZedBoard |
| [`hardware/`](hardware/) | Breadboard schematic, parts list and photos |
| [`measurements/`](measurements/) | Raw bench data and plots |
| [`sky130/`](sky130/) | Optional transistor-level neuron in the SkyWater SKY130 process |
| [`docs/`](docs/) | Design notes, report and figures |

## Project phases

| # | Phase | Dates | Deliverable | Gate |
|---|---|---|---|---|
| 1 | Model the neuron | Dec 28 – Jan 6 | Python model and plots | The model learns the task |
| 2 | Design the circuit | Jan 4 – Jan 13 | LTspice schematic, waveforms | Simulation matches the model |
| 3 | FPGA side | Jan 4 – Jan 24 | Vivado project, testbench | Simulated neuron learns through the FPGA logic |
| 4 | Build the circuit | Jan 14 – Jan 24 | Working breadboard, photos | The neuron fires on the bench |
| 5 | Measure and train | Jan 25 – Feb 7 | Measurement data and plots | The neuron learns on hardware |
| 6 | Stretch: SKY130 neuron | Feb 1 – Feb 21 | Schematic, simulations, layout | Optional |
| 7 | Write up | Feb 15 – Feb 28 | Report, demo video | Project done |

Progress:

- [x] Phase 1: Python model ([results](model/README.md))
- [ ] Phase 2: LTspice design
- [ ] Phase 3: FPGA logic
- [ ] Phase 4: Breadboard build
- [ ] Phase 5: Measurement and on-hardware training
- [ ] Phase 6: SKY130 neuron (stretch)
- [ ] Phase 7: Report and demo

## Success criteria

- Measured firing rate matches the Python model within about 20% across the input range.
- On hardware, the neuron separates two groups of 2x2 patterns with no errors on the training set.
- Every difference between model, simulation and measurement is explained in the report.

## Tools and hardware

- **Board:** Avnet/Digilent ZedBoard (Zynq-7000 XC7Z020)
- **Circuit:** lab-stock op-amps, comparator, CD4066 analog switch, resistors and capacitors on a breadboard
- **Software (all free):** Python (NumPy, SciPy, Matplotlib), LTspice, AMD Vivado ML Standard, and for the stretch goal xschem, ngspice and Magic/KLayout with the SKY130 PDK

## Getting started

```bash
git clone https://github.com/junker2002/analog-spiking-neuron.git
cd analog-spiking-neuron
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## References

- G. Indiveri et al., "Neuromorphic silicon neuron circuits," *Frontiers in Neuroscience*, 2011. [link](https://www.frontiersin.org/articles/10.3389/fnins.2011.00073/full)
- W. Gerstner, W. Kistler, R. Naud, L. Paninski, *Neuronal Dynamics*, Cambridge University Press, 2014. [free online](https://neuronaldynamics.epfl.ch/)

## License

[MIT](LICENSE)
