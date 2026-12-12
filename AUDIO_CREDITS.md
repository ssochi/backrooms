# Audio credits

Every sound in `public/audio/` is an edited excerpt of a recording downloaded from
[Freesound](https://freesound.org). No audio was synthesized or generated for this project. A few
sources had already been processed by their authors; this is noted under those entries. The license of
each recording was checked on its own Freesound page.

Licenses used:

- **CC0 1.0** (public domain dedication), https://creativecommons.org/publicdomain/zero/1.0/ . No attribution is required; these are listed for reference.
- **CC BY 4.0** (Attribution 4.0 International), https://creativecommons.org/licenses/by/4.0/ . Attribution is required: keep the entries below with the game.

Editing (ffmpeg only): each file was trimmed to the excerpt listed, resampled to 44.1 kHz, faded in and out,
downmixed to mono where marked, gain-normalized (peak or integrated loudness, as listed) and encoded twice,
as MP3 (LAME VBR `-q:a 3`) and Ogg Vorbis (`-q:a 4`). Loops were made seamless by crossfading the end of the
excerpt into its start. Where two excerpts were joined, it says so. No EQ, reverb, pitch shift, time stretch,
noise reduction or other effects were added. Each output is shipped as `<file>.mp3` (the game decodes MP3 gaplessly; Ogg copies were dropped).

## Attribution required (CC BY 4.0)

### "Running on carpet" by AlexMurphy53

- Source: https://freesound.org/people/AlexMurphy53/sounds/542063/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `player/step_carpet_run_1` (sound id `step_carpet_run`): trimmed to 2.239-2.489 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +6.3 dB)
  - `player/step_carpet_run_2` (sound id `step_carpet_run`): trimmed to 4.917-5.167 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +3.5 dB)
  - `player/step_carpet_run_3` (sound id `step_carpet_run`): trimmed to 5.329-5.579 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +0.1 dB)
  - `player/step_carpet_run_4` (sound id `step_carpet_run`): trimmed to 5.781-6.031 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +0.4 dB)
  - `player/step_carpet_run_5` (sound id `step_carpet_run`): trimmed to 7.01-7.26 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain -1.4 dB)
  - `player/step_carpet_run_6` (sound id `step_carpet_run`): trimmed to 11.029-11.279 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +0.6 dB)

### "Footsteps - sneakers on concrete (running 2)" by AlexMurphy53

- Source: https://freesound.org/people/AlexMurphy53/sounds/580431/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `player/step_concrete_run_1` (sound id `step_concrete_run`): trimmed to 0.882-1.122 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +5.3 dB)
  - `player/step_concrete_run_2` (sound id `step_concrete_run`): trimmed to 2.288-2.528 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +0.7 dB)
  - `player/step_concrete_run_3` (sound id `step_concrete_run`): trimmed to 4.376-4.616 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain -0.9 dB)
  - `player/step_concrete_run_4` (sound id `step_concrete_run`): trimmed to 5.092-5.332 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +1.4 dB)
  - `player/step_concrete_run_5` (sound id `step_concrete_run`): trimmed to 5.783-6.023 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +4.0 dB)
  - `player/step_concrete_run_6` (sound id `step_concrete_run`): trimmed to 6.112-6.352 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +6.2 dB)

### "Footsteps_Water_Light_001.wav" by duckduckpony

- Source: https://freesound.org/people/duckduckpony/sounds/204014/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `player/step_puddle_1` (sound id `step_puddle`): trimmed to 0.022-0.5 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -6 dBFS (gain +1.8 dB)

### "Footsteps_Water_Light_004.wav" by duckduckpony

- Source: https://freesound.org/people/duckduckpony/sounds/204017/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `player/step_puddle_2` (sound id `step_puddle`): trimmed to 0.044-0.5 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -6 dBFS (gain +2.2 dB)

### "Footsteps_Water_Light_003_9624.wav" by duckduckpony

- Source: https://freesound.org/people/duckduckpony/sounds/204018/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `player/step_puddle_3` (sound id `step_puddle`): trimmed to 0.04-0.62 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -6 dBFS (gain +4.9 dB)

### "Footsteps_Water_Light_005.wav" by duckduckpony

- Source: https://freesound.org/people/duckduckpony/sounds/204032/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `player/step_puddle_4` (sound id `step_puddle`): trimmed to 0.022-0.48 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -6 dBFS (gain +1.8 dB)

### "VHS VCR Static Noise and Glitches" by SkyernAklea

- Source: https://freesound.org/people/SkyernAklea/sounds/508187/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `cam/static_burst_3` (sound id `static_burst`): trimmed to 24.4-25 s; 10 ms fade-in / 10 ms fade-out; peak normalized to -6 dBFS (gain +1.9 dB)

### "Monster scream (no effects)" by Vladislav Sazonov (Freesound user Vladislav_Sazonov)

- Source: https://freesound.org/people/Vladislav_Sazonov/sounds/865251/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Note: The author asks to be credited as Vladislav Sazonov.
- Used for:
  - `entity/entity_scream_near_1` (sound id `entity_scream_near`): trimmed to 12.3-15 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -1 dBFS (gain +1.5 dB)
  - `entity/entity_scream_near_2` (sound id `entity_scream_near`): trimmed to 15.38-16.95 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -1 dBFS (gain +2.7 dB)
  - `entity/entity_scream_near_3` (sound id `entity_scream_near`): trimmed to 10.88-12.1 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -1 dBFS (gain +1.6 dB)

### "Heavy Footsteps.wav" by yadronoff

- Source: https://freesound.org/people/yadronoff/sounds/320401/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Note: A heavy wooden log rolled on a floor.
- Used for:
  - `entity/entity_step_1` (sound id `entity_step`): trimmed to 2.99-3.53 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -3 dBFS (gain +1.9 dB)
  - `entity/entity_step_2` (sound id `entity_step`): trimmed to 4.296-4.93 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -3 dBFS (gain +8.9 dB)
  - `entity/entity_step_3` (sound id `entity_step`): trimmed to 5.668-6.3 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -3 dBFS (gain +5.9 dB)
  - `entity/entity_step_4` (sound id `entity_step`): trimmed to 6.307-6.95 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -3 dBFS (gain +5.4 dB)
  - `entity/entity_step_5` (sound id `entity_step`): trimmed to 6.96-7.6 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -3 dBFS (gain +10.3 dB)
  - `entity/entity_step_6` (sound id `entity_step`): trimmed to 8.257-8.89 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -3 dBFS (gain +11.3 dB)

### '"Hello, is anyone out there?" - Curious Male' by Iceofdoom

- Source: https://freesound.org/people/Iceofdoom/sounds/499632/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/voice_hello_2` (sound id `voice_hello`): trimmed to 0.4-2.85 s; 20 ms fade-in / 50 ms fade-out; mono; peak normalized to -3 dBFS (gain +11.2 dB)

### "HELP scream raw (no effects)" by WoodoMusic

- Source: https://freesound.org/people/WoodoMusic/sounds/776313/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/voice_help_2` (sound id `voice_help`): trimmed to 0-2.35 s; 20 ms fade-in / 50 ms fade-out; mono; peak normalized to -3 dBFS (gain -0.7 dB)

### "Whispers.wav" by Augdog

- Source: https://freesound.org/people/Augdog/sounds/198434/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/voice_whisper_2` (sound id `voice_whisper`): trimmed to 0.5-4.2 s; 100 ms fade-in / 250 ms fade-out; mono; peak normalized to -6 dBFS (gain +8.4 dB)

## Public domain (CC0 1.0)

### "Fluorescent Ballast Buzz - Room Tone" by Sauron974

- Source: https://freesound.org/people/Sauron974/sounds/273625/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `amb/hum_loop_a_1` (sound id `hum_loop_a`): excerpt 60-81.592 s made into a seamless 19.59 s loop by crossfading the excerpt's 2.0 s tail into its head (equal-power (qsin) crossfade); loudness normalized to -28.0 LUFS integrated (gain -8.4 dB)

### "neon tube fluorescent light hum cu2.flac" by kyles

- Source: https://freesound.org/people/kyles/sounds/454098/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `amb/hum_loop_b_1` (sound id `hum_loop_b`): excerpt 28-48.044 s made into a seamless 19.54 s loop by crossfading the excerpt's 0.5 s tail into its head (linear (tri, used because the hum is strongly correlated across the seam) crossfade); loudness normalized to -28.0 LUFS integrated (gain -10.9 dB)

### "room tone office hallway small bassy wider.flac" by kyles

- Source: https://freesound.org/people/kyles/sounds/454167/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `amb/hvac_loop_1` (sound id `hvac_loop`): excerpt 30-56.981 s made into a seamless 24.98 s loop by crossfading the excerpt's 2.0 s tail into its head (linear (tri, used because the hum is strongly correlated across the seam) crossfade); loudness normalized to -24.0 LUFS integrated (gain -0.2 dB)

### "room tone large room church basement heavy deep ventilation or furnace hum.flac" by kyles

- Source: https://freesound.org/people/kyles/sounds/451924/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `amb/basement_loop_1` (sound id `basement_loop`): excerpt 36.5-63.518 s made into a seamless 25.02 s loop by crossfading the excerpt's 2.0 s tail into its head (linear (tri, used because the hum is strongly correlated across the seam) crossfade); loudness normalized to -24.0 LUFS integrated (gain +9.2 dB)

### "Suburban Summer Nights" by robmerkle

- Source: https://freesound.org/people/robmerkle/sounds/162317/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `amb/outdoor_night_loop_1` (sound id `outdoor_night_loop`): excerpt 40-67 s made into a seamless 25.00 s loop by crossfading the excerpt's 2.0 s tail into its head (equal-power (qsin) crossfade); loudness normalized to -24.0 LUFS integrated (gain +1.7 dB)

### "water trickle drips drops small splash onto concrete floor low ceiling unfinished basement.flac" by kyles

- Source: https://freesound.org/people/kyles/sounds/454335/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `amb/drip_loop_1` (sound id `drip_loop`): excerpt 12.3-38 s made into a seamless 24.70 s loop by crossfading the excerpt's 1.0 s tail into its head (equal-power (qsin) crossfade); mono; loudness normalized to -38.1 LUFS integrated (gain +8.2 dB), limited by its peaks

### "Male Breathing Slow" by Kodack

- Source: https://freesound.org/people/Kodack/sounds/271045/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `player/breath_calm_loop_1` (sound id `breath_calm_loop`): excerpt 2.25-11.01 s made into a seamless 8.26 s loop by crossfading the excerpt's 0.5 s tail into its head (equal-power (qsin) crossfade); loudness normalized to -24.0 LUFS integrated (gain +22.4 dB)

### "Heavy Breathing" by skyfarmer

- Source: https://freesound.org/people/skyfarmer/sounds/514224/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `player/breath_heavy_loop_1` (sound id `breath_heavy_loop`): excerpt 1.9-15.83 s made into a seamless 13.63 s loop by crossfading the excerpt's 0.3 s tail into its head (equal-power (qsin) crossfade); loudness normalized to -24.0 LUFS integrated (gain +5.0 dB)

### "Heartbeat, male 42yrs old (2012).wav" by TRP

- Source: https://freesound.org/people/TRP/sounds/616836/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `player/heartbeat_loop_1` (sound id `heartbeat_loop`): excerpt 22.7-33.65 s made into a seamless 10.85 s loop by crossfading the excerpt's 0.1 s tail into its head (equal-power (qsin) crossfade); loudness normalized to -24.0 LUFS integrated (gain -5.9 dB)

### "steps_carpet.wav" by Mihacappy

- Source: https://freesound.org/people/Mihacappy/sounds/848210/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `player/step_carpet_walk_1` (sound id `step_carpet_walk`): trimmed to 0.686-0.946 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +7.3 dB)
  - `player/step_carpet_walk_2` (sound id `step_carpet_walk`): trimmed to 1.801-2.061 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +5.9 dB)
  - `player/step_carpet_walk_3` (sound id `step_carpet_walk`): trimmed to 2.971-3.231 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +6.1 dB)
  - `player/step_carpet_walk_4` (sound id `step_carpet_walk`): trimmed to 3.59-3.85 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +8.6 dB)
  - `player/step_carpet_walk_5` (sound id `step_carpet_walk`): trimmed to 4.131-4.391 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +7.0 dB)
  - `player/step_carpet_walk_6` (sound id `step_carpet_walk`): trimmed to 5.331-5.591 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +2.7 dB)
  - `player/step_carpet_walk_7` (sound id `step_carpet_walk`): trimmed to 6.553-6.813 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +11.3 dB)
  - `player/step_carpet_walk_8` (sound id `step_carpet_walk`): trimmed to 7.172-7.432 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +8.8 dB)

### "concrete_16a_trekkingshoes_walk.wav" by sturmankin

