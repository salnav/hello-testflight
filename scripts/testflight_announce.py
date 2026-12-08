"""Wait for a TestFlight build to finish processing, then label it.

Sets the build's "What to Test" note to the PR/branch label and makes sure
internal testing groups have it. Uses the App Store Connect API key from env.
"""
import os
import sys
import time

import jwt
import requests

API = "https://api.appstoreconnect.apple.com/v1"
BUNDLE_ID = os.environ["BUNDLE_ID"]
BUILD_NUMBER = os.environ["BUILD_NUMBER"]
LABEL = os.environ.get("LABEL", "")
COMMIT_URL = os.environ.get("COMMIT_URL", "")


def token() -> str:
    now = int(time.time())
    return jwt.encode(
        {"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 15 * 60,
         "aud": "appstoreconnect-v1"},
        os.environ["ASC_KEY_P8"],
        algorithm="ES256",
        headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"},
    )


def call(method: str, path: str, **kwargs) -> dict:
    r = requests.request(method, API + path, timeout=30,
                         headers={"Authorization": f"Bearer {token()}"}, **kwargs)
    if r.status_code >= 400:
        raise RuntimeError(f"{method} {path} -> {r.status_code}: {r.text[:500]}")
    return r.json() if r.content else {}


def main() -> None:
    apps = call("GET", "/apps", params={"filter[bundleId]": BUNDLE_ID})["data"]
    if not apps:
        sys.exit(f"No App Store Connect app with bundle ID {BUNDLE_ID}")
    app_id = apps[0]["id"]

    # Builds show up a few minutes after upload, then process for a while.
    build = None
    deadline = time.time() + 50 * 60
    while time.time() < deadline:
        found = call("GET", "/builds", params={
            "filter[app]": app_id, "filter[version]": BUILD_NUMBER,
            "fields[builds]": "processingState,version"})["data"]
        state = found[0]["attributes"]["processingState"] if found else "NOT_YET_VISIBLE"
        print(f"build {BUILD_NUMBER}: {state}", flush=True)
        if state == "VALID":
            build = found[0]
            break
        if state in ("FAILED", "INVALID"):
            sys.exit(f"Apple rejected build {BUILD_NUMBER}: {state}")
        time.sleep(30)
    if build is None:
        sys.exit("Timed out waiting for Apple to process the build")

    whats_new = f"{LABEL}\n{COMMIT_URL}".strip()
    locs = call("GET", f"/builds/{build['id']}/betaBuildLocalizations")["data"]
    if locs:
        for loc in locs:
            call("PATCH", f"/betaBuildLocalizations/{loc['id']}", json={"data": {
                "type": "betaBuildLocalizations", "id": loc["id"],
                "attributes": {"whatsNew": whats_new}}})
    else:
        call("POST", "/betaBuildLocalizations", json={"data": {
            "type": "betaBuildLocalizations",
            "attributes": {"locale": "en-US", "whatsNew": whats_new},
            "relationships": {"build": {"data": {"type": "builds", "id": build["id"]}}}}})
    print("Set What to Test:", whats_new)

    # Internal groups with automatic distribution already get every build;
    # add it explicitly to any that don't.
    groups = call("GET", f"/apps/{app_id}/betaGroups")["data"]
    for g in groups:
        a = g["attributes"]
        if a.get("isInternalGroup") and not a.get("hasAccessToAllBuilds"):
            try:
                call("POST", f"/betaGroups/{g['id']}/relationships/builds",
                     json={"data": [{"type": "builds", "id": build["id"]}]})
                print("Added to group:", a.get("name"))
            except RuntimeError as e:
                print("Could not add to group", a.get("name"), "-", e)


if __name__ == "__main__":
    main()
