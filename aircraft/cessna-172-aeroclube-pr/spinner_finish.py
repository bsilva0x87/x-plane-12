"""Matte finish for the propeller spinner.

The stock normal map makes the spinner bare polished metal: in X-Plane its blue channel is metalness and its alpha is
gloss. A livery can bring its own copy of the map, so the spinner is turned into matte paint there and everything else
stays as it is.
"""

import numpy as np
from PIL import Image
from scipy import ndimage

METALNESS = 0     # 0 paint, 255 bare metal
GLOSS = 40        # the stock spinner is about 200, the propeller blades 41
BLEED = 10        # texels past the edge of the UV island, so mipmaps do not bring the shine back


def matte(normal, covered):
    """Return the normal map (RGBA image) with the covered texels, the spinner, in matte paint."""
    out = np.array(normal)
    region = ndimage.binary_dilation(covered, iterations=BLEED)
    out[region, 2] = METALNESS
    out[region, 3] = np.minimum(out[region, 3], GLOSS)
    return Image.fromarray(out)
