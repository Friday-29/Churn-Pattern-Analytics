import tomllib
from pathlib import Path

from cryptography.fernet import Fernet

ROOT = Path(__file__).parent
SECRETS = ROOT / ".streamlit" / "secrets.toml"

csv = next((ROOT / "data").glob("*.csv"), None)
if csv is None:
    raise SystemExit("Put your CSV in the data folder first.")

if SECRETS.exists():
    key = tomllib.loads(SECRETS.read_text())["DATA_KEY"]
else:
    key = Fernet.generate_key().decode()
    SECRETS.write_text(f'DATA_KEY = "{key}"\n')

(ROOT / "data.enc").write_bytes(Fernet(key).encrypt(csv.read_bytes()))
print("Created data.enc. Your key is in .streamlit/secrets.toml")