"""
import os
import sys
import json
import numpy as np
import pyaudiowpatch as pyaudio  # Важно: используем pyaudiowpatch
import vosk
from dotenv import load_dotenv

load_dotenv()

# Укажите путь к папке с моделью (распакуйте скачанный архив)
MODEL_PATH = os.getenv("MODEL_PATH")

if not os.path.exists(MODEL_PATH):
    print(f"Ошибка: Папка модели не найдена по пути: {MODEL_PATH}")
    print("Скачайте модель с https://alphacephei.com/vosk/models и пропишите путь.")
    exit(1)

# Загружаем модель
model = vosk.Model(MODEL_PATH)
recognizer = vosk.KaldiRecognizer(model, 16000)

# Инициализируем аудио
p = pyaudio.PyAudio()

try:
    # 1. Автоматически находим устройство вывода (ваши колонки/наушники)
    # get_default_wasapi_loopback ищет именно то, через что играет звук
    default_speakers = p.get_default_wasapi_loopback()
    
    print(f"Слушаем устройство: {default_speakers['name']}")
    print("Нажмите Ctrl+C для остановки.")

    # 2. Открываем поток
    # Важно: Системный звук обычно 48000 Гц, стерео. 
    # Мы захватим его и преобразуем в 16000 Гц моно для Vosk.
    stream = p.open(
        format=pyaudio.paInt16,
        channels=default_speakers['maxInputChannels'], # Обычно 2 (стерео)
        rate=int(default_speakers['defaultSampleRate']), # Обычно 48000
        input=True,
        input_device_index=default_speakers['index'],
        frames_per_buffer=1024
    )

    current_rate = int(default_speakers['defaultSampleRate'])
    
    while True:
        # Читаем кусок данных
        data = stream.read(1024, exception_on_overflow=False)
        
        # --- ОБРАБОТКА ЗВУКА ---
        # Vosk требует: 16000 Гц, Моно, 16-bit.
        # Windows выдает: 48000 Гц, Стерео, 16-bit.
        # Нужно преобразовать.
        
        # 1. Превращаем байты в массив чисел
        audio_data = np.frombuffer(data, dtype=np.int16)
        
        # 2. Если стерео -> делаем моно (суммируем каналы и делим на 2)
        if default_speakers['maxInputChannels'] == 2:
            # Переводим в двумерный массив (семплы, каналы)
            audio_data = audio_data.reshape(-1, 2)
            # Складываем каналы
            audio_data = np.mean(audio_data, axis=1)
            # Возвращаем тип int16
            audio_data = audio_data.astype(np.int16)

        # 3. Изменение частоты (Resampling) с 48000 на 16000
        # Коэффициент 3 (48000 / 16000 = 3). Берем каждый третий семпл.
        # Это простой и быстрый способ для целочисленного деления.
        if current_rate == 48000:
            audio_data = audio_data[::3]
        elif current_rate == 44100:
            # Если вдруг 44.1 кГц, берем каждый 2-й (получится ~22к, Vosk переварит)
            audio_data = audio_data[::2] 
        
        # 4. Обратно в байты для Vosk
        data_for_vosk = audio_data.tobytes()

        # --- РАСПОЗНАВАНИЕ ---
        if recognizer.AcceptWaveform(data_for_vosk):
            result = json.loads(recognizer.Result())
            text = result.get('text', '')
            if text:
                print(f"Текст: {text}")
        else:
            # Можно выводить частичные результаты (то, что слышится прямо сейчас)
            #partial = json.loads(recognizer.PartialResult()).get('partial', '')
            #if partial: print(f"Слышу: {partial}", end='\r')
            pass

except KeyboardInterrupt:
    print("\nОстановлено пользователем.")
except Exception as e:
    print(f"\nПроизошла ошибка: {e}")
    print("Возможно, у вас не Windows или устройство не поддерживает Loopback.")
finally:
    if 'stream' in locals():
        stream.stop_stream()
        stream.close()
    p.terminate()

"""

