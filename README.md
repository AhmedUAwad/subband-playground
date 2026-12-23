# Sub-band playground

Small radio networks share a hall and a few sub-bands. Neighbours on the same sub-band disturb each other. Who gets which?

**[Open the live demo](https://ahmeduawad.github.io/subband-playground/)** · drag the networks, change the sub-bands, compare the methods

[![tests](https://github.com/AhmedUAwad/subband-playground/actions/workflows/tests.yml/badge.svg)](https://github.com/AhmedUAwad/subband-playground/actions/workflows/tests.yml)

<a href="https://ahmeduawad.github.io/subband-playground/"><img src="preview.png" alt="The demo: twenty numbered circles in four colours, with dotted lines between close networks on the same sub-band" width="100%"></a>

## Compare the methods

Python 3 is enough, no packages needed:

```console
$ python subbands.py
Average worst interference, 200 layouts, 20 networks, 4 sub-bands

random         0.1779  ########################################
greedy         0.0246  ######
best response  0.0181  ####
20 restarts    0.0125  ###
```

| Method | Rule |
| --- | --- |
| Random | Every network picks a sub-band blindly |
| Greedy | Networks choose once, in order, the quietest sub-band so far |
| Best response | Networks keep moving to a quieter sub-band until none wants to |
| 20 restarts | The best of 20 best-response runs |

Add your own method in a few lines:

```python
from subbands import METHODS, compare

def round_robin(nets, k, rng):
    return [i % k for i in range(len(nets))]

METHODS["round robin"] = round_robin
print(compare(n=20, k=4, layouts=200))
```

## The model

The interference at a network is the sum of $d^{-3}$ over every other network on its sub-band, where $d$ is the distance between them. The score of a layout is the interference at its worst-off network.

This is a teaching model. It leaves out transmit power, fading, noise and data rates, so its numbers say nothing about a real deployment. My research on the full problem is [on Zenodo](https://doi.org/10.5281/zenodo.25006897).

## License

[MIT](LICENSE)
