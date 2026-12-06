# SPDX-License-Identifier: LGPL-2.1-or-later
#
# Resolve the current digest of a Docker Hub image with a HEAD request.
#
# Docker Hub does not count HEAD requests against the anonymous pull limit,
# unlike the manifest GETs done by "docker buildx imagetools inspect".
#
# Usage: hub-digest.py REPOSITORY TAG ACCEPT
# Prints the digest on success. Exit codes: 10 = rate limited (HTTP 429),
# 11 = unauthorized or not found, 12 = any other error.

import json
import sys
import urllib.error
import urllib.request

EXIT_RATE_LIMITED = 10
EXIT_NOT_FOUND = 11
EXIT_ERROR = 12


def fail(code, message):
    sys.stderr.write(message + "\n")
    sys.exit(code)


repo, tag, accept = sys.argv[1:4]
digest = None

try:
    token_url = "https://auth.docker.io/token?service=registry.docker.io&scope=repository:%s:pull" % repo
    with urllib.request.urlopen(token_url, timeout=15) as response:
        token = json.load(response)["token"]
    request = urllib.request.Request(
        "https://registry-1.docker.io/v2/%s/manifests/%s" % (repo, tag),
        method="HEAD",
        headers={"Authorization": "Bearer " + token, "Accept": accept})
    with urllib.request.urlopen(request, timeout=15) as response:
        digest = response.headers.get("Docker-Content-Digest")
except urllib.error.HTTPError as e:
    if e.code == 429:
        fail(EXIT_RATE_LIMITED, "HTTP 429")
    fail(EXIT_NOT_FOUND if e.code in (401, 403, 404) else EXIT_ERROR, "HTTP %d" % e.code)
except Exception as e:
    fail(EXIT_ERROR, str(e))

if not digest:
    fail(EXIT_ERROR, "no digest")
print(digest)
