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