- Source: https://freesound.org/people/sturmankin/sounds/272261/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `player/step_concrete_walk_1` (sound id `step_concrete_walk`): trimmed to 0.994-1.274 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +2.1 dB)
  - `player/step_concrete_walk_2` (sound id `step_concrete_walk`): trimmed to 5.913-6.193 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +4.8 dB)
  - `player/step_concrete_walk_3` (sound id `step_concrete_walk`): trimmed to 12.41-12.69 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain -4.7 dB)
  - `player/step_concrete_walk_4` (sound id `step_concrete_walk`): trimmed to 13.815-14.095 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +5.7 dB)
  - `player/step_concrete_walk_5` (sound id `step_concrete_walk`): trimmed to 14.521-14.801 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +2.0 dB)
  - `player/step_concrete_walk_6` (sound id `step_concrete_walk`): trimmed to 21.717-21.997 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain -3.0 dB)
  - `player/step_concrete_walk_7` (sound id `step_concrete_walk`): trimmed to 24.109-24.309 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +1.2 dB)
  - `player/step_concrete_walk_8` (sound id `step_concrete_walk`): trimmed to 27.773-28.053 s; 10 ms fade-in / 60 ms fade-out; mono; peak normalized to -6 dBFS (gain +1.5 dB)

### "Footsteps on Metal" by IENBA

- Source: https://freesound.org/people/IENBA/sounds/698697/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Denoised by the author.
- Used for:
  - `player/step_metal_stair_1` (sound id `step_metal_stair`): trimmed to 1.5-2.14 s; 10 ms fade-in / 150 ms fade-out; mono; peak normalized to -6 dBFS (gain +0.0 dB)
  - `player/step_metal_stair_2` (sound id `step_metal_stair`): trimmed to 2.996-3.9 s; 10 ms fade-in / 150 ms fade-out; mono; peak normalized to -6 dBFS (gain -2.8 dB)
  - `player/step_metal_stair_3` (sound id `step_metal_stair`): trimmed to 4.518-5.3 s; 10 ms fade-in / 150 ms fade-out; mono; peak normalized to -6 dBFS (gain -2.7 dB)
  - `player/step_metal_stair_4` (sound id `step_metal_stair`): trimmed to 7.478-8.13 s; 10 ms fade-in / 150 ms fade-out; mono; peak normalized to -6 dBFS (gain -1.5 dB)

### "Light switch fluorescent flickering electric bulb BANFF 190107.flac" by TRP

- Source: https://freesound.org/people/TRP/sounds/574100/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `light/flicker_buzz_1` (sound id `flicker_buzz`): trimmed to 1.45-3.05 s; 10 ms fade-in / 30 ms fade-out; mono; peak normalized to -6 dBFS (gain +9.2 dB)
  - `light/flicker_buzz_2` (sound id `flicker_buzz`): trimmed to 3.05-4.75 s; 10 ms fade-in / 30 ms fade-out; mono; peak normalized to -6 dBFS (gain +14.3 dB)
  - `light/flicker_buzz_3` (sound id `flicker_buzz`): trimmed to 7.35-9.65 s; 10 ms fade-in / 30 ms fade-out; mono; peak normalized to -6 dBFS (gain +16.0 dB)
  - `light/flicker_buzz_4` (sound id `flicker_buzz`): trimmed to 16.8-18.7 s; 10 ms fade-in / 30 ms fade-out; mono; peak normalized to -6 dBFS (gain +24.8 dB)

### "Fluorescent lamp start 9.wav" by gilligan_itm

- Source: https://freesound.org/people/gilligan_itm/sounds/145119/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `light/tube_start_1` (sound id `tube_start`): trimmed to 0.25-3.2 s; 10 ms fade-in / 150 ms fade-out; mono; peak normalized to -6 dBFS (gain -5.4 dB)

### "fluorescent light turn on hum buzz various.flac" by kyles

- Source: https://freesound.org/people/kyles/sounds/637546/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `light/tube_start_2` (sound id `tube_start`): trimmed to 29.55-33.5 s; 10 ms fade-in / 150 ms fade-out; mono; peak normalized to -6 dBFS (gain +8.8 dB)

### "Old server turning on and off" by pimstoltz

- Source: https://freesound.org/people/pimstoltz/sounds/520722/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `light/power_down_1` (sound id `power_down`): trimmed to 124.2-132 s; 10 ms fade-in / 500 ms fade-out; mono; peak normalized to -6 dBFS (gain +32.7 dB)

### "fluorescent light switch on off roomy electric hum mono amb +bumps and fly end.wav" by kyles

- Source: https://freesound.org/people/kyles/sounds/452626/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `light/power_down_2` (sound id `power_down`): trimmed to 43-45.17 s; 10 ms fade-in / 150 ms fade-out; mono; peak normalized to -6 dBFS (gain -1.2 dB)

### "Japan fluorescent Overhead ping1 (noise reduction)" by chromakei

- Source: https://freesound.org/people/chromakei/sounds/834109/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Noise reduction was applied by the author.
- Used for:
  - `light/fluorescent_tick_1` (sound id `fluorescent_tick`): trimmed to 0.822-1.06 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -9 dBFS (gain +9.5 dB)
  - `light/fluorescent_tick_2` (sound id `fluorescent_tick`): trimmed to 1.693-2.15 s; 10 ms fade-in / 100 ms fade-out; mono; peak normalized to -9 dBFS (gain +13.6 dB)

### "Fluorescent Light Clicks" by loganzsound

- Source: https://freesound.org/people/loganzsound/sounds/875944/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `light/fluorescent_tick_3` (sound id `fluorescent_tick`): trimmed to 7.765-8.25 s; 10 ms fade-in / 150 ms fade-out; mono; peak normalized to -9 dBFS (gain +14.6 dB)

### "Cassette tape hiss.flac" by TRP

- Source: https://freesound.org/people/TRP/sounds/572531/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/tape_hiss_loop_1` (sound id `tape_hiss_loop`): excerpt 1-16.5 s made into a seamless 14.00 s loop by crossfading the excerpt's 1.5 s tail into its head (equal-power (qsin) crossfade); loudness normalized to -24.0 LUFS integrated (gain -3.7 dB)

### "buttons click pastic.wav" by rsellick

- Source: https://freesound.org/people/rsellick/sounds/545527/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/cam_button_1` (sound id `cam_button`): trimmed to 10.539-10.86 s; 10 ms fade-in / 10 ms fade-out; peak normalized to -6 dBFS (gain +4.9 dB)
  - `cam/cam_button_2` (sound id `cam_button`): trimmed to 11.644-11.97 s; 10 ms fade-in / 10 ms fade-out; peak normalized to -6 dBFS (gain +3.4 dB)

### "Casio AS-51R Cassette Player Play Button" by OneKellyOrdered

- Source: https://freesound.org/people/OneKellyOrdered/sounds/624637/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/cam_button_3` (sound id `cam_button`): trimmed to 4.34-4.62 s; 10 ms fade-in / 10 ms fade-out; mono; peak normalized to -6 dBFS (gain -1.5 dB)

### "Small Toggle Switch" by loganzsound

- Source: https://freesound.org/people/loganzsound/sounds/877305/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/cam_light_on_1` (sound id `cam_light_on`): trimmed to 0.594-0.8 s; 10 ms fade-in / 30 ms fade-out; mono; peak normalized to -6 dBFS (gain +8.5 dB)
  - `cam/cam_light_off_1` (sound id `cam_light_off`): trimmed to 0.841-1 s; 10 ms fade-in / 30 ms fade-out; mono; peak normalized to -6 dBFS (gain +10.7 dB)

### "VHS Rewind/Forward and Eject" by lucaslima

- Source: https://freesound.org/people/lucaslima/sounds/339521/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/tape_rewind_1` (sound id `tape_rewind`): excerpts 23.2-27 s + 31.6-34.6 s joined with a 400 ms crossfade; 50 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +8.9 dB)

### "Panasonic PV-V4020 Insert" by spottieleonard

- Source: https://freesound.org/people/spottieleonard/sounds/698643/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/vcr_insert_1` (sound id `vcr_insert`): trimmed to 0.28-2.9 s; 10 ms fade-in / 300 ms fade-out; mono; peak normalized to -6 dBFS (gain -5.0 dB)

### "ELECBuzz_TV Static_ODIMog_OWISFX" by OMogadime

- Source: https://freesound.org/people/OMogadime/sounds/766740/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/static_burst_1` (sound id `static_burst`): trimmed to 2-2.7 s; 10 ms fade-in / 10 ms fade-out; peak normalized to -6 dBFS (gain +30.5 dB)

### "Digital Static from TV" by HotSoundsGuy

- Source: https://freesound.org/people/HotSoundsGuy/sounds/826949/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/static_burst_2` (sound id `static_burst`): trimmed to 4-4.6 s; 10 ms fade-in / 10 ms fade-out; mono; peak normalized to -6 dBFS (gain +19.4 dB)

### "Radio static" by LukaCafuka

- Source: https://freesound.org/people/LukaCafuka/sounds/760335/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/radio_static_1` (sound id `radio_static`): 4-5.1 s of this recording followed by 0-0.24 s of "Radio Sign Off / Squelch" by JovianSounds (CC0 1.0), joined with a 20 ms crossfade; 10 ms fade-in / 10 ms fade-out; mono; peak normalized to -6 dBFS (gain -3.6 dB)

### "Radio Sign Off / Squelch" by JovianSounds

- Source: https://freesound.org/people/JovianSounds/sounds/524205/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/radio_static_1` (sound id `radio_static`): 4-5.1 s of "Radio static" by LukaCafuka (CC0 1.0) followed by 0-0.24 s of this recording, joined with a 20 ms crossfade; 10 ms fade-in / 10 ms fade-out; mono; peak normalized to -6 dBFS (gain -3.6 dB)

### "Walkie_Talkie_Static.aif" by crcavol

- Source: https://freesound.org/people/crcavol/sounds/154654/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/radio_static_2` (sound id `radio_static`): 1.8-3.2 s of this recording followed by 0-0.43 s of "Walkie-talkie end of transmission" by LukaCafuka (CC0 1.0), joined with a 20 ms crossfade; 10 ms fade-in / 10 ms fade-out; mono; peak normalized to -6 dBFS (gain -5.7 dB)

### "Walkie-talkie end of transmission" by LukaCafuka

- Source: https://freesound.org/people/LukaCafuka/sounds/760245/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `cam/radio_static_2` (sound id `radio_static`): 1.8-3.2 s of "Walkie_Talkie_Static.aif" by crcavol (CC0 1.0) followed by 0-0.43 s of this recording, joined with a 20 ms crossfade; 10 ms fade-in / 10 ms fade-out; mono; peak normalized to -6 dBFS (gain -5.7 dB)

### "Monster screams.wav" by gpag1

- Source: https://freesound.org/people/gpag1/sounds/391552/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The author's own voice, processed by the author (includes some reverb).
- Used for:
  - `entity/entity_howl_far_1` (sound id `entity_howl_far`): trimmed to 22.3-29.9 s; 10 ms fade-in / 300 ms fade-out; mono; peak normalized to -1 dBFS (gain -0.5 dB)
  - `entity/entity_howl_far_2` (sound id `entity_howl_far`): trimmed to 46.85-54.6 s; 10 ms fade-in / 300 ms fade-out; mono; peak normalized to -1 dBFS (gain +0.2 dB)
  - `entity/entity_howl_far_3` (sound id `entity_howl_far`): trimmed to 10.2-17.3 s; 10 ms fade-in / 300 ms fade-out; mono; peak normalized to -1 dBFS (gain -0.4 dB)

### "death rattle - sound samples" by Moss___6

- Source: https://freesound.org/people/Moss___6/sounds/830016/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `entity/entity_rattle_1` (sound id `entity_rattle`): trimmed to 0.3-2.8 s; 50 ms fade-in / 100 ms fade-out; mono; peak normalized to -3 dBFS (gain -2.1 dB)
  - `entity/entity_rattle_2` (sound id `entity_rattle`): trimmed to 8-10.6 s; 50 ms fade-in / 100 ms fade-out; mono; peak normalized to -3 dBFS (gain +1.9 dB)
  - `entity/entity_rattle_3` (sound id `entity_rattle`): trimmed to 23.6-26.4 s; 50 ms fade-in / 100 ms fade-out; mono; peak normalized to -3 dBFS (gain +2.0 dB)

### "insectoid monster clicking" by LucasDuff

- Source: https://freesound.org/people/LucasDuff/sounds/467700/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Voice foley with pitch and speed effects applied by the author.
- Used for:
  - `entity/crawler_click_1` (sound id `crawler_click`): trimmed to 0.25-1.085 s; 10 ms fade-in / 20 ms fade-out; mono; peak normalized to -6 dBFS (gain -2.6 dB)
  - `entity/crawler_click_2` (sound id `crawler_click`): trimmed to 1.09-1.825 s; 10 ms fade-in / 20 ms fade-out; mono; peak normalized to -6 dBFS (gain -3.5 dB)
  - `entity/crawler_click_3` (sound id `crawler_click`): trimmed to 1.83-2.865 s; 10 ms fade-in / 20 ms fade-out; mono; peak normalized to -6 dBFS (gain -3.1 dB)
  - `entity/crawler_click_4` (sound id `crawler_click`): trimmed to 3.35-4.5 s; 10 ms fade-in / 20 ms fade-out; mono; peak normalized to -6 dBFS (gain -2.0 dB)

