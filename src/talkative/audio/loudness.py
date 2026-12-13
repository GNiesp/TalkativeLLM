import numpy as np

from talkative.audio.audio_types import Frame


def loudness(frame: Frame) -> float:
    return float(np.sqrt(np.mean(frame.astype(np.float32) ** 2)))
