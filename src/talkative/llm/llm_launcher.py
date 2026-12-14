import os
import shutil
import subprocess
from pathlib import Path

from talkative.llm.llm_commands import (
    LAUNCH_COMMANDS,
    PROMPT_OPTIONS,
    SCREENSHOT_PROMPT,
    TERMINAL_COMMAND,
)
from talkative.llm.llm_not_found_error import LLMNotFoundError
from talkative.llm.llm_type import LLMType


class LLMLauncher:
    def launch_llm(
        self, llm: LLMType, prompt: str, screenshot: Path | None = None
    ) -> subprocess.Popen[bytes]:
        program, *arguments = LAUNCH_COMMANDS[llm]
        executable = shutil.which(program)
        if executable is None:
            raise LLMNotFoundError(f"Nie znaleziono programu „{program}” dla {llm.name}")
        terminal = [*TERMINAL_COMMAND, os.getcwd()]
        if not prompt:
            return subprocess.Popen([*terminal, executable, *arguments])
        if screenshot is not None:
            prompt = SCREENSHOT_PROMPT.format(prompt=prompt, screenshot=screenshot)
        return subprocess.Popen([*terminal, executable, *arguments, *PROMPT_OPTIONS[llm], prompt])