### "220331 Metal door, crash push, open close, VideoNTG, BIBT" by TRP

- Source: https://freesound.org/people/TRP/sounds/717559/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `door/door_metal_open_1` (sound id `door_metal_open`): trimmed to 0.03-2 s; 10 ms fade-in / 150 ms fade-out; mono; peak normalized to -3 dBFS (gain -0.8 dB)

### "stairwelldoorsandpanicbar.aiff" by klangfabrik

- Source: https://freesound.org/people/klangfabrik/sounds/155752/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `door/door_metal_close_1` (sound id `door_metal_close`): trimmed to 18.35-20.9 s; 10 ms fade-in / 300 ms fade-out; mono; peak normalized to -3 dBFS (gain -0.6 dB)
  - `door/door_metal_close_2` (sound id `door_metal_close`): trimmed to 8.15-10.4 s; 10 ms fade-in / 300 ms fade-out; mono; peak normalized to -3 dBFS (gain +1.8 dB)

### "stairwell door-panic bar and slam.wav" by klangfabrik

- Source: https://freesound.org/people/klangfabrik/sounds/341176/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `door/door_slam_1` (sound id `door_slam`): trimmed to 6.2-8.4 s; 10 ms fade-in / 300 ms fade-out; mono; peak normalized to -1 dBFS (gain +1.6 dB)

### "Door slam in stair well.wav" by clivew

- Source: https://freesound.org/people/clivew/sounds/491118/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `door/door_slam_2` (sound id `door_slam`): trimmed to 1.6-3.6 s; 10 ms fade-in / 500 ms fade-out; mono; peak normalized to -1 dBFS (gain +2.7 dB)

### "Foley_Door_Wood_Handle_Metal_Locked_Sequence_Stereo" by Nox_Sound

- Source: https://freesound.org/people/Nox_Sound/sounds/768656/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `door/door_locked_rattle_1` (sound id `door_locked_rattle`): trimmed to 2.95-6.5 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -3 dBFS (gain +2.6 dB)

### "doorknob rattle" by DrFahrts

- Source: https://freesound.org/people/DrFahrts/sounds/727791/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `door/door_locked_rattle_2` (sound id `door_locked_rattle`): trimmed to 11.4-12.9 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -3 dBFS (gain +3.6 dB)

### "door metal institutional push bar open close.flac" by kyles

- Source: https://freesound.org/people/kyles/sounds/637479/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `door/door_pushbar_1` (sound id `door_pushbar`): trimmed to 0-1.2 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -3 dBFS (gain +7.0 dB)

### "Hyacinthe_door with push bar_edited.wav" by launchsite

- Source: https://freesound.org/people/launchsite/sounds/557348/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `door/door_pushbar_2` (sound id `door_pushbar`): trimmed to 0.8-2.75 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -3 dBFS (gain +3.1 dB)

### "Dark  Trailer Impact Sound Effect 002" by AudioPapkin

- Source: https://freesound.org/people/AudioPapkin/sounds/827560/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A layered impact the author built from their own field recordings and processed in a DAW.
- Used for:
  - `misc/stinger_1` (sound id `stinger`): trimmed to 7.55-17.5 s; 10 ms fade-in / 2000 ms fade-out; mono; peak normalized to -1 dBFS (gain -0.7 dB)

### "Big stereo metal hit" by LPA134

- Source: https://freesound.org/people/LPA134/sounds/329515/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `misc/stinger_2` (sound id `stinger`): trimmed to 0-3.27 s; 10 ms fade-in / 500 ms fade-out; mono; peak normalized to -1 dBFS (gain +5.4 dB)

### "BowedCymbal_1.wav" by ceich93

- Source: https://freesound.org/people/ceich93/sounds/333064/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A bowed crash cymbal; the author notes "some processing".
- Used for:
  - `misc/stinger_3` (sound id `stinger`): trimmed to 0-7 s; 10 ms fade-in / 1500 ms fade-out; mono; peak normalized to -1 dBFS (gain +3.8 dB)

### "semi-distant muffled metal banging clatter.wav" by vestibule-door

- Source: https://freesound.org/people/vestibule-door/sounds/669702/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `misc/distant_bang_1` (sound id `distant_bang`): trimmed to 3.2-4 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -3 dBFS (gain +29.6 dB)
  - `misc/distant_bang_2` (sound id `distant_bang`): trimmed to 4.06-4.95 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -3 dBFS (gain +28.1 dB)
  - `misc/distant_bang_3` (sound id `distant_bang`): trimmed to 5.12-6.05 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -3 dBFS (gain +29.2 dB)
  - `misc/distant_bang_4` (sound id `distant_bang`): trimmed to 7.96-8.8 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -3 dBFS (gain +30.2 dB)

### "Foley_Object_Metal_Oven_Creaks_Mono.wav" by Nox_Sound

- Source: https://freesound.org/people/Nox_Sound/sounds/585734/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `misc/creak_1` (sound id `creak`): trimmed to 15.48-18.2 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -6 dBFS (gain -4.5 dB)
  - `misc/creak_2` (sound id `creak`): trimmed to 31-32.45 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -6 dBFS (gain +0.6 dB)
  - `misc/creak_3` (sound id `creak`): trimmed to 32.9-35.35 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -6 dBFS (gain +0.8 dB)

### "bodyfall on carpet.wav" by kooust

- Source: https://freesound.org/people/kooust/sounds/455536/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `misc/thud_body_1` (sound id `thud_body`): trimmed to 2.7-3.6 s; 10 ms fade-in / 80 ms fade-out; mono; peak normalized to -3 dBFS (gain -0.2 dB)

### "Picking up one paper.wav" by usamah

- Source: https://freesound.org/people/usamah/sounds/463689/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `misc/paper_pickup_1` (sound id `paper_pickup`): trimmed to 1.88-2.75 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +6.5 dB)
  - `misc/paper_pickup_2` (sound id `paper_pickup`): trimmed to 4.12-5 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -6 dBFS (gain +1.0 dB)

### "Foley_Clothes_Jacket_Whoosh_Sequence_Stereo.wav" by Nox_Sound

- Source: https://freesound.org/people/Nox_Sound/sounds/495390/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `misc/whoosh_noclip_1` (sound id `whoosh_noclip`): trimmed to 0-0.95 s; 10 ms fade-in / 50 ms fade-out; mono; peak normalized to -3 dBFS (gain +2.4 dB)

### "Fearing Hello" by qubodup

- Source: https://freesound.org/people/qubodup/sounds/50940/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `voice/voice_hello_1` (sound id `voice_hello`): trimmed to 14.3-15.4 s; 20 ms fade-in / 50 ms fade-out; mono; peak normalized to -3 dBFS (gain +16.7 dB)

### "Hello.wav" by pyro13djt

- Source: https://freesound.org/people/pyro13djt/sounds/332130/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `voice/voice_hello_3` (sound id `voice_hello`): trimmed to 18.8-19.95 s; 20 ms fade-in / 50 ms fade-out; mono; peak normalized to -3 dBFS (gain +10.7 dB)

### "Asking For help" by TyrantTim

- Source: https://freesound.org/people/TyrantTim/sounds/814235/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `voice/voice_help_1` (sound id `voice_help`): trimmed to 0-6.6 s; 20 ms fade-in / 50 ms fade-out; mono; peak normalized to -3 dBFS (gain +8.2 dB)

### "Four_Voices_Whispering_2.wav" by geoneo0

- Source: https://freesound.org/people/geoneo0/sounds/193811/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `voice/voice_whisper_1` (sound id `voice_whisper`): trimmed to 2-6 s; 150 ms fade-in / 250 ms fade-out; mono; peak normalized to -6 dBFS (gain +2.1 dB)

## Beacon sounds (Tape 1 v2: the radio, the TV, the fridge, the phone)

Every file below is an edited excerpt of a real recording downloaded from [Freesound](https://freesound.org)
(the HQ MP3 preview of each sound). Nothing was synthesized or generated. The license of each recording was
checked on its own Freesound page. Editing used ffmpeg only, following the conventions in AUDIO_CREDITS.md:
trim, resample to 44.1 kHz, mono, fades (one-shots), seamless loops made by crossfading the excerpt's tail into
its head, linear gain to a peak or integrated-loudness target, MP3 encode (LAME VBR `-q:a 3`). No EQ, reverb,
pitch shift, time stretch, noise reduction, compression/limiting or other effects were added.

### Public domain (CC0 1.0)

#### "static obscured voices 570 kHz.wav" by cognito perceptu

- Source: https://freesound.org/people/cognito%20perceptu/sounds/117140/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: AM band around 570 kHz between stations: static with talk-radio voices too faint and broken up to follow.
- Used for:
  - `beacon/camp_radio_1` (sound id `camp_radio`): excerpt 0.2-24.463 s made into a seamless 22.26 s loop by crossfading the excerpt's 2 s tail into its head (equal-power (qsin) crossfade); resampled to 44.1 kHz; downmixed to mono; loudness normalized to -20.0 LUFS integrated (gain -2.3 dB)

#### "Muffled News Program" by milcahrawr

- Source: https://freesound.org/people/milcahrawr/sounds/735844/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The author made this from public-domain news footage (not named on the page) and muffled it themselves (low-pass, nothing above about 1 kHz), so it sounds like a TV heard through a wall.
- Used for:
  - `beacon/tv_programme_1` (sound id `tv_programme`): excerpt 66.75-95.5 s made into a seamless 27.85 s loop by crossfading the excerpt's 0.9 s tail into its head (equal-power (qsin) crossfade); both ends of the excerpt lie in pauses between sentences, so the crossfade joins two pauses; resampled to 44.1 kHz; downmixed to mono; loudness normalized to -20.0 LUFS integrated (gain +2.0 dB)

#### "Muffled Game Show #1" by milcahrawr

- Source: https://freesound.org/people/milcahrawr/sounds/875352/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The author's own recording of a game show they took part in on a cruise ship, muffled by the author in Audacity (low-pass, nothing above about 1 kHz).
- Used for:
  - `beacon/tv_programme_2` (sound id `tv_programme`): excerpt 213.6-247 s made into a seamless 32.70 s loop by crossfading the excerpt's 0.7 s tail into its head (equal-power (qsin) crossfade); both ends of the excerpt lie in pauses between sentences, so the crossfade joins two pauses; resampled to 44.1 kHz; mono source; loudness normalized to -20.0 LUFS integrated (gain -2.2 dB)

#### "ussr_fridge_zil_compressor_01a_full.wav" by Ambiabstract

- Source: https://freesound.org/people/Ambiabstract/sounds/703671/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `beacon/fridge_hum_1` (sound id `fridge_hum`): excerpt 120-149.813 s made into a seamless 27.81 s loop by crossfading the excerpt's 2 s tail into its head (linear (tri, used because the hum is strongly correlated across the seam) crossfade); end point fine-tuned (moved 0.187 s earlier) for the best waveform match with the head; resampled to 44.1 kHz; mono source; loudness normalized to -20.0 LUFS integrated (gain +3.1 dB)

#### "Old Fridge" by karlis.stigis

- Source: https://freesound.org/people/karlis.stigis/sounds/168641/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `beacon/fridge_hum_2` (sound id `fridge_hum`): excerpt 86.5-118.464 s made into a seamless 29.96 s loop by crossfading the excerpt's 2 s tail into its head (linear (tri, used because the hum is strongly correlated across the seam) crossfade); end point fine-tuned (moved 0.036 s earlier) for the best waveform match with the head; resampled to 44.1 kHz; mono source; loudness normalized to -20.0 LUFS integrated (gain -3.6 dB)

#### "Old Rotary Phone Ringing - Western Electric Bell 500 phone" by mycompasstv

- Source: https://freesound.org/people/mycompasstv/sounds/456433/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The original upload is a 128 kbps MP3.
- Used for:
  - `beacon/phone_ring_1` (sound id `phone_ring`): trimmed to 7.1-16.6 s; 10 ms fade-in / 800 ms fade-out; resampled to 44.1 kHz; downmixed to mono; peak normalized to -1 dBFS (gain +0.1 dB)

#### "Ringtone: Kitchen phone (take 1)" by knufds

- Source: https://freesound.org/people/knufds/sounds/345812/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Wall-mounted 1960s Western Electric phone recorded in place; the author spaced the two rings to match a landline ring cadence.
- Used for:
  - `beacon/phone_ring_2` (sound id `phone_ring`): trimmed to 0-10.2 s; 5 ms fade-in / 500 ms fade-out; resampled to 44.1 kHz; mono source; peak normalized to -1 dBFS (gain +5.5 dB)

#### "Foley_Phone_Old_PickUp_HangUp_Mono.wav" by Nox_Sound

- Source: https://freesound.org/people/Nox_Sound/sounds/559475/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `beacon/phone_pickup_1` (sound id `phone_pickup`): trimmed to 0.9-1.5 s; 5 ms fade-in / 60 ms fade-out; resampled to 44.1 kHz; mono source; peak normalized to -1 dBFS (gain +4.8 dB)
  - `beacon/phone_pickup_2` (sound id `phone_pickup`): trimmed to 1.92-2.5 s; 5 ms fade-in / 60 ms fade-out; resampled to 44.1 kHz; mono source; peak normalized to -1 dBFS (gain +8.2 dB)

#### "VCR Stop and Eject" by matrixx2k

- Source: https://freesound.org/people/matrixx2k/sounds/745242/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `beacon/vcr_play_1` (sound id `vcr_play`): trimmed to 0-7.12 s; 5 ms fade-in / 80 ms fade-out; resampled to 44.1 kHz; mono source; peak normalized to -1 dBFS (gain -0.6 dB)

#### "Panasonic PV-V4020 Eject" by spottieleonard

- Source: https://freesound.org/people/spottieleonard/sounds/698644/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Same VCR model as `cam/vcr_insert_1`.
- Used for:
  - `beacon/vcr_play_2` (sound id `vcr_play`): trimmed to 0.25-3.8 s; 30 ms fade-in / 300 ms fade-out; resampled to 44.1 kHz; mono source; peak normalized to -1 dBFS (gain +0.2 dB)

#### "CRT TV turn on and off" by Sanderboah

- Source: https://freesound.org/people/Sanderboah/sounds/838726/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Panasonic PV-M2047 set.
- Used for:
  - `beacon/crt_on_1` (sound id `crt_on`): trimmed to 1.15-6.6 s; 10 ms fade-in / 1500 ms fade-out; resampled to 44.1 kHz; mono source; peak normalized to -1 dBFS (gain +5.6 dB)

#### "CRT TV Switches On" by Fission9

- Source: https://freesound.org/people/Fission9/sounds/693860/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Edited in Audacity by the author (two takes; the first was used).
- Used for:
  - `beacon/crt_on_2` (sound id `crt_on`): trimmed to 0.1-6.3 s; 10 ms fade-in / 800 ms fade-out; resampled to 44.1 kHz; downmixed to mono; peak normalized to -1 dBFS (gain +1.5 dB)

#### "CRT TV Whine" by Fission9

- Source: https://freesound.org/people/Fission9/sounds/693863/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Boosted by the author. The whine is the 15.6 kHz line frequency of a 14-inch PAL set and is inaudible to many adults. Only the left channel was used because the two channels are partly out of phase.
- Used for:
  - `beacon/crt_whine_1` (sound id `crt_whine`): excerpt 0.3-16.59 s made into a seamless 15.29 s loop by crossfading the excerpt's 1 s tail into its head (equal-power (qsin) crossfade); end point fine-tuned (moved 0.010 s earlier) for the best waveform match with the head; resampled to 44.1 kHz; left channel only (the source's channels are partly out of phase); loudness normalized to -20.0 LUFS integrated (gain -6.0 dB)

