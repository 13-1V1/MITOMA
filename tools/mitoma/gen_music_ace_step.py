# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Generates MITOMA's music with ACE-Step 1.5 (local, C:\AI-Workbench, MIT).
# Run it with the workbench's ACE-Step Python, with no other GPU tool running:
#   C:\AI-Workbench\apps\ace-step\.venv\Scripts\python.exe
#       tools/mitoma/gen_music_ace_step.py [--only name] [--seed N]
# Raw takes go to C:\AI-Workbench\outputs\audio\mitoma_music\<name>.wav
# (too big for git); prompts + seeds are logged in
# assets/mitoma/source/music_takes.json so every track is reproducible.
# tools/mitoma/make_music.py then levels them onto Thrive's music paths.
import json
import os
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
WORKBENCH = pathlib.Path(r"C:\AI-Workbench")
APP = WORKBENCH / "apps/ace-step"
OUT = WORKBENCH / "outputs/audio/mitoma_music"
LOG = ROOT / "assets/mitoma/source/music_takes.json"

# Shared sound of the game: deep-sea documentary score gone wrong, with a
# dark half-time dubstep low end.
STYLE = ("instrumental, dark cinematic, deep sea nature documentary score turned sinister, "
         "body horror atmosphere, underwater reverb")

GAMEPLAY = "background game music, steady, no big drops"
EDITOR = "dark clinical laboratory ambient, specimen dissection, calm but wrong"
HEAVY = "half-time dubstep, deep wobble bass, sub bass drops"

# name -> (caption, seconds, bpm, key, seed)
TRACKS = {
    # Menu
    "main-menu-theme-1": ("slow-building ominous main theme, eerie choir pads, low cello drones, "
                          "distorted sub bass swells, " + HEAVY + " enters halfway", 150, 70, "D minor", 101),
    "main-menu-theme-2": ("haunting sparse piano over murky pads, detuned strings, heartbeat sub "
                          "pulses, slow growling reese bass", 150, 65, "C# minor", 102),
    # Microbe stage
    "microbe-theme-1": ("dark ambient underwater soundscape, slow pulsing sub bass, wet organic "
                        "textures, distant glassy synth, sparse half-time percussion, muted wobble bass, "
                        + GAMEPLAY, 180, 75, "E minor", 111),
    "microbe-theme-3": ("microscopic horror ambient, bubbling arpeggiated synth, deep sub drones, "
                        "slow filtered wobble bass, muffled reese bass, " + GAMEPLAY, 180, 70, "A minor", 113),
    "microbe-theme-4": ("dissonant documentary strings, underwater pads, ticking organic percussion, "
                        "low sub bass hits, " + GAMEPLAY, 180, 72, "F minor", 114),
    "microbe-theme-5": ("deep sea dark ambient, whale-like synth moans, slow half-time beat, "
                        "filtered wobble bass, murky, " + GAMEPLAY, 180, 68, "D minor", 115),
    "microbe-theme-6": ("tense minimal ambient, heartbeat kick drum, gritty reese bass, glassy bell "
                        "melody, creeping dread, " + GAMEPLAY, 180, 80, "B minor", 116),
    "microbe-theme-7": ("slow dark downtempo dubstep, deep wobble bass, organic squelch textures, "
                        "eerie choir pad, " + GAMEPLAY, 180, 70, "G minor", 117),
    "microbe-theme-8": ("hypnotic cellular ambient, pulsing sub bass, granular water textures, "
                        "detuned music box melody, ominous, " + GAMEPLAY, 180, 76, "C minor", 118),
    "microbe-theme-9": ("slow swelling strings, distorted sub bass, half-time drums, wet textures, "
                        + GAMEPLAY, 180, 72, "E minor", 119),
    "microbe-theme-10": ("murky experimental ambient, warped tape synths, slow wobble bass, dripping "
                         "percussion, unsettling calm, " + GAMEPLAY, 180, 66, "F# minor", 120),
    # Microbe editor
    "microbe-editor-theme-1": (EDITOR + ", soft sterile synth pads, slow arpeggio, low sub hum", 150, 80, "A minor", 131),
    "microbe-editor-theme-2": (EDITOR + ", glassy plucks, gentle muted wobble bass, ticking clock", 150, 84, "D minor", 132),
    "microbe-editor-theme-3": (EDITOR + ", warm detuned electric piano, distant heartbeat, airy pads", 150, 76, "E minor", 133),
    "microbe-editor-theme-4": (EDITOR + ", slow bell melody, deep sub drone, soft half-time pulse", 150, 72, "C minor", 134),
    "microbe-editor-theme-5": (EDITOR + ", minimal pulsing synth bass, eerie vocal pad, microscope hum", 150, 78, "G minor", 135),
    # Multicellular stage: heavier, the colony is growing teeth
    "multicellular-theme-1": ("grinding half-time dubstep, heavy wobble bass, sinister string swells, "
                              "organic squelch percussion, " + GAMEPLAY, 180, 70, "D minor", 141),
    "multicellular-theme-2": ("dark cinematic bass music, growling reese bass, war drums, eerie choir, "
                              + GAMEPLAY, 180, 75, "C minor", 142),
    "multicellular-theme-3": ("slow menacing dubstep, deep sub drops, wet flesh textures, detuned brass "
                              "stabs, " + GAMEPLAY, 180, 70, "F minor", 143),
    "multicellular-theme-4": ("brooding downtempo, pulsing wobble bass, swelling dissonant strings, "
                              "tribal organic drums, " + GAMEPLAY, 180, 72, "A minor", 144),
    "multicellular-theme-6": ("dark ambient bass music, slow half-time beat, metallic organic textures, "
                              "haunting choir, growling bass, " + GAMEPLAY, 180, 68, "E minor", 146),
    # Multicellular editor
    "multicellular-editor-theme-1": (EDITOR + ", grafting tissue, slow wobble bass, cello drone, "
                                     "soft clicking percussion", 150, 74, "B minor", 151),
    # One-shots
    "extinct2": ("funeral sting, collapsing sub bass drop, choir fading into static, mournful, "
                 "ends in silence", 40, 60, "D minor", 161),
    "main-menu-theme-jazz": ("dark noir jazz, slow upright bass, smoky muted trumpet, brushed drums, "
                             "eerie underwater reverb, lounge at the end of the world", 150, 72, "C minor", 171),
}


