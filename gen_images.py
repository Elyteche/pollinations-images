import os
import sys
import time
import requests
from pathlib import Path
from dotenv import load_dotenv
from urllib.parse import quote

load_dotenv()
API_KEY = os.getenv("POLLINATIONS_API_KEY")
if not API_KEY:
    sys.exit("❌ POLLINATIONS_API_KEY non trouvée dans le fichier .env")

BASE_URL = "https://image.pollinations.ai/prompt"
MODEL = "flux-realism"
WIDTH = 1024
HEIGHT = 1024
SEED = None

def generate_image(prompt: str, output_dir: Path, index: int) -> bool:
    params = {
        "model": MODEL,
        "width": WIDTH,
        "height": HEIGHT,
        "nologo": "true",
        "key": API_KEY,
    }
    if SEED is not None:
        params["seed"] = SEED
    safe_prompt = quote(prompt)
    url = f"{BASE_URL}/{safe_prompt}"
    try:
        resp = requests.get(url, params=params, timeout=60)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"  ⚠️ Erreur : {e}")
        return False
    filename = f"{index:03d}_{prompt[:50].strip().replace(' ', '_')}.png"
    filepath = output_dir / filename
    with open(filepath, "wb") as f:
        f.write(resp.content)
    print(f"  ✅ {filepath.name}")
    return True

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("prompts_file", help="Fichier texte avec un prompt par ligne")
    parser.add_argument("-o", "--output", default="./images", help="Dossier de sortie")
    parser.add_argument("--delay", type=float, default=1.5, help="Délai entre requêtes")
    args = parser.parse_args()
    script_path = Path(args.prompts_file)
    if not script_path.is_file():
        sys.exit(f"❌ Fichier introuvable : {script_path}")
    with script_path.open("r", encoding="utf-8") as f:
        prompts = [line.strip() for line in f if line.strip()]
    if not prompts:
        sys.exit("❌ Aucun prompt dans le fichier.")
    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"🎨 Génération de {len(prompts)} images (modèle : {MODEL})…")
    success = 0
    for i, prompt in enumerate(prompts, start=1):
        print(f"📝 Prompt {i}/{len(prompts)} : {prompt[:80]}{'...' if len(prompt)>80 else ''}")
        if generate_image(prompt, out_dir, i):
            success += 1
        time.sleep(args.delay)
    print(f"\n🏁 Terminé : {success}/{len(prompts)} images créées dans {out_dir.resolve()}")

if __name__ == "__main__":
    main()