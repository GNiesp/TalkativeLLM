import contextlib
from pathlib import Path

from talkative.assistant.phrase_split import split_at_phrase
from talkative.assistant.talkative_config import TalkativeConfig
from talkative.assistant.talkative_state import TalkativeState
from talkative.audio.listener import Listener
from talkative.audio.speech_segmenter import SpeechSegmenter
from talkative.llm.launch_request import remove_antigravity_launch_request
from talkative.llm.llm_choice import choose_llm
from talkative.llm.llm_launcher import LLMLauncher
from talkative.llm.llm_not_found_error import LLMNotFoundError
from talkative.screen.screenshot_error import ScreenshotError
from talkative.screen.screenshot_maker import ScreenshotMaker
from talkative.speech.speech_to_text_converter import SpeechToTextConverter


class Talkative:
    def __init__(self, config: TalkativeConfig = TalkativeConfig()) -> None:
        self.config = config
        self.segmenter = SpeechSegmenter(config.segmenter)
        self.converter = SpeechToTextConverter(config.speech_to_text)
        self.screenshot_maker = ScreenshotMaker()
        self.launcher = LLMLauncher()
        self.state = TalkativeState.WAITING_FOR_WAKE_PHRASE
        self.text_buffer: list[str] = []

    @property
    def command(self) -> str:
        return " ".join(self.text_buffer)

    def run(self) -> None:
        print("Czekam na „Hej Claude”. Ctrl+C kończy.")
        with Listener(self.config.listener) as listener:
            while True:
                frame = listener.frames.get(timeout=self.config.frame_timeout_s)
                utterance = self.segmenter.add(frame)
                if utterance:
                    text = self.converter.convert_to_text(utterance)
                    print(f"Usłyszałem: {text}")
                    self.handle_text(text)

    def handle_text(self, text: str) -> None:
        if self.state is TalkativeState.WAITING_FOR_WAKE_PHRASE:
            self._wait_for_wake_phrase(text)
        else:
            self._record_command(text)

    def _wait_for_wake_phrase(self, text: str) -> None:
        split = split_at_phrase(text, self.config.wake_phrases)
        if split is None:
            return
        _, rest = split
        self.state = TalkativeState.RECORDING_COMMAND
        self.text_buffer = []
        print("Słucham polecenia...")
        self._record_command(rest)

    def _record_command(self, text: str) -> None:
        split = split_at_phrase(text, self.config.end_phrases)
        if split is None:
            self._append(text)
            return
        before, _ = split
        self._append(before)
        self.state = TalkativeState.WAITING_FOR_WAKE_PHRASE
        print(f"Polecenie: {self.command}")
        self._launch_llm()

    def _launch_llm(self) -> None:
        if not self.command:
            return
        llm = choose_llm(self.command)
        prompt = remove_antigravity_launch_request(self.command)
        print(f"Uruchamiam {llm.name}")
        try:
            self.launcher.launch_llm(llm, prompt, self._make_screenshot())
        except LLMNotFoundError as error:
            print(error)

    def _make_screenshot(self) -> Path | None:
        try:
            return self.screenshot_maker.make_screenshot()
        except ScreenshotError as error:
            print(error)
            return None

    def _append(self, text: str) -> None:
        if text:
            self.text_buffer.append(text)


def main() -> None:
    with contextlib.suppress(KeyboardInterrupt):
        Talkative().run()
