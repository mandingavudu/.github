import json
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import urlencode


STABLE_TAG = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")
RELEASE_TITLE = re.compile(r"chore\(release\): add (v[0-9]+\.[0-9]+\.[0-9]+) changelog")
RELEASE_BRANCH = "automation/weekly-release"
RELEASE_BOT = "github-actions[bot]"


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def list_items(path, **filters):
    query = urlencode({"per_page": 100, **filters})
    pages = json.loads(subprocess.check_output(["gh", "api", "--paginate", "--slurp", f"{path}?{query}"]))
    return [item for page in pages for item in page]


def version(tag):
    return tuple(map(int, tag[1:].split(".")))


def published_tags(repo):
    return {
        release["tag_name"] for release in list_items(f"repos/{repo}/releases")
        if not release["draft"] and STABLE_TAG.fullmatch(release["tag_name"])
    }


def merged_release_prs(repo, branch, first_parent):
    owner = repo.split("/", 1)[0]
    pulls = list_items(f"repos/{repo}/pulls", state="closed", base=branch, head=f"{owner}:{RELEASE_BRANCH}")
    for pull in pulls:
        title = RELEASE_TITLE.fullmatch(pull["title"])
        head = pull["head"]
        if (title and pull["merged_at"] and pull["merge_commit_sha"] in first_parent
                and (pull.get("user") or {}).get("login") == RELEASE_BOT
                and head["ref"] == RELEASE_BRANCH
                and (head.get("repo") or {}).get("full_name") == repo):
            yield title[1], pull["merge_commit_sha"], pull["title"]


def release_for_commit(repo, tag, commit, title, tags):
    if tag not in tags:
        return {"tag": tag, "merge-commit": commit, "pr-title": title}
    if git("rev-parse", f"refs/tags/{tag}^{{commit}}") != commit:
        raise SystemExit(f"{tag} already points to a different commit in {repo}.")
    return {"tag": tag}


def pending_release(repo, branch, published, tags):
    first_parent = set(git("rev-list", "--first-parent", "HEAD").splitlines())
    latest = max(map(version, published), default=None)

    def is_new(tag):
        return latest is None or version(tag) > latest

    candidates = {}
    if latest is not None:
        for tag in tags:
            if is_new(tag) and git("rev-parse", f"refs/tags/{tag}^{{commit}}") in first_parent:
                candidates[tag] = {"tag": tag}

    for tag, commit, title in merged_release_prs(repo, branch, first_parent):
        if is_new(tag):
            candidates[tag] = release_for_commit(repo, tag, commit, title, tags)

    if candidates:
        return candidates[min(candidates, key=version)]
    if latest is None:
        print("No stable GitHub Release exists yet. Use Publish to select an existing tag explicitly.")
    return {}


def main():
    repo, mode = os.environ["ADDON_REPOSITORY"], os.environ["RELEASE_MODE"]
    tags = {tag for tag in git("tag", "--list", "v*").splitlines() if STABLE_TAG.fullmatch(tag)}
    published = published_tags(repo)
    if mode == "publish":
        tag = os.environ["RELEASE_TAG"].strip()
        if tag not in tags:
            raise SystemExit(f"Choose an existing vX.Y.Z tag in {repo}.")
        expected_sha = os.environ["RELEASE_TAG_SHA"]
        ref = f"refs/tags/{tag}"
        commit_ref = f"{ref}^{{commit}}"
        if expected_sha and expected_sha not in {git("rev-parse", ref), git("rev-parse", commit_ref)}:
            raise SystemExit(f"{tag} changed since the event that triggered this run.")
        if tag in published:
            print(f"{repo} already has a GitHub Release for {tag}.")
            return
        plan = {"tag": tag}
    elif mode == "merged-pr":
        title, commit = os.environ["PR_TITLE"], os.environ["MERGE_COMMIT"]
        match = RELEASE_TITLE.fullmatch(title)
        if not match or commit not in git("rev-list", "--first-parent", "HEAD").splitlines():
            raise SystemExit("Expected a changelog PR merged into the default branch.")
        tag = match[1]
        if tag in published:
            print(f"{repo} already has a GitHub Release for {tag}.")
            return
        plan = release_for_commit(repo, tag, commit, title, tags)
    else:
        plan = pending_release(repo, os.environ["ADDON_BRANCH"], published, tags)

    if not plan:
        print(f"No pending release for {repo}.")
        return
    with Path(os.environ["GITHUB_OUTPUT"]).open("a", encoding="utf-8") as output:
        for key, value in plan.items():
            print(f"{key}={value}", file=output)


if __name__ == "__main__":
    main()
