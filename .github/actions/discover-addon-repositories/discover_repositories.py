import json
import os
import subprocess
from pathlib import Path


def main():
    requested = os.environ["ADDON_REPOSITORY"].strip().lower()
    mode = os.environ["RELEASE_MODE"]
    if not requested and mode in {"publish", "description"}:
        raise SystemExit(f"Choose an addon repository for {mode}.")

    shared_repo = os.environ["GITHUB_REPOSITORY"].lower()
    libeqol_repos = set(os.environ["LIBEQOL_REPOSITORIES"].lower().split())
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", "installation/repositories?per_page=100",
    ]))
    repositories = []
    for page in pages:
        for repo in page["repositories"]:
            name, full_name = repo["name"].lower(), repo["full_name"].lower()
            if repo["archived"] or repo.get("disabled") or full_name == shared_repo:
                continue
            aliases = {name, full_name}
            if requested and requested not in aliases:
                continue
            repositories.append({
                "id": repo["id"],
                "name": repo["name"],
                "full_name": repo["full_name"],
                "branch": repo["default_branch"],
                "install_libeqol": bool(aliases & libeqol_repos),
            })

    if requested and not repositories:
        raise SystemExit(f"{requested} is not an active repository in the release App installation.")
    print(f"Selected {len(repositories)} addon repositories.")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        print(f"repositories={json.dumps(repositories, separators=(',', ':'))}", file=output)


if __name__ == "__main__":
    main()
