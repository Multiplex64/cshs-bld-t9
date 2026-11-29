
import mimetypes
import random
from collections.abc import Callable
from pathlib import Path

import cv2
import numpy
from PIL import Image, ImageOps, ImageSequence, UnidentifiedImageError


def is_video_mime(file_path: str | Path) -> bool:
    """
    Checks if the given file is a video
    """
    path = Path(file_path)
    if not path.is_file():
        return False

    mime_type, _ = mimetypes.guess_type(path)
    return bool(mime_type and mime_type.startswith("video/"))


def is_valid_image(path: Path) -> bool:
    """
    Checks if the file is a valid image that can be opened by PIL
    """
    if not path.is_file():
        return False
    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except (UnidentifiedImageError, OSError):
        return False


def load_img_array(filepath: Path) -> numpy.ndarray:
    """
    load an image as an numpy RGB array
    """
    try:
        with Image.open(filepath) as img:
            # Fix smartphone EXIF rotation before converting
            img = ImageOps.exif_transpose(img)
            # Guarantee a 3-channel uint8 RGB array regardless of source mode
            rgb_img = img.convert("RGB")
            return numpy.asarray(rgb_img)
    except (UnidentifiedImageError, OSError) as e:
        raise ValueError(f"Could not decode {filepath} into an image: {e}")


def open_image(file_path: str, limit=50) -> list:
    """
    Opens either a video file or a collection of files from a folder.

    The file path is specified by the 'path' parameter.

    The 'limit' parameter should specify a maximum number of frames that it can process.
    If a folder is given it should select random frames,
    but for a video it should space out the selected frames for a better sample.

    This function should return a collection of frames from the data.
    The output is a list where each item is a 3d numpy array representing each frame.
    This array should be in the size (height, width, 3) where the last dimension is RGB.
    """

    frames = []
    path = Path(file_path)
    full_path = path.resolve()
    # Open the file/video with PIL or cv2
    if path.is_dir():
        # Put all valid files into list
        files = [f for f in path.iterdir() if is_valid_image(f)]
        with Image.open(files[0]) as img:
            expected_size = img.size
            expected_format = img.format
        for file in files:
            # Iterate through files and check for inconsistencied
            with Image.open(file) as img:
                if img.format != expected_format:
                    raise ValueError(
                        "Dimensions of files do not match."
                        f"{files[0].resolve()} is {expected_format}, "
                        f"but {file.resolve()} is {img.format}."
                        "There may be other mismatches in this set, please verify."
                    )
                if img.size != expected_size:
                    raise ValueError(
                        "Dimensions of files do not match."
                        f"{files[0].resolve()} is {expected_size[0]}x{expected_size[1]}, "
                        f"but {file.resolve()} is {img.size[0]}x{img.size[1]}."
                        "There may be other mismatches in this set, please verify."
                    )
        if len(files) > limit:
            files = random.sample(files, limit)
        for file in files:
            frames.append(load_img_array(file))
    elif path.is_file():
        if is_video_mime(file_path):
            """
            TODO: Open the video and extract frames (cap at the limit amount, space out the frames if limited)
            TODO: Convert selected frames into 3d numpy lists and add to frames list
            """
            raise NotImplementedError("Videos are not supported yet...")
        else:
            # Detect animated images like .gif
            with Image.open(path) as img:
                is_multi_frame = (
                    getattr(img, "is_animated", False)
                    or getattr(img, "n_frames", 1) > 1
                )
            if is_multi_frame:
                frames = [
                    numpy.asarray(frame.convert("RGB"))
                    for frame in ImageSequence.Iterator(img)
                ]
            else:
                raise ValueError(
                    f"Path '{full_path}' is detected to be a file but is not a video."
                )
    elif path.exists():
        raise ValueError(f"Path '{full_path}' exists but is invalid.")
    else:
        raise FileNotFoundError(f"Path '{full_path}' does not exist")

    return frames


def processor_mean(input: tuple[tuple, ...]) -> tuple:
    """
    Example processor function
    Takes in a nested tuple that looks something like:
    ((r,g,b),(r,g,b),(r,g,b),(r,g,b))
    where each outer element is a pixel from each image
    so in this example, if this were pixel (100,50),
    each inner tuple would be the (r,g,b) value at (100,50) for each image.

    This function should output a single (r,g,b) tuple to represent the output at that pixel.
    """
    output = [0, 0, 0]
    for pixel in input:
        for i, color in enumerate(pixel):
            output[i] += int(color)  # Cast to Python int to prevent uint8 overflow
    return tuple(value / len(input) for value in output)


def process_image(
    frames: list[numpy.typing.NDArray], algorithm: Callable
) -> numpy.typing.NDArray:
    """
    Process the image applying the callable to each frame
    This function takes in the list of arrays generated by input.py
    which are formatted in (height, width, 3) where the last dimension is RGB.

    This should turn the [(h,w,3),(h,w,3),(h,w,3),...] configuration into
    (pixel_num,image_num,3) and iterate through that to apply algorithm((r,g,b),(r,g,b),...) to every pixel.
    """

    original_shape = frames[0].shape
    resorted_frames = numpy.stack([frame.reshape(-1, 3) for frame in frames], axis=1)
    processed_pixels = [algorithm(pixel) for pixel in resorted_frames]

    return numpy.array(processed_pixels, dtype=frames[0].dtype).reshape(original_shape)


dataset = open_image("./test-images/set2/")
output = process_image(dataset, processor_mean)
result_uint8 = output.astype(numpy.uint8)

img = Image.fromarray(result_uint8, mode="RGB")
img.save("./result.png")