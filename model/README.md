# Python model

Behavioural model of the leaky integrate-and-fire (LIF) neuron and its learning rule (phase 1), using the part values from the circuit schematic.

| File | What it does |
|---|---|
| `lif.py` | One neuron: integrate, leak, fire at 2.07 V, reset. Compares the firing rate with the exact formula |
| `patterns.py` | Turns 2x2 images into input pulses. The weight of a pixel sets its pulse width |
| `train.py` | Learns the weights with the perceptron rule |

Run any of them from this folder, for example `python train.py`. Each one shows its plots and saves them as a PNG.

## The task

Fire when the whole left column of a 2x2 image is on, and stay quiet when the whole right column is on. There are six images, some with one extra pixel lit. A "fire" image needs at least 5 spikes in 100 ms, and a "quiet" image needs none.

## Result

Starting from equal weights of 0.5, the neuron gets all six images right by round 4. The left weights end at 0.4 and the right weights at 0.

![Learning results](train_results.png)

## Assumptions to check in LTspice

- The refractory time is set to 0.6 ms. The real reset may be shorter.
- The model has four 100k inputs, one per pixel.
- Parts are ideal: no offset, noise, mismatch or switch resistance.
