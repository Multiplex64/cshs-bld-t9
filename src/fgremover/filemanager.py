# Module for importing and exporting files to and from the module

import os
from pathlib import Path

import cv2
import numpy


def verify_image(input_path: os.PathLike) -> bool:
    """
    Verifies whether an image file can be processed by cv2
    """
    path = Path(input_path)
    if not path.is_file():
        return False
    if not cv2.haveImageReader(path):
        return False
    img = cv2.imread(path)
    return img is not None and img.size > 0

def verify_video(input_path: os.PathLike) -> bool:
    """
    Verifies whether a video file can be processed by cv2
    """
    path = Path(input_path)
    if not path.is_file():
        return False
    cap = cv2.VideoCapture(path)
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

def open_frames(input_path: os.PathLike):
    """
    Opens either an image, an animated image, a video, or a folder of these
    Returns a numpy array of the size (frames,height,width,3)
    """
    path = Path(input_path)
    full_path = path.resolve()
    if path.is_dir():
        """

        """
    elif path.is_file():
        """
        """
    elif path.exists():
        raise ValueError(
            f"Expected a regular file or directory, got special file: {full_path}"
        )
    else:
        raise FileNotFoundError(f"No file or directory found: {full_path}")
