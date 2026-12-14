# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Generates MITOMA's raw creature sound effects with Stable Audio Open 1.0
# (local, C:\AI-Workbench). Run it with the workbench's own Python, with no
# other GPU tool running:
#   C:\AI-Workbench\apps\stable-audio\.venv\Scripts\python.exe
#       tools/mitoma/gen_sfx_stable_audio.py [--only name] [--seed N]
# Writes assets/mitoma/source/audio/<name>.wav (raw takes, not imported by
# Godot). tools/mitoma/make_sfx.py then shapes and level-matches them onto
# Thrive's paths. Prompts and seeds live here so every take is reproducible.
import json
import math
import os
import pathlib
import sys

os.environ.setdefault("HF_HOME", r"C:\AI-Workbench\models\huggingface")

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/mitoma/source/audio"

STYLE = "muffled underwater recording, close-up, organic, no music"
NEGATIVE = "music, melody, voices, speech, singing, beeps, electronic, synth"
STEPS = 100
CFG = 7.0

# name -> (prompt, seconds, seed)
SOUNDS = {
    "binding": ("two wet membranes slowly fusing together, viscous sticky squelch, suction", 4, 11),
    "engulfment": ("wet gulping slurp, soft flesh swallowing something whole, viscous suction", 4, 12),
    "microbe-atp-damage": ("low wet organic throb, energy draining, deflating groan of flesh", 2, 13),
    "microbe-collision": ("soft rubbery wet flesh bump, small squish", 1, 14),
    "microbe-death": ("wet flesh tearing and bursting, gory splatter of fluid", 4, 15),
    "microbe-death-2": ("organic sac rupturing, gurgling burst and gush of thick fluid", 5, 16),
    "microbe-ice-damage": ("ice crystals cracking through frozen flesh, crunchy brittle crackle", 1, 17),
    "microbe-movement-1": ("slimy tail swishing through water, wet whoosh", 2, 18),
    "microbe-movement-2": ("short wet slimy swish through water", 1, 19),
    "microbe-movement-3": ("quick soft wet flick through water", 1, 20),
    "microbe-movement-ambience": ("continuous soft wet churning of a small creature swimming", 3, 21),
    "microbe-pickup-organelle": ("small wet squelchy pop, organic absorb", 1, 22),
    "microbe-release-toxin": ("short sharp wet spit, squirt of liquid", 1, 23),
    "microbe-release-toxin-low": ("short soft wet spit, small squirt", 1, 24),
    "microbe-slime-jet": ("thick mucus squirting jet, slimy spray", 1, 25),
    "microbe-toxin-damage": ("acid sizzling on wet flesh, hissing burn", 1, 26),
    "pilus_puncture_stab": ("sharp wet stab puncturing flesh, quick", 1, 27),
    "reproduction": ("wet organic tissue splitting in two, short squelch", 1, 28),
}


def main():
    import numpy as np
    import soundfile as sf
    import torch
    from einops import rearrange
    from stable_audio_tools import get_pretrained_model
    from stable_audio_tools.inference.generation import generate_diffusion_cond

    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    seed_override = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else None

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ".gdignore").touch()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("loading stable-audio-open-1.0 ...", flush=True)
    model, config = get_pretrained_model("stabilityai/stable-audio-open-1.0")
    rate = int(config["sample_rate"])
    model = model.to(device).eval()
    if device == "cuda":
        model = model.half()

    log_path = OUT / "takes.json"
    log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else {}

    for name, (prompt, seconds, seed) in SOUNDS.items():
        if only and name != only:
            continue
        seed = seed_override if seed_override is not None else seed
        full = f"{prompt}, {STYLE}. Avoid: {NEGATIVE}"
        cond = [{"prompt": full, "seconds_start": 0, "seconds_total": seconds}]
        torch.manual_seed(seed)
        with torch.inference_mode():
            out = generate_diffusion_cond(
                model, steps=STEPS, cfg_scale=CFG, conditioning=cond,
                sample_size=int(math.ceil(seconds) * rate),
                sigma_min=0.3, sigma_max=500, sampler_type="dpmpp-3m-sde",
                device=device, seed=seed)
        audio = rearrange(out, "b d n -> d (b n)").to(torch.float32)
        peak = float(audio.abs().max())
        if peak > 0:
            audio = audio / peak * 0.9
        sf.write(str(OUT / f"{name}.wav"), audio.T.cpu().numpy().astype(np.float32), rate,
                 subtype="PCM_16")
        log[name] = {"prompt": full, "seconds": seconds, "seed": seed, "steps": STEPS, "cfg": CFG,
                     "model": "stabilityai/stable-audio-open-1.0"}
        print(f"wrote {name}.wav (seed {seed})", flush=True)

    log_path.write_text(json.dumps(log, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
