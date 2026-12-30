"""Turn 2x2 images into input pulses for the neuron.

Pixel order in every list: [top left, top right, bottom left, bottom right].
A pixel is 1 (on) or 0 (off). Each pixel drives one input resistor.
"""
import numpy as np
import matplotlib.pyplot as plt
from lif import simulate, I_ONE_INPUT, V_FIRE

DT = 10e-6          # simulation time step (s)
T_PERIOD = 1e-3     # one pulse per pixel every 1 ms
T_SHOW = 100e-3     # each image is shown for 100 ms

# ---------- The task: is the LEFT column fully on? ----------
FIRE_GROUP = {                       # the neuron should fire
    "left": [1, 0, 1, 0],
    "left + top right": [1, 1, 1, 0],
    "left + bottom right": [1, 0, 1, 1],
}
QUIET_GROUP = {                      # the neuron should stay quiet
    "right": [0, 1, 0, 1],
    "right + top left": [1, 1, 0, 1],
    "right + bottom left": [0, 1, 1, 1],
}


def pixel_pulses(pattern, weights, duration=T_SHOW):
    """On/off signal of the 4 FPGA pins: one row per pixel, one column per time step.
    A weight from 0 to 1 sets the pulse width: 0.3 means high for 0.3 ms of every 1 ms."""
    steps_per_period = round(T_PERIOD / DT)
    position = np.arange(round(duration / DT)) % steps_per_period
    pulses = np.zeros((4, len(position)))
    for i in range(4):
        width = round(weights[i] * steps_per_period)
        pulses[i] = pattern[i] * (position < width)
    return pulses


def show_image(pattern, weights):
    """Show one image to the neuron. Returns the membrane voltage and the spike times."""
    pulses = pixel_pulses(pattern, weights)
    current = I_ONE_INPUT * pulses.sum(axis=0)      # the 4 currents add at pin 2 of U1A
    return simulate(current, DT)


if __name__ == "__main__":
    images = {**FIRE_GROUP, **QUIET_GROUP}
    equal = [0.5, 0.5, 0.5, 0.5]        # no learning yet: every pixel counts the same
    by_hand = [0.5, 0.0, 0.5, 0.0]      # chosen by hand: only the left column counts

    counts = {}
    print(f"{'image':22}{'should':>8}{'equal':>8}{'by hand':>9}")
    for name, pattern in images.items():
        counts[name] = [len(show_image(pattern, w)[1]) for w in (equal, by_hand)]
        should = "fire" if name in FIRE_GROUP else "quiet"
        print(f"{name:22}{should:>8}{counts[name][0]:>8}{counts[name][1]:>9}")

    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(9, 10))

    # Plot 1: the four pins for one image, with four different weights
    pulses = pixel_pulses([1, 1, 1, 1], [0.2, 0.4, 0.6, 0.8], 5e-3)
    t = np.arange(pulses.shape[1]) * DT * 1e3
    for i in range(4):
        ax1.fill_between(t, 3 - i, 3 - i + 0.7 * pulses[i], step="post", color="#2a78d6")
    ax1.set_yticks([3.35, 2.35, 1.35, 0.35],
                   ["weight 0.2", "weight 0.4", "weight 0.6", "weight 0.8"])
    ax1.set(title="A bigger weight makes a wider pulse", xlabel="time (ms)")

    # Plot 2: the membrane for one image of each group, with the weights chosen by hand
    for name, color in (("left", "#2a78d6"), ("right + top left", "#eb6834")):
        v, _ = show_image(images[name], by_hand)
        ax2.plot(np.arange(len(v)) * DT * 1e3, v, color=color, lw=1.5, label=name)
    ax2.axhline(V_FIRE, color="#898781", ls="--", lw=1)
    ax2.set(title="Membrane voltage with the weights chosen by hand", xlabel="time (ms)",
            ylabel="Vmem (V)", ylim=(0, 2.9))
    ax2.legend(frameon=False, loc="upper right", ncols=2)

    # Plot 3: spikes for every image
    x = np.arange(len(images))
    c = np.array(list(counts.values()))
    ax3.bar(x - 0.2, c[:, 0], 0.38, color="#c3c2b7", label="equal weights")
    ax3.bar(x + 0.2, c[:, 1], 0.38, color="#2a78d6", label="weights chosen by hand")
    ax3.axvline(2.5, ymax=0.75, color="#898781", ls="--", lw=1)
    ax3.set_xticks(x, [n.replace(" + ", "\n+ ") for n in images])
    top = c.max() * 1.45
    ax3.text(1, top * 0.93, "should fire", ha="center", color="#52514e")
    ax3.text(4, top * 0.93, "should stay quiet", ha="center", color="#52514e")
    ax3.set(title="Spikes in 100 ms for each image", ylabel="spikes", ylim=(0, top))
    ax3.legend(frameon=False, loc="upper center", ncols=2, bbox_to_anchor=(0.5, 0.9))

    for ax in (ax1, ax2, ax3):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("patterns_results.png", dpi=150)
    plt.show()
