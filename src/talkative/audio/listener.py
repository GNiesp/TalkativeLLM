import contextlib
import queue
from types import TracebackType

import sounddevice as sd

from talkative.audio.audio_types import AudioCallback, Frame
from talkative.audio.listener_config import ListenerConfig
from talkative.audio.microphone_error import MicrophoneError


def ignore(frame: Frame) -> None:
    pass


class Listener:
    def __init__(self, config: ListenerConfig = ListenerConfig(), on_audio: AudioCallback = ignore) -> None:
        self.config = config
        self.on_audio = on_audio
        self.frames: queue.Queue[Frame] = queue.Queue(maxsize=config.queue_size)
        self._stream: sd.InputStream | None = None

    @property
    def is_listening(self) -> bool:
        return self._stream is not None

    def start_listening(self) -> None:
        if self.is_listening:
            return
        try:
            self._stream = sd.InputStream(**self.config.stream_settings, callback=self._receive)
            self._stream.start()
        except Exception as error:
            self._stream = None
            raise MicrophoneError(f"Nie można otworzyć mikrofonu: {error}") from error

    def end_listening(self) -> None:
        if self._stream is None:
            return
        self._stream.stop()
        self._stream.close()
        self._stream = None

    def _receive(self, data: Frame, frame_count: int, time: object, status: sd.CallbackFlags) -> None:
        frame = data.copy()
        with contextlib.suppress(queue.Full):
            self.frames.put_nowait(frame)
        self.on_audio(frame)

    def __enter__(self) -> "Listener":
        self.start_listening()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.end_listening()
