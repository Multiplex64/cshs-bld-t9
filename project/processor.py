# Python module for processing the image
# Takes in the object created by input.py and outputs a single image
from collections.abc import Callable

import numpy


def process_image(frames:list[numpy.typing.NDArray], algorithm:Callable) ->  numpy.typing.NDArray:
    """
    Process the image applying the callable to each frame
    """
    