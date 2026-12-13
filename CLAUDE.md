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
- `tests/conftest.py` podmienia `sounddevice` i `faster_whisper` w `sys.modules` (jedna wspólna atrapa, reset przed każdym testem); testy importują je `from conftest import ...`.
- `SpeechSegmenter` (audio/) tnie strumień na wypowiedzi progiem głośności RMS (`loudness`), z preroll; to tymczasowy zamiennik VAD.
- `Talkative` (assistant/): pętla Listener -> SpeechSegmenter -> SpeechToTextConverter -> `handle_text`; stany w `TalkativeState`; frazy szukane regexem odpornym na wielkość liter i interpunkcję (`phrase_split.py`). Bufor (`text_buffer`/`command`) nie jest jeszcze nigdzie przekazywany.
- Test całego toku bez mikrofonu: WAV z Windows SAPI (głos „Microsoft Paulina”, pl-PL, 16 kHz mono) przez powershell.exe, ramki podawane ręcznie do `segmenter.add` i `handle_text`. 2026-12-13: model small poprawnie rozpoznał „Hej Claude” i „To koniec”, ok. 2 s transkrypcji na wypowiedź na CPU w WSL.
- `ScreenshotMaker` (screen/) używa `mss`: `monitors[0]` to wszystkie ekrany razem, `monitors[1:]` pojedyncze; zwraca listę PNG (bytes), po jednym na monitor. `mss` nie działa na czystym Wayland (GNOME/KDE) — tam trzeba będzie grim / xdg-desktop-portal.
- `LLMLauncher` (llm/): `launch_llm(LLMType)` uruchamia program z `LAUNCH_COMMANDS` (`llm_commands.py`) przez `subprocess.Popen` i zwraca proces. Nowe środowisko = nowa wartość w `LLMType` + wpis w `LAUNCH_COMMANDS` (test pilnuje kompletności).
- Repo GNiesp/TalkativeClaude jest publiczne (od 2026-12-13) — nie commitować sekretów.
