import json
import os
from collections import Counter
import UnityPy

DATA_DIR = "/nonexistent/Desperados3/game_extracted/Desperados III_Data"
OUT_DIR = "/nonexistent/Desperados3/asset_inventory"
os.makedirs(OUT_DIR, exist_ok=True)
TEXT_OUT = os.path.join(OUT_DIR, "text_assets")
os.makedirs(TEXT_OUT, exist_ok=True)

type_counts = Counter()
audio_formats = Counter()
sample_names = {
    "AudioClip": [],
    "AnimationClip": [],
    "AnimatorController": [],
    "Shader": [],
    "TextAsset": [],
}

files_scanned = 0
errors = []

def scan_env(env):
    for obj in env.objects:
        t = obj.type.name
        type_counts[t] += 1
        if t in ("AudioClip", "AnimationClip", "AnimatorController", "Shader", "TextAsset"):
            try:
                data = obj.read()
                name = getattr(data, "m_Name", None) or getattr(data, "name", "")
                if len(sample_names[t]) < 30 and name:
                    sample_names[t].append(name)
                if t == "AudioClip":
                    fmt = getattr(data, "m_CompressionFormat", None)
                    audio_formats[str(fmt)] += 1
                elif t == "TextAsset" and name:
                    safe_name = "".join(c if c.isalnum() or c in "._-" else "_" for c in name)[:120]
                    script = getattr(data, "m_Script", b"")
                    if isinstance(script, str):
                        script = script.encode("utf-8", errors="replace")
                    with open(os.path.join(TEXT_OUT, f"{safe_name}.txt"), "wb") as f:
                        f.write(script)
            except Exception:
                pass

for root, _, files in os.walk(DATA_DIR):
    # Skip GI lighting cache and Managed/Plugins for UnityPy asset scan
    rel = os.path.relpath(root, DATA_DIR)
    if rel.startswith("GI") or rel.startswith("Managed") or rel.startswith("Plugins"):
        continue
    for fn in sorted(files):
        if fn.endswith((".resS", ".resource", ".txt", ".json", ".xml", ".mp4", ".info", ".config")):
            continue
        fp = os.path.join(root, fn)
        files_scanned += 1
        try:
            env = UnityPy.load(fp)
            scan_env(env)
        except Exception as e:
            errors.append((fp, str(e)))

summary = {
    "files_scanned": files_scanned,
    "type_counts": dict(type_counts.most_common()),
    "audio_compression_formats": dict(audio_formats.most_common()),
    "sample_names": sample_names,
    "error_count": len(errors),
    "errors_sample": errors[:10],
}
with open(os.path.join(OUT_DIR, "summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

print("Scanned files:", files_scanned)
print("Top 20 asset types:", type_counts.most_common(20))
print("Audio formats:", audio_formats.most_common())
print("Errors:", len(errors))
