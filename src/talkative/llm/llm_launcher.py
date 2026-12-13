import shutil
import subprocess

from talkative.llm.llm_commands import LAUNCH_COMMANDS
from talkative.llm.llm_not_found_error import LLMNotFoundError
from talkative.llm.llm_type import LLMType


class LLMLauncher:
    def launch_llm(self, llm: LLMType) -> subprocess.Popen[bytes]:
        program, *arguments = LAUNCH_COMMANDS[llm]
        executable = shutil.which(program)
        if executable is None:
            raise LLMNotFoundError(f"Nie znaleziono programu „{program}” dla {llm.name}")
        return subprocess.Popen([executable, *arguments])
