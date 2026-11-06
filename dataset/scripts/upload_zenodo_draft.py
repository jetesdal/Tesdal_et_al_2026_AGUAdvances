#!/usr/bin/env python3
"""Check or upload README.md and the two archives to one unpublished draft.

Default: local checks only. Use --check-access for a read-only account check,
--upload to upload, or --sync-draft to clean up an existing draft while keeping
both archives. Enter a Zenodo deposit:write token at
the private prompt (or set ZENODO_ACCESS_TOKEN). No publication or metadata
changes are implemented. See https://developers.zenodo.org/#quickstart-upload.
"""

import argparse
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import getpass
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import quote, urlsplit
import unicodedata
import warnings


DATASET_DIR = Path(__file__).resolve().parents[1]
CHECKSUM_NAME = "FILE_SHA256SUMS"
BUNDLE_FILES = ("README.md", "tesdal26_facts_output.tgz", "tesdal26_supporting_data.tgz")
ARCHIVE_FILES = BUNDLE_FILES[1:]
SIDECAR_FILES = (
    "EXTERNAL_SOURCES.md", "FIGURE_OUTPUTS.csv", "FILE_SHA256SUMS", "RESULT_COVERAGE.csv",
    "SOURCE_BUILD_SUMMARY.json", "SOURCE_DATA.md", "SOURCE_MANIFEST.csv", "SOURCE_SHA256SUMS",
    "dataset_spec.json", "environment.yml", "requirements.txt",
)
MAX_BYTES = 50_000_000_000
BLOCK_SIZE = 1024 * 1024
USER_AGENT = "Tesdal26-ZenodoUploader/1.0"
NETWORK_HELP = "https://support.zenodo.org/help/en-gb/13-policies/29-why-is-my-ip-address-blocked"


class UploadError(Exception):
    """An actionable error that contains no authentication details."""


@dataclass(frozen=True)
class CheckedFile:
    path: Path
    size: int
    sha256: str
    md5: str
    fingerprint: tuple


def fingerprint(stat):
    return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)


def unchanged(item):
    if item.path.is_symlink() or fingerprint(item.path.stat()) != item.fingerprint:
        raise UploadError(f"Local file changed after checking: {item.path.name}. Run again.")


def check_bundle(dist):
    """Validate the three upload files using the internal checksum manifest."""
    dist = dist.resolve()
    manifest = dist / CHECKSUM_NAME
    if manifest.is_symlink() or not manifest.is_file():
        raise UploadError(f"Missing regular checksum file: {manifest}")
    manifest_bytes = manifest.read_bytes()
    try:
        lines = manifest_bytes.decode("utf-8").splitlines()
    except UnicodeDecodeError:
        raise UploadError("The checksum file must contain UTF-8 text.") from None
    expected = {}
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        match = re.fullmatch(r"([a-fA-F0-9]{64}) [ *](.+)", line)
        if not match:
            raise UploadError(f"Invalid checksum entry on line {number}.")
        digest, name = match.groups()
        if (name in (".", "..", CHECKSUM_NAME) or "/" in name or "\\" in name
                or any(ord(char) < 32 or ord(char) == 127 for char in name)):
            raise UploadError(f"Checksum entry must be a plain filename on line {number}.")
        if name in expected:
            raise UploadError(f"Duplicate checksum entry: {name}")
        expected[name] = digest.lower()
    missing = set(BUNDLE_FILES) - set(expected)
    if missing:
        raise UploadError("The checksum file is missing required entries: " + ", ".join(sorted(missing)))
    expected = {name: expected[name] for name in BUNDLE_FILES}
    total = 0
    for name in expected:
        path = dist / name
        if path.is_symlink() or not path.is_file():
            raise UploadError(f"Missing regular bundle file: {name}")
        total += path.stat().st_size
    if total > MAX_BYTES:
        raise UploadError("The bundle exceeds Zenodo's default 50 GB record limit.")
    checked = []
    for name, digest in expected.items():
        path = dist / name
        print(f"Checking {name} ({path.stat().st_size:,} bytes)...", flush=True)
        sha256 = hashlib.sha256()
        md5 = hashlib.md5()
        with path.open("rb") as source:
            before = fingerprint(os.fstat(source.fileno()))
            while True:
                chunk = source.read(BLOCK_SIZE)
                if not chunk:
                    break
                sha256.update(chunk)
                md5.update(chunk)
            if before != fingerprint(os.fstat(source.fileno())):
                raise UploadError(f"Local file changed while checking: {name}")
        if sha256.hexdigest() != digest:
            raise UploadError(f"SHA-256 check failed: {name}. No upload was started.")
        item = CheckedFile(path, before[2], sha256.hexdigest(), md5.hexdigest(), before)
        unchanged(item)
        checked.append(item)
    print(f"Verified {len(checked)} files, {total:,} bytes in total.", flush=True)
    return checked


