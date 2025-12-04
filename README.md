# diarize-it

CLI-утилита для транскрибации и диаризации аудио, оптимизированная для macOS/Apple Silicon с использованием Parakeet/MLX.

## Возможности

- **Транскрибация** — преобразование речи в текст с таймкодами (Parakeet v3)
- **Диаризация** — определение говорящих в аудио (pyannote.audio)
- **Мультиязычность** — поддержка 25 европейских языков включая русский и украинский
- **Локальная работа** — все модели работают локально на вашем Mac
- **Экспорт** — вывод в TXT, JSON, SRT форматы

## Требования

- Python 3.13+
- macOS с Apple Silicon (M1/M2/M3/M4)
- FFmpeg: `brew install ffmpeg`
- HuggingFace Token (для pyannote.audio):
  1. Создайте токен: https://huggingface.co/settings/tokens
  2. Примите условия модели: https://huggingface.co/pyannote/speaker-diarization-community-1 (рекомендуется, самая точная)
  3. Установите переменную окружения: `export HF_TOKEN="hf_..."`

## Установка

### Быстрая установка

```bash
# Клонировать репозиторий
git clone https://github.com/yourusername/diarize-it.git
cd diarize-it

# Создать виртуальное окружение и установить
make init

# Активировать окружение
source .venv/bin/activate

# Установить HuggingFace токен
export HF_TOKEN="hf_your_token_here"
```

### Ручная установка

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Для поддержки дополнительных языков (азиатские, арабский и др.)
pip install -e ".[whisper]"
```

## Использование

### Основная команда

```bash
# Базовое использование
diarize-it process recording.wav

# С указанием формата вывода
diarize-it process meeting.mp3 -f json -o transcript.json

# SRT субтитры с ограничением спикеров
diarize-it process interview.wav -f srt --max-speakers 2

# Использование Whisper для не-европейских языков
diarize-it process chinese_audio.mp3 -t whisper
```

### Параметры

| Параметр | Описание |
|----------|----------|
| `input_path` | Путь к аудиофайлу (.wav, .mp3, .m4a, .flac, .ogg) |
| `-o, --output` | Путь к выходному файлу |
| `-f, --format` | Формат вывода: txt, json, srt (по умолчанию: txt) |
| `-t, --transcriber` | Бэкенд транскрипции: parakeet или whisper |
| `--min-speakers` | Минимальное число спикеров |
| `--max-speakers` | Максимальное число спикеров |
| `--num-speakers` | Точное число спикеров |
| `--no-merge` | Не объединять последовательные сегменты одного спикера |

### Примеры вывода

#### TXT формат
```
[00:00:00.00 --> 00:00:05.23] Speaker 1:
Привет, как дела?

[00:00:05.50 --> 00:00:08.12] Speaker 2:
Отлично, спасибо! А у тебя?
```

#### SRT формат
```
1
00:00:00,000 --> 00:00:05,230
[Speaker 1] Привет, как дела?

2
00:00:05,500 --> 00:00:08,120
[Speaker 2] Отлично, спасибо! А у тебя?
```

### Справка

```bash
# Показать справку
diarize-it --help
diarize-it process --help

# Показать версию
diarize-it --version
```

## Поддерживаемые языки

### Parakeet v3 (по умолчанию)
25 европейских языков с автоопределением:
- Русский, украинский, английский
- Болгарский, хорватский, чешский, датский, нидерландский
- Эстонский, финский, французский, немецкий, греческий
- Венгерский, итальянский, латышский, литовский, мальтийский
- Польский, португальский, румынский, словацкий, словенский
- Испанский, шведский

### Whisper (опционально)
100+ языков через `-t whisper`:
```bash
diarize-it process audio.wav -t whisper
```

## Архитектура

```
diarizeit/
├── cli.py              # Точка входа CLI
├── config.py           # Настройки
├── exceptions.py       # Кастомные исключения
├── audio/              # Обработка аудио
│   └── preprocessing.py
├── backends/           # Бэкенды транскрипции и диаризации
│   ├── base.py         # Протоколы
│   ├── transcription/
│   │   ├── parakeet.py # Parakeet-MLX
│   │   └── whisper.py  # MLX-Whisper
│   └── diarization/
│       └── pyannote.py # pyannote.audio
├── core/               # Бизнес-логика
│   ├── transcribe.py   # Результат транскрипции
│   ├── diarize.py      # Результат диаризации
│   ├── alignment.py    # Алгоритм выравнивания
│   └── pipeline.py     # Объединённый пайплайн
└── output/             # Форматтеры вывода
    ├── txt.py
    ├── json_fmt.py
    └── srt.py
```

## Алгоритм выравнивания

1. **Транскрипция** — получаем текст с таймкодами предложений
2. **Диаризация** — определяем границы речи каждого спикера
3. **Выравнивание** — для каждого сегмента текста:
   - Находим пересечение с сегментами спикеров
   - Назначаем спикера с максимальным overlap
   - Если overlap = 0, назначаем ближайшего спикера
4. **Постобработка** — объединяем последовательные сегменты одного спикера

## Разработка

```bash
# Запуск тестов
make test

# Линтинг
make lint

# Форматирование кода
make format

# Проверка типов
make typecheck

# Все проверки
make all
```

## Лицензия

MIT — см. [LICENSE](LICENSE)
