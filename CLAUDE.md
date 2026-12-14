# Zasady pracy (od użytkownika)

- Minimalna implementacja: tylko to, o co poproszono, bez dodatków na zapas.
- Brak komentarzy i docstringów w kodzie. Notatki Claude'a trzymać w tym pliku.
- Kod deklaratywny i przejrzysty: nazwane stałe zamiast magicznych liczb, mówiące nazwy, płaski przepływ (wczesny return), bez sprytnych skrótów.
- Nazwy funkcji i metod zawsze snake_case (także te ze specyfikacji, np. `start_listening`).
- Wszystko typowane (także testy); sprawdzać `mypy --strict`.
- Kod dzielony na podfoldery według odpowiedzialności (`talkative/audio`, `talkative/speech`, ...); testy w lustrzanych `tests/<podfolder>`.
- Każda klasa danych / pomocnicza (np. wyjątki) w osobnym pliku.

# Notatki

- Testy: `uv run pytest`. W WSL: `UV_PROJECT_ENVIRONMENT=~/.cache/talkative-venv` (venv poza /mnt/c), uv w `~/.local/bin`.
- `Listener._receive` działa w wątku PortAudio: tylko kopia ramki, `put_nowait` (pełna kolejka = ramka pominięta), `on_audio`.
- Parametry i ich walidacja: `ListenerConfig` (frozen dataclass) w `listener_config.py`; `stream_settings` mapuje config na argumenty `sd.InputStream`.
- Domyślny `on_audio` to `ignore` (zamiast `if on_audio:`).
- Ramki mają kształt `(blocksize, channels)`, int16; aliasy `Frame`, `AudioCallback` w `audio_types.py`.
- mypy: `uv run --with mypy mypy --strict --ignore-missing-imports src tests` (sounddevice nie ma stubów).
- `SpeechToTextConverter` (faster-whisper) przyjmuje listę ramek int16 16 kHz i zwraca tekst; config w `speech_to_text_config.py`. Whisper wymaga 16 kHz, więc `ListenerConfig.sample_rate` musi zostać 16000.
- `SpeechToTextConfig.device` = "cpu": przy "auto" faster-whisper wybiera CUDA, gdy jest karta NVIDIA, i pada bez libcublas.so.12 (CUDA 12). GPU wymaga doinstalowania cuBLAS i cuDNN dla CUDA 12.
- `tests/conftest.py` podmienia `sounddevice` i `faster_whisper` w `sys.modules` (jedna wspólna atrapa, reset przed każdym testem); testy importują je `from conftest import ...`.
- `SpeechSegmenter` (audio/) tnie strumień na wypowiedzi progiem głośności RMS (`loudness`), z preroll; to tymczasowy zamiennik VAD.
- Próg `loudness_threshold` = 150, dobrany na nagraniu głosu (mikrofon SM900 przy 86%, głośność systemowa ma zostać): mowa RMS mediana ok. 115, p90 ok. 280. Próg 250 dzielił wypowiedzi na kawałki, 500 gubił mowę. `transcribe` ma `vad_filter=True` (Silero VAD w faster-whisper), bo na szumie Whisper halucynował „Cześć. Cześć.”.
- `Talkative` (assistant/): pętla Listener -> SpeechSegmenter -> SpeechToTextConverter -> `handle_text`; stany w `TalkativeState`; frazy szukane regexem odpornym na wielkość liter i interpunkcję (`phrase_split.py`). Po frazie końcowej `command` idzie do `LLMLauncher` (pusty = nic).
- Test całego toku bez mikrofonu: WAV z Windows SAPI (głos „Microsoft Paulina”, pl-PL, 16 kHz mono) przez powershell.exe, ramki podawane ręcznie do `segmenter.add` i `handle_text`. 2026-12-13: model small poprawnie rozpoznał „Hej Claude” i „To koniec”, ok. 2 s transkrypcji na wypowiedź na CPU w WSL.
- `ScreenshotMaker` (screen/) robi przez `spectacle` jeden PNG całego pulpitu (wszystkie monitory) w nowym katalogu tymczasowym i zwraca jego ścieżkę. `--new-instance` jest konieczne: bez niego Spectacle przekazuje zlecenie działającej instancji i kończy się kodem 0, zanim plik powstanie. Na KDE Wayland `mss` zwraca czarne obrazy bez błędu, a `grim` nie działa.
- Zrzut powstaje w `Talkative._make_screenshot` tuż przed uruchomieniem LLM-a; trafia do promptu jako `@ścieżka` (`SCREENSHOT_PROMPT`), co claude i agy wczytują same, bez pytań. Nie dodawać `--add-dir`: Claude pyta wtedy o zaufanie do każdego nowego katalogu. Nieudany zrzut = LLM startuje bez niego.
- `LLMLauncher` (llm/): `launch_llm(LLMType, prompt)` uruchamia program z `LAUNCH_COMMANDS` w nowym oknie tmux (`TERMINAL_COMMAND`, katalog = cwd), prompt jako ostatni argument (claude: `claude --settings <hook Stop> <prompt>`, hook po zakończeniu odpowiedzi zamyka panel tmux, a z nim Claude'a; `claude --resume` przywraca rozmowę; Antigravity: `agy -i <prompt>`). `choose_llm` wybiera model po słowach z `LLM_KEYWORDS` (`llm_keywords.py`), domyślnie `DEFAULT_LLM` = Claude Code. `remove_antigravity_launch_request` (`launch_request.py`) wycina z promptu prośbę o uruchomienie Antigravity („uruchom Antigravity i ...”), żeby nie uruchamiał sam siebie; pusty prompt = program startuje bez promptu, zrzutu i `PROMPT_OPTIONS` (`-i`). Wymaga uruchomienia talkative wewnątrz tmux. Nowe środowisko = nowa wartość w `LLMType` + wpis w `LAUNCH_COMMANDS` i `PROMPT_OPTIONS` (test pilnuje kompletności).
- Repo GNiesp/TalkativeClaude jest publiczne (od 2026-12-13) — nie commitować sekretów.