def same_host_url(url, server):
    if not isinstance(url, str):
        raise UploadError("Zenodo returned an invalid link.")
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or parsed.netloc != urlsplit(server).netloc
            or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment):
        raise UploadError("Refusing a Zenodo link outside the selected HTTPS server.")
    return url


def error_diagnostic(status, data, token, server):
    """Return a bounded, token-redacted explanation; never dump HTML/headers."""
    text = data.decode("utf-8", errors="replace").replace(token, "[redacted]")
    if "restricted due to unusual traffic from your network" in text.lower():
        reference = re.search(r"\b[0-9a-fA-F]{32}\b", text)
        detail = f" Support reference: {reference.group().lower()}." if reference else ""
        return (f"Zenodo blocked access from this network because of unusual traffic (HTTP {status})."
                f"{detail} See {NETWORK_HELP}")
    message = ""
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict) and isinstance(parsed.get("message"), str):
            message = parsed["message"].replace(token, "[redacted]")
    except json.JSONDecodeError:
        pass
    if message:
        # Remove escape sequences, newlines and invisible control/format chars.
        message = "".join(" " if unicodedata.category(char).startswith("C") else char
                          for char in message)
        message = " ".join(message.split())[:400]
    detail = f" {message}" if message else ""
    if status == 401:
        guidance = f" Check that the token is current and was created on {server}."
    elif status == 403:
        guidance = (f" Check that the token was created on {server}, has deposit:write,"
                    " and the account email is confirmed. A network restriction can also cause this."
                    " Publishing permission is not needed.")
    else:
        guidance = ""
    return f"Zenodo returned HTTP {status}.{detail}{guidance} No automatic retry was made."


class ZenodoClient:
    def __init__(self, server, token):
        self.server = server
        self.token = token

    def _request(self, method, url, payload=None, file=None):
        same_host_url(url, self.server)
        headers = {"Authorization": f"Bearer {self.token}", "Accept": "application/json",
                   "User-Agent": USER_AGENT}
        body = None
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if file is not None:
            unchanged(file)
            body = file.path.open("rb")
            if fingerprint(os.fstat(body.fileno())) != file.fingerprint:
                body.close()
                raise UploadError(f"Local file changed before upload: {file.path.name}")
            headers["Content-Type"] = "application/octet-stream"
            headers["Content-Length"] = str(file.size)
        parsed = urlsplit(url)
        connection = http.client.HTTPSConnection(parsed.netloc, timeout=120, blocksize=BLOCK_SIZE)
        try:
            # http.client never follows redirects, so the token stays on this host.
            connection.request(method, parsed.path, body=body, headers=headers)
            response = connection.getresponse()
            data = response.read(2_000_001)
            if response.status < 200 or response.status >= 300:
                raise UploadError(error_diagnostic(response.status, data, self.token, self.server))
            if len(data) > 2_000_000:
                raise UploadError("Zenodo returned an unexpectedly large response.")
            if response.status == 204 and method == "DELETE":
                return None
            if file is not None and fingerprint(os.fstat(body.fileno())) != file.fingerprint:
                raise UploadError(f"Local file changed during upload: {file.path.name}")
            try:
                return json.loads(data)
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise UploadError("Zenodo returned an invalid JSON response.") from None
        except (OSError, http.client.HTTPException):
            # Never include exception text, response bodies, or headers: they may
            # contain credentials. A lost create response needs dashboard review.
            action = "creating a draft" if method == "POST" else "contacting Zenodo"
            raise UploadError(f"Connection failed while {action}. Check My uploads before retrying.") from None
        finally:
            if file is not None:
                body.close()
            connection.close()

    def check_access(self):
        result = self._request("GET", self.server + "/api/deposit/depositions")
        if not isinstance(result, list):
            raise UploadError("Zenodo returned an invalid account upload listing.")

    def create(self):
        return self._request("POST", self.server + "/api/deposit/depositions", payload={})

    def draft(self, deposition_id):
        return self._request("GET", f"{self.server}/api/deposit/depositions/{deposition_id}")

    def files(self, deposition_id):
        return self._request("GET", f"{self.server}/api/deposit/depositions/{deposition_id}/files")

    def upload(self, bucket, item):
        return self._request("PUT", bucket.rstrip("/") + "/" + quote(item.path.name, safe=""), file=item)

    def delete_file(self, deposition_id, remote):
        url = deletion_url(self.server, deposition_id, remote)
        return self._request("DELETE", url)


