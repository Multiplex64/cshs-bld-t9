# Python module for loading the files
# Should accept a folder of files or a video and return as a numpy array
import mimetypes
from pathlib import Path

import cv2
import numpy
from PIL import Image, UnidentifiedImageError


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


def open_image(file_path, limit=50) -> list:
    """
    Opens either a video file or a collection of files from a folder.

    The file path is specified by the 'path' parameter.

    The 'limit' parameter should specify a maximum number of frames that it can process.
    If a folder is given it should select random frames,
    but for a video it should space out the selected frames for a better sample.

    This function should return a collection of frames from the data.

    """

    frames = []


    return frames


if __name__ == "__main__":
    open_image("./test-images/set1/")