#### "Water dripping in a bucket_CsG.wav" by csaszi

- Source: https://freesound.org/people/csaszi/sounds/350277/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `beacon/drip_single_1` (sound id `drip_single`): trimmed to 9.7-10.48 s; 5 ms fade-in / 200 ms fade-out; resampled to 44.1 kHz; mono source; peak normalized to -1 dBFS (gain +5.7 dB)
  - `beacon/drip_single_2` (sound id `drip_single`): trimmed to 24.25-25.03 s; 5 ms fade-in / 200 ms fade-out; resampled to 44.1 kHz; mono source; peak normalized to -1 dBFS (gain +20.3 dB)
  - `beacon/drip_single_3` (sound id `drip_single`): trimmed to 33.92-34.7 s; 5 ms fade-in / 200 ms fade-out; resampled to 44.1 kHz; mono source; peak normalized to -1 dBFS (gain +16.4 dB)
  - `beacon/drip_single_4` (sound id `drip_single`): trimmed to 62.975-63.755 s; 5 ms fade-in / 200 ms fade-out; resampled to 44.1 kHz; mono source; peak normalized to -1 dBFS (gain +7.5 dB)
  - `beacon/drip_single_5` (sound id `drip_single`): trimmed to 82.355-83.135 s; 5 ms fade-in / 200 ms fade-out; resampled to 44.1 kHz; mono source; peak normalized to -1 dBFS (gain +18.6 dB)

#### "Kicking_a_paint_bucket_1" by TheGreenEyedGhost

- Source: https://freesound.org/people/TheGreenEyedGhost/sounds/707785/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Handling noise and gaps between takes removed by the author.
- Used for:
  - `beacon/bucket_kick_1` (sound id `bucket_kick`): trimmed to 7.62-9.7 s; 5 ms fade-in / 200 ms fade-out; resampled to 44.1 kHz; downmixed to mono; peak normalized to -1 dBFS (gain +9.6 dB)
  - `beacon/bucket_kick_2` (sound id `bucket_kick`): trimmed to 0.12-2.9 s; 5 ms fade-in / 300 ms fade-out; resampled to 44.1 kHz; downmixed to mono; peak normalized to -1 dBFS (gain +19.7 dB)

#### "plastic bucket drop.wav" by N.A.N.I.

- Source: https://freesound.org/people/N.A.N.I./sounds/128618/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `beacon/bucket_kick_3` (sound id `bucket_kick`): trimmed to 4.45-5.7 s; 5 ms fade-in / 200 ms fade-out; resampled to 44.1 kHz; downmixed to mono; peak normalized to -1 dBFS (gain +3.2 dB)

## Ambient building noises (Tape 1 v2)

Every file below is an edited excerpt of a real recording downloaded from [Freesound](https://freesound.org)
(the HQ MP3 preview of each sound). Nothing was synthesized or generated. The license of each recording was
checked on its own Freesound page. Editing used ffmpeg only: trim, resample to 44.1 kHz (where the preview
was 48 kHz), mono (average of both channels, or one channel where noted), 10 ms linear fade-in and 30-80 ms
linear fade-out, linear gain so that the decoded MP3 peaks at -6 dBFS (within 0.2 dB; for a few files the
gain was trimmed after a first encode because MP3 coding moved the peak, and the gain listed is the one
applied), MP3 encode (LAME VBR `-q:a 3`). No EQ, reverb, pitch shift, time stretch, noise reduction,
compression/limiting or other effects were added. Excerpt times are positions in the preview as decoded by
ffmpeg. Some recordings are stand-ins for the exact thing a sound id names (for example a vent cover for a
ceiling tile); the Note of each such entry says so.

### Public domain (CC0 1.0)

#### "Radiator.wav" by dBMockingbird

- Source: https://freesound.org/people/dBMockingbird/sounds/689883/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A 15-minute recording of a steam radiator gurgling and clanking (Rode NT3 mics, Zoom H6). Each excerpt is one clank of the radiator and its pipes (the first has a smaller second tick 0.27 s later); the radiator's faint gurgle is audible underneath.
- Used for:
  - `amb/pipe_knock_1` (sound id `pipe_knock`): trimmed to 298.53-299 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain -0.03 dB)
  - `amb/pipe_knock_2` (sound id `pipe_knock`): trimmed to 103.215-103.65 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain +0.47 dB)
  - `amb/pipe_knock_3` (sound id `pipe_knock`): trimmed to 744.385-744.8 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain +0.25 dB)

#### "Radiator - Fills up with water" by flood-mix

- Source: https://freesound.org/people/flood-mix/sounds/413478/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A radiator filling up with water. The excerpt is one knock with its short metallic ring, over faint water gurgle, with a small water pop near the end.
- Used for:
  - `amb/pipe_knock_4` (sound id `pipe_knock`): trimmed to 61.197-61.56 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain -4.35 dB)

#### "metal-thud.wav" by CaptainYulef

- Source: https://freesound.org/people/CaptainYulef/sounds/638613/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The author lightly slapped a metal air vent. Used as a stand-in for a duct popping on its own: no recording of a duct's thermal-expansion pop with usable quality was found.
- Used for:
  - `amb/duct_pop_1` (sound id `duct_pop`): trimmed to 0-0.8 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain -1.26 dB)

#### "Heater Vent Hit Lower Part" by Ev-Dawg

- Source: https://freesound.org/people/Ev-Dawg/sounds/336355/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A home heater duct hit with a fist (the lower duct). Used as a stand-in for a duct popping on its own.
- Used for:
  - `amb/duct_pop_2` (sound id `duct_pop`): trimmed to 0.02-0.745 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain -2.29 dB)

#### "Heater Vent Hit Higher Part.wav" by Ev-Dawg

- Source: https://freesound.org/people/Ev-Dawg/sounds/336356/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A home heater duct hit with a fist (the higher, ceiling duct). Used as a stand-in for a duct popping on its own.
- Used for:
  - `amb/duct_pop_3` (sound id `duct_pop`): trimmed to 0.019-0.77 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain -5.96 dB)

#### "Vent Removal" by ME_Studios_Official

- Source: https://freesound.org/people/ME_Studios_Official/sounds/649765/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A vent cover being taken off and set aside. Used as a stand-in for a ceiling tile or loose panel shifting: no usable recording of a suspended ceiling tile moving was found. The original upload is a 128 kbps MP3.
- Used for:
  - `amb/tile_shift_1` (sound id `tile_shift`): trimmed to 1.098-1.56 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain -5.03 dB)
  - `amb/tile_shift_2` (sound id `tile_shift`): trimmed to 2.896-3.8 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +10.46 dB)

#### "Plastic Metal Bang Bass" by qubodup

- Source: https://freesound.org/people/qubodup/sounds/822566/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A plastic cover snapping into place in a hole in a metal panel (part of a washer, per the author), recorded in a kitchen; split from a stereo recording, normalized and trimmed by the author in Audacity (the clip starts on the impact). Used as a stand-in for a ceiling tile or panel settling into its frame.
- Used for:
  - `amb/tile_shift_3` (sound id `tile_shift`): trimmed to 0-0.42 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain -5.57 dB)

#### "dragging chair on concrete floor, wide room 05" by funkysandwich

- Source: https://freesound.org/people/funkysandwich/sounds/871017/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A chair dragged along a concrete floor in a storage shed/warehouse-type building.
- Used for:
  - `amb/chair_scrape_1` (sound id `chair_scrape`): trimmed to 0.036-1.55 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain +1.41 dB)

#### "There's someone upstairs" by lreeve

- Source: https://freesound.org/people/lreeve/sounds/874901/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Movement upstairs, recorded through the ceiling. `amb/chair_scrape_2` and `amb/chair_scrape_3` are furniture being dragged across the floor upstairs (the author does not say what was dragged); `amb/thud_far_1` to `amb/thud_far_3` are single thuds of things set down or dropped upstairs.
- Used for:
  - `amb/chair_scrape_2` (sound id `chair_scrape`): trimmed to 88.684-89.85 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +11.68 dB)
  - `amb/chair_scrape_3` (sound id `chair_scrape`): trimmed to 107.947-109.7 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +11.81 dB)
  - `amb/thud_far_1` (sound id `thud_far`): trimmed to 26.472-27.35 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +9.25 dB)
  - `amb/thud_far_2` (sound id `thud_far`): trimmed to 70.206-70.95 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +7.70 dB)
  - `amb/thud_far_3` (sound id `thud_far`): trimmed to 142.111-142.68 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +7.60 dB)

#### "Distant Door Open & Close.wav" by B.Harkins

- Source: https://freesound.org/people/B.Harkins/sounds/683700/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A wooden door with a clanky handle, recorded from a distance, opened and closed three times (normal, soft, slammed); the first (normal) and second (soft) closes were used. The recording is very quiet (peaks around -46 dBFS), so the gain is large and the room's background hiss is raised with it.
- Used for:
  - `amb/door_far_1` (sound id `door_far`): trimmed to 3.658-4.75 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +40.93 dB)
  - `amb/door_far_2` (sound id `door_far`): trimmed to 13.622-14.15 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +39.67 dB)

#### "door close distant 1.wav" by IanStarGem

- Source: https://freesound.org/people/IanStarGem/sounds/478076/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: An old sliding door closing in an empty house; real room acoustics, no reverb added by the author. Only the left channel was used: the two channels of the author's high-separation stereo microphones are slightly anti-correlated (about -0.17 during the event), so a mono sum would partly cancel.
- Used for:
  - `amb/door_far_3` (sound id `door_far`): trimmed to 1.744-3.4 s; 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); left channel only; peak normalized to -6 dBFS (gain -3.46 dB)

#### "Contactor/motor overload relay noises" by tt_runscript