def positive_id(value):
    try:
        result = int(value)
    except (TypeError, ValueError):
        raise UploadError("The deposition ID must be a positive integer.") from None
    if isinstance(value, bool) or result <= 0 or str(result) != str(value):
        raise UploadError("The deposition ID must be a positive integer.")
    return result


def read_state(path, server):
    if not path.exists():
        return None
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise UploadError("The upload state is invalid; inspect it before retrying.") from None
    if not isinstance(state, dict) or state.get("server") != server:
        raise UploadError("Upload state belongs to another server; use a separate --state-file.")
    return positive_id(state.get("deposition_id"))


def save_state(path, server, deposition_id, draft_url):
    state = {"server": server, "deposition_id": deposition_id, "draft_url": draft_url}
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", dir=path.parent, prefix=".zenodo-state-",
                                         encoding="utf-8", delete=False) as destination:
            temporary = Path(destination.name)
            json.dump(state, destination, indent=2)
            destination.write("\n")
            destination.flush()
            os.fsync(destination.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def inspect_draft(draft, server, requested_id=None):
    if not isinstance(draft, dict) or draft.get("submitted") is not False or draft.get("state") == "done":
        raise UploadError("Refusing to upload: the record is published or its draft status is unknown.")
    deposition_id = positive_id(draft.get("id"))
    if requested_id is not None and requested_id != deposition_id:
        raise UploadError("Zenodo returned a different deposition ID.")
    links = draft.get("links")
    if not isinstance(links, dict):
        raise UploadError("Zenodo returned no draft links.")
    bucket = same_host_url(links.get("bucket"), server)
    if not re.fullmatch(r"/api/files/[A-Za-z0-9-]+/?", urlsplit(bucket).path):
        raise UploadError("Zenodo returned an unexpected file bucket link.")
    draft_url = same_host_url(links.get("html", f"{server}/uploads/{deposition_id}"), server)
    return deposition_id, bucket, draft_url


def remote_matches(remote, item):
    if not isinstance(remote, dict):
        return False
    size = remote.get("filesize", remote.get("size"))
    if isinstance(size, bool) or not isinstance(size, (int, float, str)):
        return False
    size_text = str(size)
    if not re.fullmatch(r"-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?", size_text):
        return False
    try:
        numeric_size = Decimal(size_text)
        valid_size = (numeric_size.is_finite() and numeric_size >= 0
                      and numeric_size == numeric_size.to_integral_value()
                      and numeric_size == item.size)
    except InvalidOperation:
        return False
    checksum = remote.get("checksum", "")
    if not isinstance(checksum, str):
        return False
    if checksum.startswith("md5:"):
        checksum = checksum[4:]
    return valid_size and checksum.lower() == item.md5


def remote_file_map(entries):
    if not isinstance(entries, list):
        raise UploadError("Zenodo returned an invalid file listing.")
    result = {}
    ids = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise UploadError("Zenodo returned an invalid file entry.")
        name = entry.get("filename", entry.get("key"))
        if not isinstance(name, str) or not name or name in result:
            raise UploadError("Zenodo returned an invalid or duplicate filename.")
        file_id = entry.get("id")
        if file_id is not None:
            if not isinstance(file_id, str) or file_id in ids:
                raise UploadError("Zenodo returned an invalid or duplicate file ID.")
            ids.add(file_id)
        result[name] = entry
    return result


def deletion_url(server, deposition_id, remote):
    """Construct an allowed file deletion URL, never an archive or remote link."""
    name = remote.get("filename", remote.get("key"))
    if name not in ("README.md", *SIDECAR_FILES):
        raise UploadError("Refusing to delete an archive or an unexpected file.")
    file_id = remote.get("id")
    if not isinstance(file_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", file_id):
        raise UploadError("Zenodo returned an invalid file ID; no deletion was attempted.")
    return f"{server}/api/deposit/depositions/{positive_id(deposition_id)}/files/{file_id}"


def verify_final_files(checked, client, deposition_id):
    final_by_name = remote_file_map(client.files(deposition_id))
    if set(final_by_name) != set(BUNDLE_FILES):
        raise UploadError("The draft does not contain exactly README.md and the two archives.")
    for item in checked:
        unchanged(item)
        if not remote_matches(final_by_name.get(item.path.name), item):
            raise UploadError(f"Final remote verification failed: {item.path.name}")


def upload_bundle(checked, client, state_path, deposition_id=None):
    saved_id = read_state(state_path, client.server)
    if deposition_id is not None:
        deposition_id = positive_id(deposition_id)
        if saved_id is not None and saved_id != deposition_id:
            raise UploadError("Saved draft ID differs; use a separate --state-file to keep both drafts.")
    else:
        deposition_id = saved_id
    for item in checked:
        unchanged(item)
    if deposition_id is None:
        print("Creating one unpublished Zenodo draft...", flush=True)
        draft = client.create()
    else:
        print(f"Resuming draft {deposition_id}...", flush=True)
        draft = client.draft(deposition_id)
    deposition_id, bucket, draft_url = inspect_draft(draft, client.server, deposition_id)
    print(f"Draft {deposition_id}: {draft_url}", flush=True)
    # Persist before any file upload. Do not retry draft creation automatically.
    save_state(state_path, client.server, deposition_id, draft_url)
    remote_by_name = remote_file_map(client.files(deposition_id))
    local_names = {item.path.name for item in checked}
    if set(remote_by_name) - local_names:
        raise UploadError("The draft has extra files. Use --sync-draft for the requested three-file cleanup.")
    for item in checked:
        remote = remote_by_name.get(item.path.name)
        if remote is not None and not remote_matches(remote, item):
            raise UploadError(f"Remote file differs: {item.path.name}. Nothing was replaced.")
    for item in checked:
        unchanged(item)
        if item.path.name in remote_by_name:
            print(f"Already verified: {item.path.name}", flush=True)
            continue
        print(f"Uploading {item.path.name} ({item.size:,} bytes)...", flush=True)
        uploaded = client.upload(bucket, item)
        if not remote_matches(uploaded, item):
            raise UploadError(f"Uploaded size/MD5 did not match: {item.path.name}. Inspect the draft.")
        unchanged(item)
        print(f"Uploaded and verified: {item.path.name}", flush=True)
    verify_final_files(checked, client, deposition_id)
    print(f"All {len(checked)} files verified in one unpublished draft.\n{draft_url}", flush=True)
    print("Authors, licensing, and other metadata still need review in Zenodo. Nothing was published.")


def sync_draft(checked, client, state_path, deposition_id=None):
    """Keep the verified archives, replace README if needed, and remove sidecars."""
    saved_id = read_state(state_path, client.server)
    if deposition_id is not None:
        deposition_id = positive_id(deposition_id)
        if saved_id is not None and saved_id != deposition_id:
            raise UploadError("Saved draft ID differs; use a separate --state-file to keep both drafts.")
    else:
        deposition_id = saved_id
    if deposition_id is None:
        raise UploadError("--sync-draft needs an existing saved draft or --deposition-id; it never creates one.")
    local = {item.path.name: item for item in checked}
    if len(checked) != len(BUNDLE_FILES) or set(local) != set(BUNDLE_FILES):
        raise UploadError("Sync requires exactly README.md and the two checked archives.")
    for item in checked:
        unchanged(item)
    draft = client.draft(deposition_id)
    deposition_id, bucket, draft_url = inspect_draft(draft, client.server, deposition_id)
    remote = remote_file_map(client.files(deposition_id))
    if set(remote) - set(BUNDLE_FILES) - set(SIDECAR_FILES):
        raise UploadError("The draft has unexpected files; no files were changed.")
    for name in ARCHIVE_FILES:
        if not remote_matches(remote.get(name), local[name]):
            raise UploadError(f"Archive verification failed: {name}. No files were changed or re-uploaded.")
    readme = local["README.md"]
    replace_readme = not remote_matches(remote.get("README.md"), readme)
    removals = [remote[name] for name in SIDECAR_FILES if name in remote]
    if replace_readme and "README.md" in remote:
        removals.insert(0, remote["README.md"])
    # Validate every planned deletion before making any remote change. Deletions
    # use safe IDs on this server; no links from a file entry are followed.
    for entry in removals:
        deletion_url(client.server, deposition_id, entry)
    for item in checked:
        unchanged(item)
    save_state(state_path, client.server, deposition_id, draft_url)
    print("Both existing archives verified. They will remain in place.", flush=True)
    if replace_readme:
        if "README.md" in remote:
            print("Replacing README.md...", flush=True)
            client.delete_file(deposition_id, remote["README.md"])
        else:
            print("Adding README.md...", flush=True)
        uploaded = client.upload(bucket, readme)
        if not remote_matches(uploaded, readme):
            raise UploadError("Uploaded README.md did not match its local size and checksum. Inspect the draft.")
        unchanged(readme)
    else:
        print("README.md already matches.", flush=True)
    for name in SIDECAR_FILES:
        if name in remote:
            print(f"Removing {name}...", flush=True)
            client.delete_file(deposition_id, remote[name])
    verify_final_files(checked, client, deposition_id)
    print(f"Exactly three files verified in the unpublished draft.\n{draft_url}", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=DATASET_DIR / "dist", help="Bundle folder")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--upload", action="store_true", help="Check access, verify locally, and upload to an unpublished draft")
    action.add_argument("--check-access", action="store_true", help="Check authenticated read access only; no file checks or draft changes")
    action.add_argument("--sync-draft", action="store_true", help="Keep verified archives, update README, and remove the eleven old sidecars from an existing draft")
    parser.add_argument("--sandbox", action="store_true", help="Use sandbox.zenodo.org (separate account/token)")
    parser.add_argument("--deposition-id", help="Resume a specific unpublished draft")
    parser.add_argument("--state-file", type=Path, default=DATASET_DIR / "zenodo_upload_state.json",
                        help="Local draft ID state, outside the distribution folder")
    args = parser.parse_args(argv)
    try:
        if args.deposition_id is not None:
            positive_id(args.deposition_id)
        if not args.upload and not args.check_access and not args.sync_draft:
            check_bundle(args.dist)
            print("Local check complete. No network request or account change was made.")
            print("Run with --upload to upload these files to one unpublished draft.")
            return 0
        server = "https://sandbox.zenodo.org" if args.sandbox else "https://zenodo.org"
        state_path = args.state_file.resolve()
        if args.upload or args.sync_draft:
            if state_path == args.dist.resolve() or args.dist.resolve() in state_path.parents:
                raise UploadError("The upload state file must be outside the distribution folder.")
            saved_id = read_state(state_path, server)
            if saved_id is not None and args.deposition_id is not None and saved_id != positive_id(args.deposition_id):
                raise UploadError("Saved draft ID differs; use a separate --state-file to keep both drafts.")
            if args.sync_draft and saved_id is None and args.deposition_id is None:
                raise UploadError("--sync-draft needs an existing saved draft or --deposition-id; it never creates one.")
        token = os.environ.get("ZENODO_ACCESS_TOKEN")
        if not token:
            if not sys.stdin.isatty():
                raise UploadError("Run in an interactive terminal for the private token prompt, or set ZENODO_ACCESS_TOKEN.")
            # getpass normally warns and falls back to echoed input if terminal
            # controls fail. Refuse that fallback so credentials stay private.
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                try:
                    token = getpass.getpass("Zenodo token (deposit:write only; hidden): ")
                except getpass.GetPassWarning:
                    raise UploadError("A private token prompt is unavailable; use a normal terminal or ZENODO_ACCESS_TOKEN.") from None
        if not token or not token.isascii() or any(not char.isprintable() or char.isspace() for char in token):
            raise UploadError("The access token is empty or contains invalid characters.")
        client = ZenodoClient(server, token)
        print("Checking Zenodo account access...", flush=True)
        client.check_access()
        print("Authenticated read access works. This does not confirm permission to create a draft.", flush=True)
        if args.check_access:
            print("No local files were checked and no draft or account changes were made.")
            return 0
        checked = check_bundle(args.dist)
        if args.sync_draft:
            sync_draft(checked, client, state_path, args.deposition_id)
        else:
            upload_bundle(checked, client, state_path, args.deposition_id)
        return 0
    except UploadError as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 1
    except OSError:
        print("Stopped: a local file could not be read or the draft state could not be saved.", file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("Stopped. Saved draft files can be checked and resumed by running again.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
