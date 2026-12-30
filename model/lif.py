"""Leaky integrate-and-fire (LIF) neuron, using the part values from the schematic."""
import numpy as np
import matplotlib.pyplot as plt

# ---------- Part values ----------
R_IN = 100e3      # Rin1..3: turn a 3.3 V input into 33 uA
R_LEAK = 100e3    # Rleak: drains the membrane
C_F = 100e-9      # Cf: stores the membrane voltage
V_FPGA = 3.3      # an FPGA pin when it is high
V_REF = 2.0       # comparator reference, from the R4/R5 divider
V_SAT = 5.0       # comparator output is -5 V (waiting) or +5 V (firing)
R3, R7 = 10e3, 1e6   # hysteresis resistors
T_REF = 0.6e-3    # refractory time: how long the reset switch stays closed

# ---------- Values that follow from the parts ----------
TAU = R_LEAK * C_F                          # 10 ms
a = R3 / (R3 + R7)                          # share of the output that reaches pin 2
V_FIRE = (V_REF + a * V_SAT) / (1 - a)      # 2.07 V
I_ONE_INPUT = V_FPGA / R_IN                 # 33 uA


def simulate(current, dt=10e-6):
    """Run the neuron. current = array of input current (A), one value per time step.
    Returns the membrane voltage at each step and the list of spike times (s)."""
    v = 0.0
    hold = 0                                # steps left in the refractory time
    v_trace = np.zeros(len(current))
    spikes = []
    for k in range(len(current)):
        if hold > 0:                        # CD4066 closed: Cf is shorted
            v = 0.0
            hold -= 1
        else:
            v += dt * (current[k] / C_F - v / TAU)   # U1A: integrate and leak
            if v >= V_FIRE:                 # LM311: threshold reached
                spikes.append((k + 1) * dt)
                v = 0.0
                hold = round(T_REF / dt)
        v_trace[k] = v
    return v_trace, spikes


def firing_rate_theory(current):
    """Exact firing rate (Hz) for a constant current."""
    v_inf = current * R_LEAK
    if v_inf <= V_FIRE:
        return 0.0                          # the leak wins, so it never fires
    return 1 / (T_REF + TAU * np.log(v_inf / (v_inf - V_FIRE)))


if __name__ == "__main__":
    dt = 10e-6

    # Test 1: one input held high for 50 ms
    t = np.arange(0, 0.05, dt)
    v, spikes = simulate(np.full(len(t), I_ONE_INPUT), dt)
    print(f"Fires at {V_FIRE:.2f} V, tau = {TAU * 1e3:.0f} ms")
    print(f"Time between spikes: {(spikes[1] - spikes[0]) * 1e3:.2f} ms")

    # Test 2: firing rate for many constant currents
    currents = np.linspace(0, 3 * I_ONE_INPUT, 34)
    rates = []
    for i in currents:
        _, s = simulate(np.full(int(0.5 / dt), i), dt)
        rates.append(1 / np.mean(np.diff(s)) if len(s) > 1 else 0.0)
    fine = np.linspace(0, 3 * I_ONE_INPUT, 1000)
    theory = [firing_rate_theory(i) for i in fine]
    print(f"Smallest current that fires: {V_FIRE / R_LEAK * 1e6:.1f} uA")
    for n in (1, 2, 3):
        print(f"{n} input(s) high: {firing_rate_theory(n * I_ONE_INPUT):.0f} Hz")

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 7))
    ax1.plot(t * 1e3, v, color="#2a78d6", lw=2)
    ax1.axhline(V_FIRE, color="#898781", ls="--", lw=1)
    ax1.text(0.3, V_FIRE + 0.06, f"fires at {V_FIRE:.2f} V", color="#52514e")
    ax1.set(title="One input held high", xlabel="time (ms)", ylabel="Vmem (V)", ylim=(0, 2.5))
    ax2.plot(fine * 1e6, theory, color="#898781", lw=2, label="formula")
    ax2.plot(currents * 1e6, rates, "o", color="#2a78d6", ms=5, label="simulation")
    ax2.set(title="Firing rate against input current", xlabel="input current (µA)",
            ylabel="firing rate (Hz)")
    ax2.legend(frameon=False)
    for ax in (ax1, ax2):
        ax.grid(alpha=0.25)
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("lif_results.png", dpi=150)
    plt.show()