- Source: https://freesound.org/people/tt_runscript/sounds/807384/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A Siemens 90 A contactor opening and closing, switched with the buttons of its overload relay. The excerpts are two of the loud contactor clunks. The original upload is an M4A (AAC) file.
- Used for:
  - `amb/relay_click_1` (sound id `relay_click`): trimmed to 34.322-34.7 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain -4.97 dB)
  - `amb/relay_click_2` (sound id `relay_click`): trimmed to 38.929-39.33 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain -4.95 dB)

#### "rotary_swich_relay.wav" by xdrav

- Source: https://freesound.org/people/xdrav/sounds/112844/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A rotary switch in a boiler room switching a relay (double click), recorded from about 1.5 m, with the boiler room's quiet background noise.
- Used for:
  - `amb/relay_click_3` (sound id `relay_click`): trimmed to 1.473-1.85 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain +2.38 dB)

#### "switch big breaker metal click on, off.flac" by kyles

- Source: https://freesound.org/people/kyles/sounds/451933/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A big metal breaker switch; the "on" click was used.
- Used for:
  - `amb/relay_click_4` (sound id `relay_click`): trimmed to 0.189-0.62 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain -3.70 dB)

#### "Door Knocks.wav" by CapsLok

- Source: https://freesound.org/people/CapsLok/sounds/181923/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Muffled knocks on a door (AKG C214). Door knocks used for knocks on a wall: dull wood knocks, no street or outdoor sound.
- Used for:
  - `amb/wall_knock_1` (sound id `wall_knock`): trimmed to 2.968-3.8 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain -3.90 dB)
  - `amb/wall_knock_2` (sound id `wall_knock`): trimmed to 14.776-15.55 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain -5.16 dB)

#### "door-knock-open-wooden_Distant.wav" by ragamuffin

- Source: https://freesound.org/people/ragamuffin/sounds/186517/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Knocking on a door inside a house, recorded from about 10 m. The large gain also raises the recording's low background hum.
- Used for:
  - `amb/wall_knock_3` (sound id `wall_knock`): trimmed to 5.697-6.55 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +19.87 dB)
  - `amb/wall_knock_4` (sound id `wall_knock`): trimmed to 8.167-8.86 s; 10 ms fade-in / 50 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +21.40 dB)

#### "Noisy Neighbours_Renovation works (dropping and dragging objects).wav" by KaleidacousticsAudio

- Source: https://freesound.org/people/KaleidacousticsAudio/sounds/630413/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Renovation work in the apartment upstairs (X/Y stereo, Zoom H5); the excerpt is one object dropped on the floor.
- Used for:
  - `amb/thud_far_4` (sound id `thud_far`): trimmed to 8.117-8.72 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +19.41 dB)


## Lower rooms, house and pool (Tape 1 v2)

Every file below is an edited excerpt of a real recording downloaded from [Freesound](https://freesound.org)
(the HQ MP3 preview of each sound). Nothing was synthesized or generated. The license of each recording was
checked on its own Freesound page. Editing used ffmpeg only: trim, resample to 44.1 kHz (where the preview
was 48 kHz), mono (average of both channels, or the single channel of a mono preview), 10 ms linear fade-in
and 50-80 ms linear fade-out on one-shots, a crossfade of the excerpt's end into its start for the two loops
(no fades on loops), linear gain so that the decoded MP3 peaks at -6 dBFS (within 0.2 dB; for a few files the
gain was trimmed after a first encode because MP3 coding moved the peak, and the gain listed is the one
applied), MP3 encode (LAME VBR `-q:a 3`). No EQ, reverb, pitch shift, time stretch, noise reduction,
compression/limiting or other effects were added. Excerpt times are positions in the preview as decoded by
ffmpeg. Some recordings are stand-ins for the exact thing a sound id names (for example bathroom tiles for
a pool deck, or a sow for a horse); the Note of each such entry says so.

### Public domain (CC0 1.0)

#### "Footsteps Walking On Wooden Floor Medium Pace.wav" by ralph.whitehead

- Source: https://freesound.org/people/ralph.whitehead/sounds/565716/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Walking at a medium pace on a wooden floor (the type of wood is not stated), recorded with a Sennheiser MKH 416 into a Tascam DR-100 MKII. The steps are close and dry over a very quiet background. Each excerpt is one step (heel and toe). Both channels of the preview are identical.
- Used for:
  - `player/step_wood_walk_1` (sound id `step_wood_walk`): trimmed to 2.0596-2.4796 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +6.26 dB)
  - `player/step_wood_walk_2` (sound id `step_wood_walk`): trimmed to 3.8706-4.2906 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +7.00 dB)
  - `player/step_wood_walk_3` (sound id `step_wood_walk`): trimmed to 5.1066-5.5266 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +4.44 dB)
  - `player/step_wood_walk_4` (sound id `step_wood_walk`): trimmed to 13.5976-14.0176 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +6.54 dB)
  - `player/step_wood_walk_5` (sound id `step_wood_walk`): trimmed to 22.3126-22.7326 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +5.30 dB)
  - `player/step_wood_walk_6` (sound id `step_wood_walk`): trimmed to 25.3886-25.8086 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +6.44 dB)
  - `player/step_wood_walk_7` (sound id `step_wood_walk`): trimmed to 27.9246-28.3446 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +5.93 dB)
  - `player/step_wood_walk_8` (sound id `step_wood_walk`): trimmed to 42.8796-43.2996 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +6.44 dB)

#### "Footsteps Running On Wooden Floor Fast Pace.wav" by ralph.whitehead

- Source: https://freesound.org/people/ralph.whitehead/sounds/565713/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Running at a fast pace on the same wooden floor, with the same microphone and recorder. Each excerpt is one running step.
- Used for:
  - `player/step_wood_run_1` (sound id `step_wood_run`): trimmed to 4.3296-4.6296 s; 10 ms fade-in / 50 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +5.62 dB)
  - `player/step_wood_run_2` (sound id `step_wood_run`): trimmed to 6.2086-6.5086 s; 10 ms fade-in / 50 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +7.73 dB)
  - `player/step_wood_run_3` (sound id `step_wood_run`): trimmed to 8.4907-8.7907 s; 10 ms fade-in / 50 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +6.38 dB)
  - `player/step_wood_run_4` (sound id `step_wood_run`): trimmed to 11.5256-11.8256 s; 10 ms fade-in / 50 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +6.39 dB)
  - `player/step_wood_run_5` (sound id `step_wood_run`): trimmed to 13.8996-14.1996 s; 10 ms fade-in / 50 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +2.17 dB)
  - `player/step_wood_run_6` (sound id `step_wood_run`): trimmed to 15.0716-15.3716 s; 10 ms fade-in / 50 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +3.27 dB)

#### "basement-stairs.aif" by alienistcog

- Source: https://freesound.org/people/alienistcog/sounds/125292/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The author walking and then running up and down creaky wooden basement stairs, with the microphone on a stand a few feet from the middle of the stairwell. Each excerpt is one step on the stairs. The preview's left channel clips for a moment in the running part (around 61 s), which is not used; the excerpts peak at -9 to -18.5 dBFS.
- Used for:
  - `player/step_wood_stair_1` (sound id `step_wood_stair`): trimmed to 4.6476-5.0676 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain +12.67 dB)
  - `player/step_wood_stair_2` (sound id `step_wood_stair`): trimmed to 5.9147-6.3647 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain +8.82 dB)
  - `player/step_wood_stair_3` (sound id `step_wood_stair`): trimmed to 49.8237-50.2737 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain +3.06 dB)
  - `player/step_wood_stair_4` (sound id `step_wood_stair`): trimmed to 52.0165-52.4665 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain +4.85 dB)
  - `player/step_wood_stair_5` (sound id `step_wood_stair`): trimmed to 53.7176-54.1676 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain +11.57 dB)

#### "ceramic_16a_trekkingshoes_walk.wav" by sturmankin

- Source: https://freesound.org/people/sturmankin/sounds/272151/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Walking on ceramic tiles in trekking shoes, recorded with a Zoom H2 in a bathroom of a house and normalized by the author (same recordist and shoes as the existing concrete steps). Stand-in: a small, dry tiled room, not a big, wet pool deck. No usable CC0 recording of shoe steps on a pool deck was found.
- Used for:
  - `player/step_tile_walk_1` (sound id `step_tile_walk`): trimmed to 2.0666-2.5166 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +3.79 dB)
  - `player/step_tile_walk_2` (sound id `step_tile_walk`): trimmed to 4.6566-5.1066 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +4.51 dB)
  - `player/step_tile_walk_3` (sound id `step_tile_walk`): trimmed to 7.0176-7.4676 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +3.12 dB)
  - `player/step_tile_walk_4` (sound id `step_tile_walk`): trimmed to 12.4846-12.9346 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +6.48 dB)
  - `player/step_tile_walk_5` (sound id `step_tile_walk`): trimmed to 17.1606-17.6106 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +3.56 dB)
  - `player/step_tile_walk_6` (sound id `step_tile_walk`): trimmed to 22.6056-23.0556 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +3.29 dB)

#### "ceramic_16c_trekkingshoes_run.wav" by sturmankin

- Source: https://freesound.org/people/sturmankin/sounds/272122/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Running on ceramic tiles in trekking shoes (same recordist, room and recorder as the walk). Stand-in for steps on a pool deck, as above.
- Used for:
  - `player/step_tile_run_1` (sound id `step_tile_run`): trimmed to 3.1547-3.4547 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain -0.56 dB)
  - `player/step_tile_run_2` (sound id `step_tile_run`): trimmed to 5.1206-5.4206 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain -0.72 dB)
  - `player/step_tile_run_3` (sound id `step_tile_run`): trimmed to 8.6157-8.9157 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +1.73 dB)
  - `player/step_tile_run_4` (sound id `step_tile_run`): trimmed to 15.5247-15.8047 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +1.96 dB)

#### "Wading in Shallow Water.wav" by ryansitz

- Source: https://freesound.org/people/ryansitz/sounds/342932/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Wading through shallow water, lifting the feet out and putting them back in (Zoom H4n with a directional microphone; the author suggests a beach or wetland). Each excerpt is one step. Stand-in: shallow water, not specifically shin-deep water indoors. The preview reaches full scale at 0.26 s, a part not used; the excerpts peak at -2.6 to -8.9 dBFS.
- Used for:
  - `player/step_water_wade_1` (sound id `step_water_wade`): trimmed to 12.4186-13.22 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain -3.44 dB)
  - `player/step_water_wade_2` (sound id `step_water_wade`): trimmed to 13.466-14.255 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +2.93 dB)
  - `player/step_water_wade_3` (sound id `step_water_wade`): trimmed to 16.5906-17.42 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +0.97 dB)
  - `player/step_water_wade_4` (sound id `step_water_wade`): trimmed to 18.8736-19.4 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain -0.59 dB)
  - `player/step_water_wade_5` (sound id `step_water_wade`): trimmed to 24.2716-24.86 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain -1.55 dB)

#### "Pull Chain Light Switch on/off (variations)" by ericnorcross81

- Source: https://freesound.org/people/ericnorcross81/sounds/573222/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A pull-chain light switch pulled on and off, recorded in the basement of a New York City apartment building (on-board X-Y microphone of a Zoom H4n Pro). Each excerpt is one pull: the switch click and the chain's release. The loudest pulls (around 22, 25.5 and 32.8 s) reach full scale in the preview and were not used.
- Used for:
  - `misc/light_pull_1` (sound id `light_pull`): trimmed to 16.657-17.322 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +0.91 dB)
  - `misc/light_pull_2` (sound id `light_pull`): trimmed to 35.045-35.766 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +0.59 dB)
  - `misc/light_pull_3` (sound id `light_pull`): trimmed to 48.4746-49.0946 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +1.51 dB)

#### "light switch wall on off various.flac" by kyles

- Source: https://freesound.org/people/kyles/sounds/455797/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A wall toggle light switch flipped on and off. Each excerpt is one flip.
- Used for:
  - `misc/light_switch_1` (sound id `light_switch`): trimmed to 2.2496-2.5496 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +2.14 dB)
  - `misc/light_switch_2` (sound id `light_switch`): trimmed to 9.8586-10.1586 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +0.30 dB)
  - `misc/light_switch_3` (sound id `light_switch`): trimmed to 19.2286-19.5286 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain -1.82 dB)

#### "tape cassette machine Marantz pmd-222 play stop.wav" by AviZiv

- Source: https://freesound.org/people/AviZiv/sounds/504509/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Play and stop buttons of a Marantz PMD-222 portable cassette recorder (Line Audio CM3 microphone into an RME Fireface UFX; 96 kHz/24-bit original). Each excerpt is one button press with its mechanism clunk.
- Used for:
  - `misc/cassette_button_1` (sound id `cassette_button`): trimmed to 6.146-6.842 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +13.74 dB)
  - `misc/cassette_button_2` (sound id `cassette_button`): trimmed to 9.443-9.963 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +2.95 dB)
  - `misc/cassette_button_4` (sound id `cassette_button`): trimmed to 3.578-4.098 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +2.30 dB)