"""
import os
import sys
import queue
import threading
import numpy as np
import pyaudiowpatch as pyaudio
from faster_whisper import WhisperModel


# --- НАСТРОЙКИ ---
MODEL_SIZE = "small"  # Можно "medium" или "large-v3" для лучшего качества
LANGUAGE = "ru"       # Язык распознавания
BUFFER_SECONDS = 5   # Накапливать столько секунд аудио перед отправкой в Whisper

# Инициализация модели Whisper
print("Загрузка модели Whisper (может занять время при первом запуске)...")
# device="cuda" требует NVIDIA видеокарты. Если нет, используй device="cpu"
try:
    model = WhisperModel(MODEL_SIZE, device="cuda", compute_type="float16")
except Exception:
    print("CUDA не найдена, переключаемся на CPU...")
    model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")

# Очередь для передачи данных между потоками
audio_queue = queue.Queue()

def audio_capture_thread():
    
    p = pyaudio.PyAudio()
    
    try:
        # Находим устройство вывода (колонки/наушники) для захвата
        default_speakers = p.get_default_wasapi_loopback()
        print(f"Слушаем устройство: {default_speakers['name']}")
        
        # Параметры потока
        sample_rate = int(default_speakers['defaultSampleRate'])
        channels = default_speakers['maxInputChannels']
        
        stream = p.open(
            format=pyaudio.paInt16,
            channels=channels,
            rate=sample_rate,
            input=True,
            input_device_index=default_speakers['index'],
            frames_per_buffer=1024
        )

        print("Начинаю слушать... (Нажмите Ctrl+C для остановки)")

        while True:
            # Читаем данные (блокирующий вызов)
            data = stream.read(1024, exception_on_overflow=False)
            
            # Преобразуем байты в numpy массив
            audio_chunk = np.frombuffer(data, dtype=np.int16)

            # Если стерео -> моно (смешиваем каналы)
            if channels == 2:
                audio_chunk = audio_chunk.reshape(-1, 2)
                audio_chunk = np.mean(audio_chunk, axis=1)

            # Resampling (понижение частоты)
            # Whisper хочет 16000 Гц.
            # Обычно система дает 48000 Гц. 48000 / 16000 = 3.
            if sample_rate != 16000:
                divisor = sample_rate // 16000
                if divisor > 0:
                    audio_chunk = audio_chunk[::divisor]
            
            # Кладем в очередь для обработки основным потоком
            audio_queue.put(audio_chunk.astype(np.float32) / 32768.0)

    except Exception as e:
        print(f"Ошибка в потоке захвата: {e}")
    finally:
        p.terminate()

def process_audio():
    
    buffer = []
    # Сколько семплов нужно для BUFFER_SECONDS секунд при 16kHz
    chunk_limit = int(16000 * BUFFER_SECONDS)
    
    capture_thread = threading.Thread(target=audio_capture_thread, daemon=True)
    capture_thread.start()

    try:
        while True:
            # Ждем данные из очереди
            chunk = audio_queue.get()
            buffer.extend(chunk)
            
            # Если накопилось достаточно данных
            if len(buffer) >= chunk_limit:
                # Берем срез для обработки
                audio_data = np.array(buffer, dtype=np.float32)
                
                # ВАЖНО: Простая фильтрация тишины (VAD на уровне энергии)
                # Если звук слишком тихий, Whisper начнет выдумывать.
                rms = np.sqrt(np.mean(audio_data**2))
                if rms > 0.01: # Порог тишины, можно подкрутить
                    # Отправляем в Whisper
                    segments, info = model.transcribe(
                        audio_data, 
                        language=LANGUAGE, 
                        beam_size=5,
                        vad_filter=True # Встроенный VAD в faster-whisper (очень полезно)
                    )
                    
                    for segment in segments:
                        text = segment.text.strip()
                        if text:
                            
                            print(f">> {text}")
                else:
                    # Просто тишина, пропускаем
                    pass
                
                # Очищаем буфер (можно оставлять хвост для склейки слов, 
                # но для простоты сбрасываем)
                buffer = []

    except KeyboardInterrupt:
        print("\nОстановлено.")

if __name__ == "__main__":
    process_audio()

"""
