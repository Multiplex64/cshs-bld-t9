# Module for importing and exporting files to and from the module

import logging
import os
from pathlib import Path

import cv2
import numpy
from numpy.typing import NDArray

__all__ = ["export_file", "load_file", "load_path"]

logger = logging.getLogger(__name__)


def load_image(input_path: str | os.PathLike) -> NDArray[numpy.uint8] | None:
    """
    Verifies whether an image file can be processed by cv2,
    if so it gets the data and returns it as a numpy array
    """
    path = Path(input_path)
    if not path.is_file() or not cv2.haveImageReader(str(path)):
        return None
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None or img.size == 0:
        return None
    return numpy.expand_dims(img, axis=0).astype(numpy.uint8, copy=False)


def load_video(
    input_path: str | os.PathLike, max_frames: int = 100
) -> NDArray[numpy.uint8] | None:
    """
    Verifies whether a video file can be processed by cv2,
    if so it gets the data and returns it as a numpy array
    """
    path = Path(input_path)
    if not path.is_file():
        return None
    cap = cv2.VideoCapture(str(path))
    frames: list[NDArray] = []
    "TODO: Put frame limit"
    try:
        if not cap.isOpened():
            return None
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            if frame is not None and frame.size > 0:
                frames.append(frame)
    finally:
        cap.release()

    if not frames:
        return None
    return numpy.stack(frames, axis=0).astype(numpy.uint8, copy=False)


def load_file(
    input_path: str | os.PathLike, max_frames: int = 100
) -> NDArray[numpy.uint8]:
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

    if (image_data := load_image(path)) is not None:
        return image_data
    if (video_data := load_video(path)) is not None:
        return video_data
    "Possible addition: animated images like GIFs"
    raise ValueError(f"Given file is neither a video nor an image: {full_path}")


def load_path(
    input_path: str | os.PathLike, max_frames: int = 100
) -> NDArray[numpy.uint8]:
    """
    Opens either an image, a video, or a folder of these,
    returns a numpy array of the size (frames,height,width,3)

    Since this uses opencv, it should be in the format of BGR.

    Raises a ValueError if a folder is given and the images have different dimensions.
    """
    path = Path(input_path)
    full_path = path.resolve()
    if path.is_dir():
        files = [
            f
            for f in sorted(path.iterdir())
            if f.is_file() and not f.name.startswith(".")
        ]
        "TODO: put limiter on number of files processed"
        output = []
        # Open a collection of files in the given directory
        for file in files:
            try:
                output.append(load_file(file))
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
        return load_file(path)
    elif path.exists():
        raise ValueError(
            f"Expected a regular file or directory, got special file: {full_path}"
        )
    else:
        raise FileNotFoundError(f"No file or directory found: {full_path}")


def export_file(
    image: NDArray[numpy.uint8],
    input_path: str | os.PathLike,
    overwrite: bool = True,
) -> None:
    """
    Takes the processed array create by the processor and puts it into a file
    Input array is formatted like (height,width,3) representing a singular output image/frame
    This function puts that data into a file on the user's computer
    """
    path = Path(input_path)
    full_path = path.resolve()
    if image.ndim != 3 or image.shape[2] != 3 or image.size == 0:
        raise ValueError(
            f"Expected a non-empty array of shape (height, width, 3), got {image.shape}"
        )
    if image.dtype != numpy.uint8:
        raise ValueError(f"Expected array dtype uint8, got {image.dtype}")
    if path.is_dir():
        raise IsADirectoryError(
            f"Expected a file path but got a directory: {full_path}"
        )
    if path.exists() and not overwrite:
        raise FileExistsError(f"File already exists: {full_path}")
    if not path.suffix or not cv2.haveImageWriter(str(path)):
        raise ValueError(f"Unsupported or missing image file extension: {full_path}")
    path.parent.mkdir(parents=True, exist_ok=True)

    if not cv2.imwrite(str(path), image):
        raise OSError(f"Failed to write image to: {full_path}")