#### "tape cassette machine Marantz pmd-222 insert eject.wav" by AviZiv

- Source: https://freesound.org/people/AviZiv/sounds/504510/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Cassette insert and eject on the same Marantz PMD-222. The excerpt is one eject press.
- Used for:
  - `misc/cassette_button_3` (sound id `cassette_button`): trimmed to 5.955-6.575 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +4.36 dB)

#### "Angel Fly Fish Reel Slow Wind_2.wav" by paulprit

- Source: https://freesound.org/people/paulprit/sounds/507077/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A Hardy Angel fly-fishing reel winding in line slowly (ratchet clicks). The excerpt starts with the wind and is faded out while the wind goes on.
- Used for:
  - `misc/line_reel_1` (sound id `line_reel`): trimmed to 0.604-2.904 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +2.17 dB)

#### "Angel Fly Fish Reel Medium Wind_1.wav" by paulprit

- Source: https://freesound.org/people/paulprit/sounds/507072/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The same reel winding in line at medium speed. The excerpt starts on a ratchet click in the middle of the wind and runs to its natural end.
- Used for:
  - `misc/line_reel_2` (sound id `line_reel`): trimmed to 4.993-7.56 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +0.60 dB)

#### "Angel Fly Fish Reel Fast Wind_1.wav" by paulprit

- Source: https://freesound.org/people/paulprit/sounds/507068/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The same reel winding in line fast. The excerpt is the whole wind.
- Used for:
  - `misc/line_reel_3` (sound id `line_reel`): trimmed to 0.066-2.25 s; 10 ms fade-in / 60 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain +0.69 dB)

#### "Foldable metal chair falling.wav" by happy_boozer

- Source: https://freesound.org/people/happy_boozer/sounds/411525/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A folding metal chair falling on a hard surface. The author's clip is cut to silence about 1.48 s in; the excerpt ends before that.
- Used for:
  - `misc/chair_crash_1` (sound id `chair_crash`): trimmed to 0.88-1.45 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono; peak normalized to -6 dBFS (gain -3.95 dB)

#### "Novomax hall 01.wav" by johntrap

- Source: https://freesound.org/people/johntrap/sounds/534016/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Chairs falling on the floor of a hall with natural reverb (the chairs' material is not stated). Each excerpt is one chair hitting the floor and clattering.
- Used for:
  - `misc/chair_crash_2` (sound id `chair_crash`): trimmed to 50.17-51.45 s; 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain -0.53 dB)
  - `misc/chair_crash_3` (sound id `chair_crash`): trimmed to 30.669-32.3 s; 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain -0.08 dB)

#### "German Grandfather Clock Tick & Chime x12.wav" by 3bagbrew

- Source: https://freesound.org/people/3bagbrew/sounds/609763/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: An antique German grandfather clock ticking and then striking twelve, recorded from inside the clock. The tick loop uses the ticking before the strike warning. The chime excerpt is the last two strikes with their natural decay, with the ticking audible underneath.
- Used for:
  - `amb/clock_tick_loop_1` (sound id `clock_tick_loop`): excerpt 3.1587-19.3467 s made into a seamless 16.04 s loop by crossfading the excerpt's 0.15 s tail into its head (equal-power (qsin) crossfade); both ends of the excerpt lie in the quiet gap just before a tick, exactly 28 tick intervals (14 tick-tock pairs) apart, so the tick-tock rhythm runs on unchanged across the seam; 44.1 kHz preview (no resampling); downmixed to mono; no fades; peak normalized to -6 dBFS (gain +15.73 dB)
  - `amb/clock_chime_1` (sound id `clock_chime`): trimmed to 53.068-64.7 s; 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono; peak normalized to -6 dBFS (gain -3.67 dB)

#### "Pendulum clock.flac" by janacp

- Source: https://freesound.org/people/janacp/sounds/253997/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The author's 1913 pendulum wall clock (Dexon MC100 condenser microphone, Lexicon Alpha; no processing, per the author). The excerpt is the single strike at one o'clock with its natural decay, ending just before a tick; the ticking is audible underneath. This is a wall clock, not a grandfather clock.
- Used for:
  - `amb/clock_chime_2` (sound id `clock_chime`): trimmed to 122.978-129.39 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +0.19 dB)

#### "Empty swimming pool. Ambient. Water" by ReflektWave

- Source: https://freesound.org/people/ReflektWave/sounds/832010/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A steady recording of water noise at an empty swimming pool (Zoom H1 E), with a steady low hum and no voices or people. The page does not say whether the pool is indoors.
- Used for:
  - `amb/pool_loop_1` (sound id `pool_loop`): excerpt 77-103.9889 s made into a seamless 24.99 s loop by crossfading the excerpt's 2 s tail into its head (equal-power (qsin) crossfade); end point fine-tuned (moved 0.011 s earlier) for the best waveform match with the head; 44.1 kHz preview (no resampling); downmixed to mono; no fades; peak normalized to -6 dBFS (gain +21.81 dB)

#### "Foley_Natural_Water_Jump_Mono.wav" by Nox_Sound

- Source: https://freesound.org/people/Nox_Sound/sounds/585744/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Three jumps into water (the title calls it natural water), recorded with a Tascam DR-05; the author left digital silence between the jumps. Each excerpt is one jump: the entry splash and the water settling. The page does not say where it was recorded; it is not stated to be a pool.
- Used for:
  - `misc/splash_1` (sound id `splash`): trimmed to 0.046-4.5 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain -4.77 dB)
  - `misc/splash_2` (sound id `splash`): trimmed to 5.204-9.05 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain -1.42 dB)
  - `misc/splash_3` (sound id `splash`): trimmed to 9.653-13.9 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain -4.88 dB)

#### "metal ladder.wav" by alec_mackay

- Source: https://freesound.org/people/alec_mackay/sounds/463649/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Metal ladder foley. Each excerpt is one clank of the ladder with its ring. Stand-in: a generic metal ladder, not specifically a pool ladder.
- Used for:
  - `misc/ladder_metal_1` (sound id `ladder_metal`): trimmed to 19.4296-19.9496 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +10.85 dB)
  - `misc/ladder_metal_2` (sound id `ladder_metal`): trimmed to 22.7597-23.2797 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +12.50 dB)
  - `misc/ladder_metal_3` (sound id `ladder_metal`): trimmed to 87.4726-87.9926 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +13.15 dB)
  - `misc/ladder_metal_4` (sound id `ladder_metal`): trimmed to 12.2406-12.7606 s; 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +21.08 dB)

#### "Pig Preagnant Snores" by gibarroule

- Source: https://freesound.org/people/gibarroule/sounds/365142/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A big pregnant sow snoring and breathing heavily in a barn in Kuhhorst, Germany (shotgun microphone, Zoom H4n). Stand-in for a horse or cow: no clean CC0 recording of a horse or cow breathing slowly in its sleep was found (those found were chewing, snorting or had birds and other noise). The recording is quiet, so the gain is large and also raises its low background noise.
- Used for:
  - `entity/breath_large_1` (sound id `breath_large`): trimmed to 14.6-18.7 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +16.70 dB)
  - `entity/breath_large_2` (sound id `breath_large`): trimmed to 32.814-34.94 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +29.26 dB)
  - `entity/breath_large_3` (sound id `breath_large`): trimmed to 35.894-38.33 s; 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +30.72 dB)

## Voices, pits, offices and the store copy (Tape 1 v2)

Every file below is an edited excerpt of a real recording downloaded from [Freesound](https://freesound.org)
(the HQ MP3 preview of each sound). Nothing was synthesized or generated by us: no text-to-speech, no voice
generator, no AI audio. The license of each recording was checked on its own Freesound page. Editing used
ffmpeg only: trim, resample to 44.1 kHz (where the preview was 48 kHz), mono (average of both channels, or one
channel where noted), linear fade-in and fade-out on one-shots, seamless loops made by crossfading the end of
the excerpt into its start, linear gain so that the decoded MP3 peaks at -6 dBFS (within 0.2 dB; the gain
listed is the one applied), MP3 encode (LAME VBR `-q:a 3`). No EQ, reverb, pitch shift, time stretch, noise
reduction, compression/limiting or other effects were added. Excerpt times are positions in the preview as
decoded by ffmpeg. The voice of Marta (`voice/marta_*`) is one person throughout: the voice actor
AmeAngelofSin. Her lines come from several of her uploads (2012-2017 sessions); each entry names its
recording. Transcripts are in the `text` field of each manifest entry. `misc/chute_slide_*` is a stand-in:
clothes sliding down a metal duct (no recording of a person sliding down a metal chute was found). The two
`beacon/advert_music_*` beds are original compositions by their uploaders, released as CC0, with no vocals;
they are not existing or known songs.

### Attribution required (CC BY 4.0 / CC BY 3.0)

#### "I need your help" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/382012/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_1` (sound id `marta_call`) "Hello?": trimmed to 2.466-2.971 s (0.50 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +11.62 dB)
  - `voice/marta_call_2` (sound id `marta_call`) "Hello!": trimmed to 32.196-33.077 s (0.88 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain -0.06 dB)
  - `voice/marta_call_3` (sound id `marta_call`) "Is anyone there?": trimmed to 3.807-4.725 s (0.92 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +6.60 dB)
  - `voice/marta_call_4` (sound id `marta_call`) "Hello? Is anyone there?": trimmed to 19.333-21.423 s (2.09 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain -0.50 dB)
  - `voice/marta_call_5` (sound id `marta_call`) "Hurry!": trimmed to 27.898-28.463 s (0.56 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain -2.18 dB)
  - `voice/marta_call_6` (sound id `marta_call`) "Guys!": trimmed to 46.474-47.175 s (0.70 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain -3.22 dB)
  - `voice/marta_call_7` (sound id `marta_call`) "Please.": trimmed to 27.081-27.62 s (0.54 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +10.76 dB)
  - `voice/marta_line_1` (sound id `marta_line`) "If you receive this, I need your help!": trimmed to 22.271-24.506 s (2.24 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +2.51 dB)

#### "come on" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/382017/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_8` (sound id `marta_call`) "Come on!": trimmed to 4.62-5.334 s (0.71 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +2.59 dB)

#### "Female horror cries: crying mom" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/394611/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_9` (sound id `marta_call`) "Mom?": trimmed to 2.48-2.981 s (0.50 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +15.65 dB)
  - `voice/marta_call_10` (sound id `marta_call`) "Mom!": trimmed to 9.317-9.948 s (0.63 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +9.27 dB)

#### "batlle shouts: Come over, this way, hey, over here" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/362665/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_11` (sound id `marta_call`) "Over here!": trimmed to 1.998-2.773 s (0.77 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +5.18 dB)
  - `voice/marta_call_12` (sound id `marta_call`) "Hey! Over here!": trimmed to 8.671-10.169 s (1.50 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +0.98 dB)
  - `voice/marta_call_13` (sound id `marta_call`) "Hey!": trimmed to 6.548-6.907 s (0.36 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +3.39 dB)
  - `voice/marta_call_14` (sound id `marta_call`) "This way.": trimmed to 5.789-6.266 s (0.48 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +11.59 dB)
  - `voice/marta_call_15` (sound id `marta_call`) "Come over!": trimmed to 3.185-3.803 s (0.62 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +3.31 dB)
  - `voice/marta_line_4` (sound id `marta_line`) "I need you over here.": trimmed to 10.72-11.645 s (0.93 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +6.21 dB)
  - `voice/marta_line_5` (sound id `marta_line`) "What are you doing?": trimmed to 12.204-13.176 s (0.97 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +5.21 dB)
  - `voice/marta_line_6` (sound id `marta_line`) "Wrong way.": trimmed to 14.141-15.482 s (1.34 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +5.57 dB)

#### "Over there" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/339265/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_16` (sound id `marta_call`) "Over there!": trimmed to 3.472-4.178 s (0.71 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +6.29 dB)
  - `voice/marta_call_17` (sound id `marta_call`) "Look over there!": trimmed to 6.395-7.182 s (0.79 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +9.66 dB)

#### "startled/scared/quiet: I'm here. Why." by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/168685/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_18` (sound id `marta_call`) "I'm here.": trimmed to 1.696-2.835 s (1.14 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels); peak normalized to -6 dBFS (gain +14.11 dB)

#### "where?" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/181980/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_19` (sound id `marta_call`) "Where?": trimmed to 5.01-5.826 s (0.82 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels); peak normalized to -6 dBFS (gain +11.45 dB)

#### "scream, cry, emotional-where are you" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/207860/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_20` (sound id `marta_call`) "Where are you?": trimmed to 2.546-3.989 s (1.44 s); 10 ms fade-in / 50 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +0.44 dB)

#### "scared: come on lets go" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/234035/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_21` (sound id `marta_call`) "Come on, let's go!": trimmed to 2.542-3.933 s (1.39 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +1.75 dB)

#### "lets go!" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/234040/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_22` (sound id `marta_call`) "Let's go!": trimmed to 1.717-2.367 s (0.65 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +2.60 dB)

#### "yelling scared "I didn't No I don't Stop Wait no no NO"" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/165597/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_23` (sound id `marta_call`) "Wait!": trimmed to 34.619-34.976 s (0.36 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels); peak normalized to -6 dBFS (gain +10.89 dB)

#### "Female screaming for help" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/326893/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_24` (sound id `marta_call`) "Help!": trimmed to 13.273-13.825 s (0.55 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +4.77 dB)

#### "lost & confused- hello?" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/207861/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_call_25` (sound id `marta_call`) "Hello?": trimmed to 3.626-4.262 s (0.61 s); 10 ms fade-in / 50 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +20.32 dB)

#### "Where am I what is this place" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/339269/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_2` (sound id `marta_line`) "Where am I?": trimmed to 11.404-12.52 s (1.12 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +4.25 dB)
  - `voice/marta_line_3` (sound id `marta_line`) "What is this place?": trimmed to 4.252-5.381 s (1.13 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +4.56 dB)

#### "Oh my gosh" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/394609/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_9` (sound id `marta_line`) "Oh my gosh.": trimmed to 7.522-9.224 s (1.70 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +14.97 dB)

#### "oh boy" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/382015/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_10` (sound id `marta_line`) "Oh boy.": trimmed to 0.416-1.064 s (0.65 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +9.39 dB)

#### "I can't believe i made it" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/345046/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_11` (sound id `marta_line`) "I can't believe I made it!": trimmed to 10.492-12.405 s (1.91 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +13.40 dB)

#### ""what are they?" - questioning, slightly puzzled" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/167226/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_12` (sound id `marta_line`) "What are they?": trimmed to 0.201-1.151 s (0.95 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels); peak normalized to -6 dBFS (gain +5.93 dB)

#### ""They're here!" - Scared, whispered" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/167228/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_13` (sound id `marta_line`) "They're here.": trimmed to 0.403-1.672 s (1.27 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels); peak normalized to -6 dBFS (gain +14.57 dB)

#### "whats happening" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/253458/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_14` (sound id `marta_line`) "What's happening?": trimmed to 5.155-6.022 s (0.87 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +1.63 dB)

#### "what's wrong" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/253457/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_15` (sound id `marta_line`) "What's wrong?": trimmed to 6.959-8.049 s (1.09 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +2.54 dB)

#### "why are you here" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/253456/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_16` (sound id `marta_line`) "Why are you here?": trimmed to 3.088-4.461 s (1.37 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +6.85 dB)

#### "yelling scared "who are you get away from me NO"" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/165596/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_17` (sound id `marta_line`) "Who are you?": trimmed to 7.343-8.429 s (1.09 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels); peak normalized to -6 dBFS (gain +9.66 dB)

#### "it's you" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/181981/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_18` (sound id `marta_line`) "It's you.": trimmed to 5.728-6.954 s (1.23 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels); peak normalized to -6 dBFS (gain +20.23 dB)

#### "Scared: What is that" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/191714/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_19` (sound id `marta_line`) "What is that?": trimmed to 11.593-12.81 s (1.22 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels); peak normalized to -6 dBFS (gain +8.01 dB)

#### "scared: Don't leave me here" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/326884/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_20` (sound id `marta_line`) "Don't leave me here!": trimmed to 4.12-5.247 s (1.13 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +11.32 dB)

#### "Scared: omg he's right behind you" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/326894/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_21` (sound id `marta_line`) "He's right behind you!": trimmed to 20.913-22.805 s (1.89 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +18.03 dB)
  - `voice/marta_breath_5` (sound id `marta_breath`) "(gasp)": trimmed to 23.404-23.723 s (0.32 s); 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +9.49 dB)

