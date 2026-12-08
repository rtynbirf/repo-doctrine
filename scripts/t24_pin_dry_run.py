#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T24 short-SHA/tag dry-run resolver. Read-only; never edits workflow files or refs."""
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
HEX_PREFIX = re.compile(r"^[0-9a-fA-F]{7,40}$")
TAG = re.compile(r"^v[0-9]+\\.[0-9]+\\.[0-9]+(?:[-+][0-9A-Za-z.-]+)?$")


class ApiError(Exception):
    pass


def api_get(path, token, opener=urllib.request.urlopen):
    req = urllib.request.Request(API + path, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        with opener(req, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise ApiError("GitHub API HTTP %d for %s" % (exc.code, path)) from exc
    except (OSError, ValueError) as exc:
        raise ApiError("GitHub API request failed for %s: %s" % (path, exc)) from exc


def resolve_tag_commit(repo, tag, token, opener=urllib.request.urlopen):
    encoded = urllib.parse.quote(tag, safe="")
    ref = api_get("/repos/%s/git/ref/tags/%s" % (repo, encoded), token, opener)
    obj = ref.get("object") or {}
    # Annotated tags can point to another tag object; peel safely with a small bound.
    for _ in range(8):
        if obj.get("type") == "commit":
            return obj.get("sha")
        if obj.get("type") != "tag" or not obj.get("sha"):
            raise ApiError("Tag %s does not resolve to a commit" % tag)
        tag_obj = api_get("/repos/%s/git/tags/%s" % (repo, obj["sha"]), token, opener)
        obj = tag_obj.get("object") or {}
    raise ApiError("Tag %s has excessive tag nesting" % tag)


def inspect(repo, ref, tag, token, opener=urllib.request.urlopen):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("repo must be owner/name")
    if not HEX_PREFIX.fullmatch(ref):
        raise ValueError("ref must be a 7-40 character hexadecimal SHA prefix")
    if not TAG.fullmatch(tag):
        raise ValueError("tag must be an exact semantic version such as v4.39.5")
    commit = api_get("/repos/%s/commits/%s" % (repo, ref.lower()), token, opener)
    full_sha = commit.get("sha", "")
    if not re.fullmatch(r"[0-9a-f]{40}", full_sha):
        raise ApiError("Commit endpoint returned no full 40-character SHA")
    if not full_sha.startswith(ref.lower()):
        raise ApiError("Resolved commit does not match requested prefix")
    tag_sha = resolve_tag_commit(repo, tag, token, opener)
    if not re.fullmatch(r"[0-9a-f]{40}", tag_sha or ""):
        raise ApiError("Tag endpoint returned no full 40-character commit SHA")
    return {
        "repo": repo,
        "input_ref": ref.lower(),
        "resolved_commit": full_sha,
        "tag": tag,
        "tag_commit": tag_sha,
        "verdict": "RESOLVED_AND_TAG_MATCH" if full_sha == tag_sha else "RESOLVED_BUT_TAG_MISMATCH",
        "read_only": True,
    }


def inspect_commit_only(repo, ref, token, opener=urllib.request.urlopen):
    """Resolve a short SHA without inventing a tag/version association."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("repo must be owner/name")
    if not HEX_PREFIX.fullmatch(ref):
        raise ValueError("ref must be a 7-40 character hexadecimal SHA prefix")
    commit = api_get("/repos/%s/commits/%s" % (repo, ref.lower()), token, opener)
    full_sha = commit.get("sha", "")
    if not re.fullmatch(r"[0-9a-f]{40}", full_sha) or not full_sha.startswith(ref.lower()):
        raise ApiError("Commit endpoint did not resolve the requested SHA prefix")
    return {"repo": repo, "input_ref": ref.lower(), "resolved_commit": full_sha,
            "verdict": "RESOLVED_COMMIT_NO_TAG", "tag_check": "NOT_PROVIDED",
            "read_only": True}


def inspect_many(items, token, *, max_items=250, opener=urllib.request.urlopen):
    """Run a bounded, sequential, read-only audit over explicit JSON records."""
    if not isinstance(items, list):
        raise ValueError("batch input must be a JSON array")
    if len(items) > max_items:
        raise ValueError("batch exceeds max_items=%d" % max_items)
    results = []
    for index, item in enumerate(items):
        if not isinstance(item, dict) or not {"repo", "ref"}.issubset(item) or set(item) - {"repo", "ref", "tag"}:
            results.append({"index": index, "verdict": "UNVERIFIED",
                            "error": "each item must contain repo and ref; tag is optional"})
            continue
        try:
            if item.get("tag"):
                result = inspect(item["repo"], item["ref"], item["tag"], token, opener)
            else:
                result = inspect_commit_only(item["repo"], item["ref"], token, opener)
            results.append({"index": index, **result})
        except (ApiError, ValueError, TypeError) as exc:
            results.append({"index": index, "repo": item.get("repo"),
                            "input_ref": item.get("ref"), "tag": item.get("tag"),
                            "verdict": "UNVERIFIED", "error": str(exc),
                            "read_only": True})
    counts = {name: sum(row["verdict"] == name for row in results)
              for name in ("RESOLVED_AND_TAG_MATCH", "RESOLVED_BUT_TAG_MISMATCH", "RESOLVED_COMMIT_NO_TAG", "UNVERIFIED")}
    return {"read_only": True, "checked": len(results), "counts": counts, "results": results}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", help="owner/name (single-object mode)")
    parser.add_argument("--ref", help="7-40 character commit SHA prefix (single-object mode)")
    parser.add_argument("--tag", help="exact tag, e.g. v4.39.5 (single-object mode)")
    parser.add_argument("--input-json", help="read-only batch JSON array of {repo, ref, tag} records")
    parser.add_argument("--max-items", type=int, default=250)
    parser.add_argument("--token", default=None, help="optional; otherwise GITHUB_TOKEN")
    args = parser.parse_args(argv)
    import os
    token = args.token or os.environ.get("GITHUB_TOKEN")
    if not token:
        print(json.dumps({"verdict": "UNVERIFIED", "error": "GITHUB_TOKEN is required"}, sort_keys=True))
        return 2
    try:
        if args.input_json:
            if any((args.repo, args.ref, args.tag)):
                raise ValueError("--input-json cannot be combined with --repo/--ref/--tag")
            with open(args.input_json, "r", encoding="utf-8") as handle:
                items = json.load(handle)
            result = inspect_many(items, token, max_items=args.max_items)
            print(json.dumps(result, sort_keys=True))
            return 1 if result["counts"]["RESOLVED_BUT_TAG_MISMATCH"] else (2 if result["counts"]["UNVERIFIED"] else 0)
        if not all((args.repo, args.ref, args.tag)):
            raise ValueError("single mode requires --repo, --ref and --tag")
        result = inspect(args.repo, args.ref, args.tag, token)
    except (ApiError, ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"verdict": "UNVERIFIED", "error": str(exc)}, sort_keys=True))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if result["verdict"] == "RESOLVED_AND_TAG_MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
