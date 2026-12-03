"""Generate short, valid WAV tones for the SQL Dedektifi clip player."""
from pathlib import Path
import math
import struct
import wave

OUT = Path(__file__).parent
CLIPS = ["sql_select", "sql_where", "sql_insert", "sql_update", "sql_delete", "sql_create_table", "sql_alter_table", "sql_join", "sql_group_by", "sql_having", "sql_order_by", "sql_aggregate", "sql_waiting", "sql_fallback"]

for index, name in enumerate(CLIPS):
    path = OUT / f"{name}.wav"
    sample_rate, duration = 8000, 0.6
    frequency = 330 + index * 24
    frames = bytearray()
    for i in range(int(sample_rate * duration)):
        envelope = min(1.0, i / 300) * min(1.0, (sample_rate * duration - i) / 900)
        frames += struct.pack("<h", int(9000 * envelope * math.sin(2 * math.pi * frequency * i / sample_rate)))
    with wave.open(str(path), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        audio.writeframes(frames)
print(f"{len(CLIPS)} WAV klibi üretildi: {OUT}")