#### "horror: whispers and heavy breathing" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/326895/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_22` (sound id `marta_line`) "Please help.": trimmed to 4.355-5.227 s (0.87 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +23.80 dB)

#### "I told you" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/382011/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_line_23` (sound id `marta_line`) "What's this?": trimmed to 6.992-7.926 s (0.93 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +16.33 dB)

#### "Female Running Scared" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/350313/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_breath_1` (sound id `marta_breath`) "(fast frightened panting)": trimmed to 18.48-21.42 s (2.94 s); 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +18.33 dB)
  - `voice/marta_breath_2` (sound id `marta_breath`) "(slower shaky breathing)": trimmed to 28.598-32.35 s (3.75 s); 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +18.70 dB)
  - `voice/marta_breath_3` (sound id `marta_breath`) "(panting with whimpers)": trimmed to 15.335-18.47 s (3.14 s); 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +0.16 dB)

#### "Horror: Locked in, scared female" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/364797/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_breath_4` (sound id `marta_breath`) "(gasp)": trimmed to 34.797-35.403 s (0.61 s); 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +5.44 dB)

#### "Scared/crying: I was so scared" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/326882/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Used for:
  - `voice/marta_breath_6` (sound id `marta_breath`) "(short scream)": trimmed to 22.331-23.352 s (1.02 s); 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +12.87 dB)

#### "Fabric sliding through metal duct (Contact mic)" by nicStage

- Source: https://freesound.org/people/nicStage/sounds/462276/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Note: STAND-IN for `chute_slide`: no recording of a person sliding down a metal chute or slide was found on Freesound under CC0 or CC BY. This is clothes sliding down a metal duct, recorded with a contact microphone (Barcus Berry 4000PI) on the duct, which gives the rumble of sheet metal. Two slides were used.
- Used for:
  - `misc/chute_slide_1` (sound id `chute_slide`): trimmed to 24.888-27.2 s (2.31 s); 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +1.37 dB)
  - `misc/chute_slide_2` (sound id `chute_slide`): trimmed to 7.206-9.3 s (2.09 s); 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +13.01 dB)

### Public domain (CC0 1.0)

#### "Oh no Oh crap" by AmeAngelofSin

- Source: https://freesound.org/people/AmeAngelofSin/sounds/369469/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Used for:
  - `voice/marta_line_7` (sound id `marta_line`) "Oh no...": trimmed to 3.409-4.645 s (1.24 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +8.95 dB)
  - `voice/marta_line_8` (sound id `marta_line`) "Oh, crap.": trimmed to 13.841-15.568 s (1.73 s); 10 ms fade-in / 50 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +9.26 dB)

#### "Objects_WoodCreak_1.wav" by SilentStrikeZ

- Source: https://freesound.org/people/SilentStrikeZ/sounds/389645/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The uploader's description: "Creaked a wooden plank".
- Used for:
  - `misc/plank_creak_1` (sound id `plank_creak`): trimmed to 5.236-7.175 s (1.94 s); 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +7.32 dB)

#### "Wood - stairs - creak - squeak - plank - bend.wav" by ValentinPetiteau

- Source: https://freesound.org/people/ValentinPetiteau/sounds/649076/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The uploader's wooden staircase; one creak of a stair plank under a step. The recording is gated (digital silence between creaks); the excerpt starts at the creak, not at the gate opening.
- Used for:
  - `misc/plank_creak_2` (sound id `plank_creak`): trimmed to 17.198-18.25 s (1.05 s); 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +1.72 dB)

#### "Foley_Creak_Wood_Floor_Sequence_Stereo" by Nox_Sound

- Source: https://freesound.org/people/Nox_Sound/sounds/822745/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Old wooden floorboards creaking under footsteps ("Floor Creak (Wood, Old) - Sequence"); one creak.
- Used for:
  - `misc/plank_creak_3` (sound id `plank_creak`): trimmed to 10.922-11.9 s (0.98 s); 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono (average of both channels; L/R correlation 0.68); peak normalized to -6 dBFS (gain +0.27 dB)

#### "Wood Break Planks Multiple 5" by Sheyvan

- Source: https://freesound.org/people/Sheyvan/sounds/569690/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A wooden plank strained until it cracks and snaps (several cracks); the excerpt starts at the first clearly audible crackle before the main crack.
- Used for:
  - `misc/plank_break_1` (sound id `plank_break`): trimmed to 0.795-3.58 s (2.79 s); 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain -5.59 dB)

#### "Wood Break Planks Single 3" by Sheyvan

- Source: https://freesound.org/people/Sheyvan/sounds/569460/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A single plank snapping.
- Used for:
  - `misc/plank_break_2` (sound id `plank_break`): trimmed to 0-1 s (1.00 s); 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; the excerpt read +0.14 dBFS before gain after resampling (inter-sample overshoot of the resampler in a float pipeline; the preview itself peaks at -0.71 dBFS at 48 kHz with no flat tops); peak normalized to -6 dBFS (gain -6.40 dB)

#### "Hang Man's Rope" by jergonda

- Source: https://freesound.org/people/jergonda/sounds/254735/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A weighted object hanging from a thick braided rope; each excerpt is one strain of the rope (rope_creak_3 is a full swing, the strain and the creaks of the swing back). The uploader says birds can be heard in the background: the excerpts were placed between the faint chirps, checked on the spectrogram.
- Used for:
  - `misc/rope_creak_1` (sound id `rope_creak`): trimmed to 14.872-15.923 s (1.05 s); 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average; both channels identical); peak normalized to -6 dBFS (gain +4.45 dB)
  - `misc/rope_creak_2` (sound id `rope_creak`): trimmed to 11.972-13.074 s (1.10 s); 10 ms fade-in / 60 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average; both channels identical); peak normalized to -6 dBFS (gain +3.72 dB)
  - `misc/rope_creak_3` (sound id `rope_creak`): trimmed to 6.505-8.904 s (2.40 s); 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average; both channels identical); peak normalized to -6 dBFS (gain +2.97 dB)

#### "AM Tuning.wav" by NobodyYouKnowOf

- Source: https://freesound.org/people/NobodyYouKnowOf/sounds/261873/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: An AM radio dial being turned (Australia): static, heterodyne whistles and a short burst of a station carrier; no intelligible station audio (checked with a speech recognizer).
- Used for:
  - `misc/radio_tune_1` (sound id `radio_tune`): trimmed to 0.13-2.55 s (2.42 s); 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels; L/R correlation 0.91); peak normalized to -6 dBFS (gain -0.96 dB)

#### "radio_tuning.wav" by Eirikr

- Source: https://freesound.org/people/Eirikr/sounds/185905/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A radio being tuned: heterodyne whistles sweeping, then static bursts; no intelligible station audio (checked with a speech recognizer).
- Used for:
  - `misc/radio_tune_2` (sound id `radio_tune`): trimmed to 5.545-7.5 s (1.95 s); 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels; L/R correlation 0.86); peak normalized to -6 dBFS (gain +20.40 dB)

#### "am.flac" by arseniiv

- Source: https://freesound.org/people/arseniiv/sounds/321513/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Turning the tuning wheel of a Panasonic RQ-A220 radio-cassette recorder in AM mode: static swells and crashes as the dial passes stations; no intelligible station audio (checked with a speech recognizer).
- Used for:
  - `misc/radio_tune_3` (sound id `radio_tune`): trimmed to 53.755-56.72 s (2.96 s); 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels; L/R correlation 0.97); peak normalized to -6 dBFS (gain -0.55 dB)

#### "Office_phone ring_medium loud.aif" by vrodge

- Source: https://freesound.org/people/vrodge/sounds/119555/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: An office desk phone with an electronic warble ringer. One ring cycle: a 2 s ring, then the natural 4 s gap (room tone) up to just before the next ring.
- Used for:
  - `beacon/office_phone_1` (sound id `office_phone`): trimmed to 1.877-7.88 s (6.00 s); 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; downmixed to mono (average; both channels identical); peak normalized to -6 dBFS (gain +8.90 dB)

#### "phone telephone ring office nice iconic close to speaker.wav" by kyles

- Source: https://freesound.org/people/kyles/sounds/450042/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: An office desk phone with an electronic trill ringer, recorded close to the phone. One ring cycle: a 2 s ring, then the natural 4 s gap up to just before the next ring.
- Used for:
  - `beacon/office_phone_2` (sound id `office_phone`): trimmed to 6.059-12.063 s (6.00 s); 10 ms fade-in / 80 ms fade-out; resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +8.86 dB)

#### "Panasonic Phone Ringing" by DavidKronberg

- Source: https://freesound.org/people/DavidKronberg/sounds/868411/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: The uploader's description: "Classic Panasonic TX desk phone ringing 3 times" (an MP3 upload, 72 kbps). Two ring cycles: 1.3 s rings with the natural 2.4 s gaps, ending just before the third ring.
- Used for:
  - `beacon/office_phone_3` (sound id `office_phone`): trimmed to 2.095-9.544 s (7.45 s); 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); mono source; peak normalized to -6 dBFS (gain +11.14 dB)

