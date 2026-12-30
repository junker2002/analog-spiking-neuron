"""The neuron learns its own weights with the perceptron rule."""
import numpy as np
import matplotlib.pyplot as plt
from patterns import FIRE_GROUP, QUIET_GROUP, show_image

LEARNING_RATE = 0.1      # how much a weight changes after a mistake
MIN_SPIKES = 5           # a "fire" image needs at least this many spikes in 100 ms
MAX_ROUNDS = 50          # stop here even if it hasn't learned

IMAGES = {**FIRE_GROUP, **QUIET_GROUP}
PIXELS = ["top left", "top right", "bottom left", "bottom right"]


def train(weights):
    """Show all the images again and again, fixing the weights after every mistake.
    Returns the weights and the number of mistakes for each round."""
    weights = np.array(weights, dtype=float)
    weight_log = [weights.copy()]
    mistake_log = []
    for _ in range(MAX_ROUNDS):
        mistakes = 0
        for name, pattern in IMAGES.items():
            _, spikes = show_image(pattern, weights)
            if name in FIRE_GROUP and len(spikes) < MIN_SPIKES:
                error = 1                # should have fired: open the taps longer
            elif name in QUIET_GROUP and len(spikes) > 0:
                error = -1               # should have been quiet: open them for less time
            else:
                error = 0                # correct: change nothing
            if error != 0:
                mistakes += 1
                weights += LEARNING_RATE * error * np.array(pattern)  # only the lit pixels
                weights = np.clip(weights, 0, 1)    # a pulse can't be shorter than 0 or longer than 1 ms
        weight_log.append(weights.copy())
        mistake_log.append(mistakes)
        if mistakes == 0:                # every image was right: finished
            break
    return np.array(weight_log), mistake_log


if __name__ == "__main__":
    start = [0.5, 0.5, 0.5, 0.5]
    weight_log, mistake_log = train(start)
    final = weight_log[-1]

    for r, m in enumerate(mistake_log, 1):
        print(f"round {r}: {m} mistakes, weights now {np.round(weight_log[r], 2)}")
    before = [len(show_image(p, start)[1]) for p in IMAGES.values()]
    after = [len(show_image(p, final)[1]) for p in IMAGES.values()]
    print(f"\n{'image':22}{'should':>8}{'before':>8}{'after':>8}")
    for name, b, a in zip(IMAGES, before, after):
        print(f"{name:22}{'fire' if name in FIRE_GROUP else 'quiet':>8}{b:>8}{a:>8}")

    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(9, 10))
    rounds = np.arange(1, len(mistake_log) + 1)

    ax1.plot(rounds, mistake_log, "o-", color="#2a78d6", lw=2, ms=8)
    ax1.set(title="Mistakes in each round (6 images per round)", ylabel="mistakes",
            ylim=(-0.3, 6), xticks=rounds)

    styles = [("#2a78d6", "-"), ("#eb6834", "-"), ("#2a78d6", "--"), ("#eb6834", "--")]
    for i, (color, line) in enumerate(styles):
        ax2.plot(weight_log[:, i], line, color=color, lw=2, marker="o", ms=5, label=PIXELS[i])
    ax2.set(title="The weight of each pixel", xlabel="round (0 = before learning)",
            ylabel="weight", ylim=(-0.05, 1), xticks=np.arange(len(weight_log)))
    ax2.legend(frameon=False, ncols=4, loc="upper center")

    x = np.arange(len(IMAGES))
    top = max(before + after) * 1.5
    ax3.bar(x - 0.2, before, 0.38, color="#c3c2b7", label="before learning")
    ax3.bar(x + 0.2, after, 0.38, color="#2a78d6", label="after learning")
    ax3.axvline(2.5, ymax=0.72, color="#898781", ls="--", lw=1)
    ax3.text(1, top * 0.93, "should fire", ha="center", color="#52514e")
    ax3.text(4, top * 0.93, "should stay quiet", ha="center", color="#52514e")
    ax3.set_xticks(x, [n.replace(" + ", "\n+ ") for n in IMAGES])
    ax3.set(title="Spikes in 100 ms for each image", ylabel="spikes", ylim=(0, top))
    ax3.legend(frameon=False, ncols=2, loc="upper center", bbox_to_anchor=(0.5, 0.9))

    for ax in (ax1, ax2, ax3):
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("train_results.png", dpi=150)
    plt.show()
