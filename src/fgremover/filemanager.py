# Module for importing and exporting files to and from the module

import logging
import os
from pathlib import Path

import cv2
import numpy
from numpy.typing import NDArray

logger = logging.getLogger(__name__)


def verify_image(input_path: os.PathLike) -> bool:
    """
    Verifies whether an image file can be processed by cv2
    """
    path = Path(input_path)
    if not path.is_file():
        return False
    if not cv2.haveImageReader(str(path)):
        return False
    img = cv2.imread(str(path))
    return img is not None and img.size > 0


def verify_video(input_path: os.PathLike) -> bool:
    """
    Verifies whether a video file can be processed by cv2
    """
    path = Path(input_path)
    if not path.is_file():
        return False
    cap = cv2.VideoCapture(str(path))
    try:
        # 2. Verify the container/codec opened
        if not cap.isOpened():
            return False

        # 3. Verify at least one frame can actually be decoded
        ret, frame = cap.read()
        return ret and frame is not None and frame.size > 0
    finally:
        # Always release the file handle
        cap.release()


def open_file(input_path: str | os.PathLike) -> NDArray:
    """
    Opens a singular file and processes it
    Returns a numpy array of the size (frames,height,width,3)

    Since this uses opencv, it should be in the format of BGR
    """
    path = Path(input_path)
    full_path = path.resolve()
    if not path.exists():
        raise FileNotFoundError(f"No file found: {full_path}")
    if not path.is_file():
        raise IsADirectoryError(
            f"Expected a file but got a directory or other path: {full_path}"
        )

    if verify_image(path):
        """
        TODO: process the image and return a numpy array (1,height,width,3)
        """
    elif verify_video(path):
        """
        TODO: process the video and return a numpy array (frames,height,width,3)
        """
    else:
        raise ValueError(f"Given file is neither a video nor an image: {full_path}")


def open_path(input_path: str | os.PathLike) -> NDArray:
    """
    Opens either an image, a video, or a folder of these,
    returns a numpy array of the size (frames,height,width,3)

    Since this uses opencv, it should be in the format of BGR.

    Should return a ValueError if a folder is given and the images have different dimensions.
    """
    path = Path(input_path)
    full_path = path.resolve()
    if path.is_dir():
        files = [f for f in sorted(path.iterdir()) if f.is_file()]
        output = []
        # Open a collection of files in the given directory
        for file in files:
            try:
                output.append(open_file(file))
            except (IsADirectoryError, ValueError) as e:
                logger.warning(f"{e}")

        if len(output) == 0:
            raise FileNotFoundError(f"No valid files found: {full_path}")
        try:
            return numpy.concatenate(output)
        except ValueError as e:
            raise ValueError(
                f"Files could not be combined. This is most likely caused by mismatched dimensions or formats in this folder: {full_path}"
            ) from e
    elif path.is_file():
        # Open a singular image/video file
        return open_file(path)
    elif path.exists():
        raise ValueError(
            f"Expected a regular file or directory, got special file: {full_path}"
        )
    else:
        raise FileNotFoundError(f"No file or directory found: {full_path}")
