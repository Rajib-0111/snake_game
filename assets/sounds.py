import wave
import math
import struct

def generate_wav(filename, duration, synth_func):
    sample_rate = 44100
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)

        for i in range(int(sample_rate * duration)):
            t = i / sample_rate
            # Master volume at 0.4 to prevent harsh clipping
            value = int(synth_func(t) * 32767.0 * 0.4) 
            value = max(-32768, min(32767, value))
            wav_file.writeframesraw(struct.pack('<h', value))

# --- Retro Waveform Generators ---
def square(f, t):
    return 1.0 if math.sin(2 * math.pi * f * t) > 0 else -1.0

def triangle(f, t):
    return 2.0 * abs(2.0 * ((t * f) - math.floor((t * f) + 0.5))) - 1.0

# --- 1. NEW Food Eating (Upward "Bloop" Sweep) ---
def arcade_eat_new(t):
    # Fast envelope for a short, punchy sound
    envelope = max(0, 1 - (t / 0.15)) 
    # Frequency sweeps rapidly from 600Hz upwards as time progresses
    freq = 600 + (8000 * t)
    return square(freq, t) * envelope * 0.7

# --- 2. NEW Dying Sound (Sad "Wa-wa-wa-waaaaa" Melody) ---
def arcade_die_sad(t):
    # A classic sad descending chromatic sequence: Eb4, D4, Db4, C4
    notes = [311.13, 293.66, 277.18, 261.63]
    step_duration = 0.35 # Each of the first 3 notes lasts 0.35 seconds
    
    if t < step_duration:
        freq = notes[0]
        envelope = 1.0
    elif t < step_duration * 2:
        freq = notes[1]
        envelope = 1.0
    elif t < step_duration * 3:
        freq = notes[2]
        envelope = 1.0
    else:
        # The final sad note (C4)
        time_in_last_note = t - (step_duration * 3)
        freq = notes[3]
        # Add a slight vibrato (pitch wobble) to the final note for extra tragedy
        freq += 4 * math.sin(2 * math.pi * 8 * time_in_last_note)
        # Fade out slowly over 1.5 seconds
        envelope = max(0, 1 - (time_in_last_note / 1.5))

    # Mix square and triangle waves for a thicker, slightly mournful tone
    return (square(freq, t) * 0.6 + triangle(freq, t) * 0.4) * envelope

# --- 3. Background Music (Unchanged 8-bit Driving Loop) ---
def arcade_bgm(t):
    step = int((t * 8) % 16) 
    
    bass_notes = [130.81, 130.81, 155.56, 155.56, 196.00, 196.00, 155.56, 130.81]
    bass = triangle(bass_notes[step % 8], t) * 0.9
    
    melody_notes = [261.63, 311.13, 392.00, 523.25, 392.00, 311.13, 261.63, 392.00]
    melody_freq = melody_notes[(step + 2) % 8] 
    
    step_time = (t * 8) % 1.0
    pluck = max(0, 1 - (step_time * 2))
    melody = square(melody_freq, t) * pluck * 0.6
    
    return bass + melody

# --- Generate the Files ---
generate_wav('arcade_eat.wav', 0.15, arcade_eat_new)
# Increased duration to 2.5 seconds to let the sad melody finish playing
generate_wav('arcade_die.wav', 2.5, arcade_die_sad) 
generate_wav('arcade_bgm.wav', 4.0, arcade_bgm)

print("Updated arcade sound files generated: arcade_eat.wav, arcade_die.wav, arcade_bgm.wav")