def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    seed_override = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else None

    os.chdir(APP)
    os.environ["HF_HOME"] = str(WORKBENCH / "models/huggingface")
    os.environ["ACESTEP_CHECKPOINTS_DIR"] = str(WORKBENCH / "models/ace-step")
    sys.path.insert(0, str(APP))
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music
    from acestep.llm_inference import LLMHandler

    dit = AceStepHandler()
    status, ok = dit.initialize_service(project_root=str(APP), config_path="acestep-v15-turbo",
                                        device="cuda", offload_to_cpu=True)
    if not ok:
        sys.exit(f"DiT init failed: {status}")
    llm = LLMHandler()
    status, ok = llm.initialize(checkpoint_dir=str(WORKBENCH / "models/ace-step"),
                                lm_model_path="acestep-5Hz-lm-0.6B", backend="pt",
                                device="cuda", offload_to_cpu=True, dtype=None)
    if not ok:
        sys.exit(f"LLM init failed: {status}")

    OUT.mkdir(parents=True, exist_ok=True)
    log = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {}
    for name, (caption, seconds, bpm, key, seed) in TRACKS.items():
        if only and name != only:
            continue
        seed = seed_override if seed_override is not None else seed
        full = f"{caption}, {STYLE}"
        params = GenerationParams(task_type="text2music", caption=full, lyrics="[Instrumental]",
                                  instrumental=True, duration=float(seconds), bpm=bpm,
                                  keyscale=key, timesignature="4", inference_steps=8, shift=3.0,
                                  seed=seed, thinking=False, use_cot_metas=False,
                                  use_cot_caption=False, use_cot_language=False)
        config = GenerationConfig(batch_size=1, use_random_seed=False, seeds=[seed],
                                  audio_format="wav")
        result = generate_music(dit, llm, params, config, save_dir=str(OUT / "_tmp"))
        if not result.success or not result.audios:
            sys.exit(f"{name}: generation failed: {result.error}")
        shutil.move(result.audios[0]["path"], OUT / f"{name}.wav")
        log[name] = {"caption": full, "seconds": seconds, "bpm": bpm, "key": key, "seed": seed,
                     "model": "ACE-Step 1.5 acestep-v15-turbo + 5Hz-lm-0.6B", "steps": 8}
        LOG.parent.mkdir(parents=True, exist_ok=True)
        LOG.write_text(json.dumps(log, indent=2), encoding="utf-8")
        print(f"wrote {name}.wav (seed {seed})", flush=True)


if __name__ == "__main__":
    main()
