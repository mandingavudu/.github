import json
import os
from pathlib import Path


CONFIG_PATH = Path(".github/addon-release.json")


def main():
    try:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        config = {}
    except json.JSONDecodeError as error:
        raise SystemExit(f"{CONFIG_PATH}: {error}") from None

    if not isinstance(config, dict):
        raise SystemExit(f"{CONFIG_PATH} must contain a JSON object.")

    install_libeqol = config.get("install-libeqol", False)
    if not isinstance(install_libeqol, bool):
        raise SystemExit(f"{CONFIG_PATH}: install-libeqol must be a JSON boolean.")

    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        print(f"install-libeqol={json.dumps(install_libeqol)}", file=output)


if __name__ == "__main__":
    main()
