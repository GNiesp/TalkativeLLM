import json
from typing import Final

from talkative.llm.llm_type import LLMType

TERMINAL_COMMAND: Final = ["tmux", "new-window", "-c"]

CLOSE_TERMINAL_COMMAND: Final = 'tmux kill-pane -t "$TMUX_PANE"'

CLOSE_WHEN_DONE_SETTINGS: Final = json.dumps(
    {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": CLOSE_TERMINAL_COMMAND}]}]}}
)

SCREENSHOT_PROMPT: Final = "{prompt}\n\nZrzut ekranu z chwili wydania polecenia: @{screenshot}"

LAUNCH_COMMANDS: Final[dict[LLMType, list[str]]] = {
    LLMType.CLAUDE_CODE: ["claude", "--settings", CLOSE_WHEN_DONE_SETTINGS],
    LLMType.ANTIGRAVITY: ["agy"],
}

PROMPT_OPTIONS: Final[dict[LLMType, list[str]]] = {
    LLMType.CLAUDE_CODE: [],
    LLMType.ANTIGRAVITY: ["-i"],
}