#### "Tropicorp Advertisement" by code_box

- Source: https://freesound.org/people/code_box/sounds/561190/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: MUSIC (CC0): an original track that the uploader composed and rendered in Ableton Live as the music of a made-up corporate TV advert for "Tropicorp": upbeat and cheerful, with piano, flute, guitar, hand claps and bass, 16 bars at about 102 BPM, no vocals. It is the uploader's own composition, not an existing or known song. The whole file is used; it ends on the bar line where the uploader's loop ends.
- Used for:
  - `beacon/advert_music_1` (sound id `advert_music`): trimmed to 0-37.647 s (37.65 s); 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels; L/R correlation 0.87); peak normalized to -6 dBFS (gain -4.00 dB)

#### "Basic upbeat Jingle" by adosa002

- Source: https://freesound.org/people/adosa002/sounds/769891/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: MUSIC (CC0): "A simple upbeat jingle I made on Garage band" (the uploader's description): a short, cheerful jingle with no vocals, about 14 s of music and then its own reverb tail. It is the uploader's own composition, not an existing or known song.
- Used for:
  - `beacon/advert_music_2` (sound id `advert_music`): trimmed to 0-15.5 s (15.50 s); 10 ms fade-in / 80 ms fade-out; 44.1 kHz preview (no resampling); downmixed to mono (average of both channels; L/R correlation 0.97); peak normalized to -6 dBFS (gain -5.01 dB)

#### "AMB_Int_RoomTone_Traffic_001.wav" by conleec

- Source: https://freesound.org/people/conleec/sounds/149428/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Traffic on Ventura Boulevard heard through the closed window of the uploader's office; the glass muffles the street. The uploader does not say what time of day it is. The excerpt has a steady low traffic hum with a few distant car passes and no voices, sirens, horns or music (checked on the spectrogram and with a speech recognizer: no speech found).
- Used for:
  - `amb/street_loop_1` (sound id `street_loop`): excerpt 26.5-53.5 s; the last 2.5 s crossfaded into the first 2.5 s (equal-power quarter-sine curves) to make a seamless 24.5 s loop; seam checked: no click (sample step at the wrap 0.00003, against 0.014 for the 99.9th percentile elsewhere), level change at the wrap 1.3 dB (typical frame-to-frame change 1.6 dB); resampled from 48 kHz to 44.1 kHz; mono source; peak normalized to -6 dBFS (gain +18.54 dB)

## Impulse responses (convolution reverb)

These recordings are used only as impulse responses for the game's runtime convolution reverb (Web Audio `ConvolverNode`); they are never played as sounds of their own.

Every file below is an edited excerpt of a real recording downloaded from [Freesound](https://freesound.org)
(the HQ MP3 preview of each sound). Nothing was synthesized or generated: each impulse is a real hand clap,
balloon pop or cracker bang recorded in the space, or the uploader's own measured impulse response of it.
The license of each recording was checked on its own Freesound page. Editing used ffmpeg only: a
sample-exact trim so that each file starts 1-2 ms before the impulse's onset (where the uploader's file
starts less than that before the onset, the excerpt starts at the beginning of the file; no silence was
added) and keeps the decay until it reaches the recording's noise floor (at most 4.5 s), resampling to
44.1 kHz (soxr) where the preview was 48 kHz, stereo kept, a linear fade-out over the last 15 % of the
excerpt, linear gain so that the decoded MP3 peaks at -1 dBFS (the gain listed is the one applied), MP3
encode (LAME VBR `-q:a 2`). No fade-in, EQ, reverb, denoising, compression/limiting or other effects were
added. Excerpt times are positions in the preview as decoded by ffmpeg. RT60 is measured on each
delivered file: Schroeder backward integration of the decay (noise floor subtracted), line fit from -5 to
-25 dB (T20), extrapolated to -60 dB.

### "Pool Claps.wav" by Henrythetrain

- Source: https://freesound.org/people/Henrythetrain/sounds/174509/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Hand claps inside an indoor swimming pool (the uploader's description: "Claps inside a swimming pool awesome reverb"). The first of the five claps is used; its decay reaches the hall's noise floor before an edit point (digital silence) in the uploader's file at 3.57 s.
- Used for:
  - `ir/ir_pool_1` (sound id `ir_pool`): trimmed to 0.705-2.5265 s (1.821 s); starts 1.5 ms before the clap's onset; no fade-in; 273 ms linear fade-out (the last 15 %); resampled from 48 kHz to 44.1 kHz; stereo; peak normalized to -1 dBFS (gain +4.77 dB); RT60 2.73 s (from T20)

### "Clap with natural reverb.wav" by juskiddink

- Source: https://freesound.org/people/juskiddink/sounds/130794/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Note: A single hand clap recorded in the large changing rooms at the uploader's local swimming baths (Zoom H4 onboard microphones; "Unprocessed", per the uploader). Used as the second, smaller tiled pool-hall candidate. The excerpt ends before the short fade at the end of the uploader's file. A faint sub-60 Hz rumble, about 40 dB below the clap, is audible on a spectrogram around 1.05 s.
- Used for:
  - `ir/ir_pool_2` (sound id `ir_pool`): trimmed to 0-1.6206 s (1.621 s); starts at the beginning of the uploader's file, which is 0.6 ms before the clap's onset; no fade-in; 243 ms linear fade-out (the last 15 %); 44.1 kHz preview (no resampling); stereo; peak normalized to -1 dBFS (gain -0.74 dB); RT60 1.94 s (from T20)

### "Staircase echo large reverb, footsteps, doors open close, claps for IRs (2012) .wav" by TRP

- Source: https://freesound.org/people/TRP/sounds/616847/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Footsteps, doors and hand claps in "a large, echoey stairwell", recorded by the uploader in 2012 (Sony M10) to make convolution-reverb impulse responses. One clap is used; the excerpt ends before the next sound. The stairwell's building material is not stated.
- Used for:
  - `ir/ir_stair_1` (sound id `ir_stair`): trimmed to 43.2913-44.5028 s (1.212 s); starts 1.5 ms before the clap's onset; no fade-in; 182 ms linear fade-out (the last 15 %); resampled from 48 kHz to 44.1 kHz; stereo; peak normalized to -1 dBFS (gain -1.14 dB); RT60 1.67 s (from T20)

### "3.80s Hotel Staircase IR Reverb" by djericmark

- Source: https://freesound.org/people/djericmark/sounds/731451/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A ready-made impulse response of "a staircase in an apartment complex in Boca Raton, FL", from the uploader's pack of impulse responses, most of which the uploader made with sine sweeps.
- Used for:
  - `ir/ir_stair_2` (sound id `ir_stair`): trimmed to 0-2.4502 s (2.450 s); starts at the beginning of the uploader's file, which is 0.2 ms before the impulse's onset; no fade-in; 368 ms linear fade-out (the last 15 %); resampled from 48 kHz to 44.1 kHz; stereo; peak normalized to -1 dBFS (gain -1.32 dB); RT60 1.99 s (from T20)

### "Living Room Impulse" by Fission9

- Source: https://freesound.org/people/Fission9/sounds/466020/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Impulse response of the dining room in the uploader's house, made with the bang of a Christmas cracker (Zoom H4n Pro); the uploader edited the file in Audacity and WaveLab LE.
- Used for:
  - `ir/ir_room_1` (sound id `ir_room`): trimmed to 0-0.99 s (0.990 s); starts at the beginning of the uploader's file, which begins with the cracker bang; no fade-in; 148 ms linear fade-out (the last 15 %); resampled from 48 kHz to 44.1 kHz; stereo; peak normalized to -1 dBFS (gain +0.26 dB; the decoded MP3 peaks at -1.16 dBFS); RT60 0.44 s (from T20)

### "Living Room (fireplace).flac" by KenMix

- Source: https://freesound.org/people/KenMix/sounds/645087/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: One of the uploader's "Small Room Reverb" impulse responses of Butternut Lodge (Sugar Hill, New Hampshire, built 1940): wooden rooms with rugs and furniture. Swept sine through a small speaker, recorded with an M/S stereo microphone and deconvolved by the uploader.
- Used for:
  - `ir/ir_room_2` (sound id `ir_room`): trimmed to 0-0.8 s (0.800 s); starts at the beginning of the uploader's file, which begins with the impulse; no fade-in; 120 ms linear fade-out (the last 15 %); 44.1 kHz preview (no resampling); stereo; peak normalized to -1 dBFS (gain +0.60 dB); RT60 0.29 s (from T20)

### "Spinnerij TDG Studio conferenceroom.wav" by MastersDisaster

- Source: https://freesound.org/people/MastersDisaster/sounds/218131/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Note: Conference room impulse response from the Spinnerij TDG studio (Neumann KM84 microphones). The impulse response takes up the first 0.8 s of the uploader's 23 s file.
- Used for:
  - `ir/ir_office_1` (sound id `ir_office`): trimmed to 0-0.8303 s (0.830 s); starts at the beginning of the uploader's file, which is 0.3 ms before the impulse's onset; no fade-in; 124 ms linear fade-out (the last 15 %); 44.1 kHz preview (no resampling); stereo; peak normalized to -1 dBFS (gain +4.77 dB); RT60 0.52 s (from T20)

### "VG Conference Room 5m distance Spaced.wav" by el-bee

- Source: https://freesound.org/people/el-bee/sounds/704989/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Note: Balloon-pop impulse response of a medium-size conference room on board the cruise ferry Viking Glory (Stockholm to Turku), take 1, recorded 5 m from the pop with a spaced pair of omni microphones (Roland R26). Processed by the uploader: "Some denoising, lowpass + highpass filtering and tail fade out applied".
- Used for:
  - `ir/ir_office_2` (sound id `ir_office`): trimmed to 0-0.6009 s (0.602 s); starts at the beginning of the uploader's file, which is 0.9 ms before the balloon pop's onset; no fade-in; 90 ms linear fade-out (the last 15 %); resampled from 48 kHz to 44.1 kHz; stereo; peak normalized to -1 dBFS (gain +4.05 dB); RT60 0.40 s (from T20)

### "Spinnerij TDG Studio small hallway.wav" by MastersDisaster

- Source: https://freesound.org/people/MastersDisaster/sounds/218132/
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)
- Note: Small hallway impulse response from the Spinnerij TDG studio (Neumann KM84 microphones, ORTF).
- Used for:
  - `ir/ir_hall_1` (sound id `ir_hall`): trimmed to 0.2239-2.0454 s (1.821 s); starts 1.5 ms before the impulse's onset; no fade-in; 273 ms linear fade-out (the last 15 %); 44.1 kHz preview (no resampling); stereo; peak normalized to -1 dBFS (gain +10.18 dB); RT60 1.23 s (from T20)

### "Clap at One Church Corridor 2.wav" by jonsept

- Source: https://freesound.org/people/jonsept/sounds/579140/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: A hand clap in a corridor of "One Church" (the place is named in the title); from the uploader's pack of claps recorded "in echoey spots to capture the impulse-response".
- Used for:
  - `ir/ir_hall_2` (sound id `ir_hall`): trimmed to 0-1.0511 s (1.051 s); starts 1.1 ms before the clap's onset; no fade-in; 158 ms linear fade-out (the last 15 %); resampled from 48 kHz to 44.1 kHz; stereo; peak normalized to -1 dBFS (gain +4.07 dB); RT60 0.99 s (from T20)

### "Clap Impulse Responses - Fort Anne Powder Room" by greysound

- Source: https://freesound.org/people/greysound/sounds/769038/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Hand claps in "a stone powder room (for canons) at Fort Anne, Annapolis Royal, Nova Scotia" (24-bit, 96 kHz). One clap is used, as a stand-in for a cellar; the excerpt ends before the next clap.
- Used for:
  - `ir/ir_cellar_1` (sound id `ir_cellar`): trimmed to 11.3866-12.0081 s (0.622 s); starts 1.5 ms before the clap's onset; no fade-in; 93 ms linear fade-out (the last 15 %); resampled from 48 kHz to 44.1 kHz; stereo; peak normalized to -1 dBFS (gain -0.70 dB); RT60 0.63 s (from T20)

### "GARAGE 0.78s CORRIDOR-STAIRS IR REVERB" by djericmark

- Source: https://freesound.org/people/djericmark/sounds/732132/
- License: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/)
- Note: Impulse response "from a parking garage, 3 stories underground. Taken from the stairway corridor", used as a stand-in for a basement. The excerpt ends at 0.70 s, inside the short fade at the end of the uploader's 0.78 s file.
- Used for:
  - `ir/ir_cellar_2` (sound id `ir_cellar`): trimmed to 0-0.7 s (0.700 s); starts at the beginning of the uploader's file, which begins with the impulse; no fade-in; 105 ms linear fade-out (the last 15 %); resampled from 48 kHz to 44.1 kHz; stereo; peak normalized to -1 dBFS (gain -1.81 dB); RT60 0.93 s (from T20)
