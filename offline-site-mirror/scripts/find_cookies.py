#!/usr/bin/env python3
"""
find_cookies.py — locate a logged-in session for a domain across local browsers
and emit a Netscape cookie jar (for use with `curl -b` / `wget --load-cookies`).

Why this exists: an automated/headless browser almost never shares cookies with
the user's real browser profile, so authenticated pages redirect to a login wall.
The fastest path to an authenticated download is to reuse the session the user
already has in one of their everyday browsers.

Browser coverage (macOS):
  - Firefox family: cookies.sqlite stores values in PLAINTEXT. Always try this
    first — no decryption, no Keychain prompt. In practice it's the winner.
  - Chromium family (Chrome, Arc, Brave, Edge, Chromium, Vivaldi): values are
    AES-128-CBC encrypted under a per-app "<App> Safe Storage" Keychain key.
    Decryption uses the `openssl` CLI so there are no Python crypto deps, but it
    triggers a Keychain access prompt the user must approve.
  - Safari: Cookies.binarycookies (Apple binary format), parsed directly.

Usage:
    python3 find_cookies.py <domain> [--out cookies.txt] [--print]

`<domain>` is a substring match on the cookie host (e.g. "growth.design").
Prefer the browser whose match contains a real *session* cookie (a name hinting
at session/auth/token/sid), not just CSRF/analytics crumbs — a CSRF-only match
means that browser is NOT actually logged in.

Security: the output file contains a live session token. Treat it like a
password and delete it when the download is done.
"""
import os, sys, glob, sqlite3, subprocess, shutil, tempfile, struct, argparse, hashlib, datetime

HOME = os.path.expanduser("~")

# name fragments that suggest an actual auth/session cookie (vs csrf/analytics)
SESSION_HINTS = ("session", "auth", "token", "sid", "sess", "login", "jwt", "access")

def looks_like_session(name):
    n = name.lower()
    return any(h in n for h in SESSION_HINTS) and "csrf" not in n

# ---------------------------------------------------------------- Firefox ----
def firefox_cookies(domain):
    out = []
    roots = glob.glob(f"{HOME}/Library/Application Support/Firefox/Profiles/*/cookies.sqlite")
    roots += glob.glob(f"{HOME}/Library/Application Support/*/Profiles/*/cookies.sqlite")  # forks
    for db in sorted(set(roots)):
        tmp = tempfile.mktemp(suffix=".sqlite")
        try:
            shutil.copy(db, tmp)
            con = sqlite3.connect(tmp); con.row_factory = sqlite3.Row
            rows = con.execute(
                "SELECT name, host, path, value, isSecure, isHttpOnly, expiry "
                "FROM moz_cookies WHERE host LIKE ?", (f"%{domain}%",)).fetchall()
            con.close()
            for r in rows:
                out.append(dict(name=r["name"], host=r["host"], path=r["path"],
                                value=r["value"], secure=bool(r["isSecure"]),
                                expiry=r["expiry"] or 2000000000))
        except Exception:
            pass
        finally:
            if os.path.exists(tmp): os.remove(tmp)
    return out

# --------------------------------------------------------------- Chromium ----
CHROMIUM_APPS = {
    "Chrome":  ("Google/Chrome", "Chrome"),
    "Arc":     ("Arc/User Data", "Arc"),
    "Brave":   ("BraveSoftware/Brave-Browser", "Brave"),
    "Edge":    ("Microsoft Edge", "Microsoft Edge"),
    "Chromium":("Chromium", "Chromium"),
    "Vivaldi": ("Vivaldi", "Vivaldi"),
}

def keychain_key(safe_storage_service):
    """Fetch the '<App> Safe Storage' password from the login Keychain and derive
    the AES key (PBKDF2-HMAC-SHA1, salt 'saltysalt', 1003 iters, 16 bytes)."""
    try:
        pw = subprocess.run(
            ["security", "find-generic-password", "-w", "-s", f"{safe_storage_service} Safe Storage"],
            capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception:
        pw = ""
    if not pw:
        return None
    return hashlib.pbkdf2_hmac("sha1", pw.encode(), b"saltysalt", 1003, dklen=16)

def chromium_decrypt(enc, key):
    """Decrypt a Chromium 'v10' cookie value on macOS via openssl (no py-crypto)."""
    if not enc or enc[:3] != b"v10":
        return None
    ct = enc[3:]
    iv = b" " * 16
    try:
        p = subprocess.run(
            ["openssl", "enc", "-d", "-aes-128-cbc", "-nopad",
             "-K", key.hex(), "-iv", iv.hex()],
            input=ct, capture_output=True, timeout=30)
        pt = p.stdout
    except Exception:
        return None
    if not pt:
        return None
    # strip PKCS7 padding
    pad = pt[-1]
    if 1 <= pad <= 16:
        pt = pt[:-pad]
    # newer Chrome prepends a 32-byte SHA256 domain hash; drop if undecodable
    try:
        return pt.decode("utf-8")
    except UnicodeDecodeError:
        try:
            return pt[32:].decode("utf-8")
        except Exception:
            return None

def chromium_cookies(domain):
    results = {}  # app -> list
    for app, (subpath, service) in CHROMIUM_APPS.items():
        base = f"{HOME}/Library/Application Support/{subpath}"
        dbs = glob.glob(f"{base}/*/Cookies") + glob.glob(f"{base}/Cookies")
        if not dbs:
            continue
        key = None
        found = []
        for db in dbs:
            tmp = tempfile.mktemp(suffix=".db")
            try:
                shutil.copy(db, tmp)
                con = sqlite3.connect(tmp)
                rows = con.execute(
                    "SELECT name, host_key, path, encrypted_value, is_secure, has_expires, expires_utc "
                    "FROM cookies WHERE host_key LIKE ?", (f"%{domain}%",)).fetchall()
                con.close()
                if rows and key is None:
                    key = keychain_key(service)
                    if key is None:
                        break  # user denied Keychain / no key; skip this app
                for name, host, path, enc, secure, has_exp, exp in rows:
                    val = chromium_decrypt(enc, key) if key else None
                    if val is None:
                        continue
                    # chrome epoch (1601) microseconds -> unix seconds
                    unix_exp = int(exp/1e6 - 11644473600) if has_exp and exp else 2000000000
                    found.append(dict(name=name, host=host, path=path, value=val,
                                      secure=bool(secure), expiry=unix_exp))
            except Exception:
                pass
            finally:
                if os.path.exists(tmp): os.remove(tmp)
        if found:
            results[app] = found
    return results

# ----------------------------------------------------------------- Safari ----
def safari_cookies(domain):
    paths = [
        f"{HOME}/Library/Containers/com.apple.Safari/Data/Library/Cookies/Cookies.binarycookies",
        f"{HOME}/Library/Cookies/Cookies.binarycookies",
    ]
    out = []
    for path in paths:
        if not os.path.exists(path):
            continue
        try:
            data = open(path, "rb").read()
        except Exception:
            continue
        if data[:4] != b"cook":
            continue
        try:
            npages = struct.unpack(">I", data[4:8])[0]
            page_sizes = [struct.unpack(">I", data[8+4*i:12+4*i])[0] for i in range(npages)]
            off = 8 + 4*npages
            pages = []
            for sz in page_sizes:
                pages.append(data[off:off+sz]); off += sz
            for page in pages:
                ncook = struct.unpack("<I", page[4:8])[0]
                offs = [struct.unpack("<I", page[8+4*i:12+4*i])[0] for i in range(ncook)]
                for co in offs:
                    c = page[co:]
                    clen = struct.unpack("<I", c[0:4])[0]
                    c = c[:clen]
                    flags = struct.unpack("<I", c[8:12])[0]
                    url_off = struct.unpack("<I", c[16:20])[0]
                    name_off = struct.unpack("<I", c[20:24])[0]
                    path_off = struct.unpack("<I", c[24:28])[0]
                    val_off = struct.unpack("<I", c[28:32])[0]
                    exp = struct.unpack("<d", c[40:48])[0]
                    def cstr(o):
                        e = c.index(b"\x00", o); return c[o:e].decode("utf-8", "replace")
                    host = cstr(url_off)
                    if domain not in host:
                        continue
                    out.append(dict(name=cstr(name_off), host=host, path=cstr(path_off),
                                    value=cstr(val_off), secure=bool(flags & 1),
                                    expiry=int(exp + 978307200)))  # mac epoch -> unix
        except Exception:
            pass
    return out

# ------------------------------------------------------------ jar + main ----
def write_jar(cookies, out_path):
    lines = ["# Netscape HTTP Cookie File"]
    for c in cookies:
        host = c["host"]
        incl = "TRUE" if host.startswith(".") else "FALSE"
        secure = "TRUE" if c["secure"] else "FALSE"
        lines.append("\t".join([host, incl, c["path"], secure,
                                str(int(c["expiry"])), c["name"], c["value"]]))
    open(out_path, "w").write("\n".join(lines) + "\n")

def summarize(label, cookies):
    names = [c["name"] for c in cookies]
    sess = [n for n in names if looks_like_session(n)]
    tag = "  <-- has session cookie" if sess else "  (no session cookie — probably NOT logged in)"
    return f"  {label:18s} {len(cookies):2d} cookies: {', '.join(names[:6])}{tag}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("domain")
    ap.add_argument("--out", default=None, help="write cookie jar here")
    ap.add_argument("--print", action="store_true", dest="show", help="print candidates and exit")
    args = ap.parse_args()

    candidates = {}
    ff = firefox_cookies(args.domain)
    if ff: candidates["Firefox"] = ff
    for app, cks in chromium_cookies(args.domain).items():
        candidates[app] = cks
    sf = safari_cookies(args.domain)
    if sf: candidates["Safari"] = sf

    if not candidates:
        print(f"No cookies for '{args.domain}' found in any local browser.", file=sys.stderr)
        print("The user may need to log in first, or is using a browser we don't scan.", file=sys.stderr)
        sys.exit(2)

    print(f"Cookie candidates for '{args.domain}':", file=sys.stderr)
    for label, cks in candidates.items():
        print(summarize(label, cks), file=sys.stderr)

    # pick the browser with a session cookie; tie-break by most cookies. Firefox
    # first because its values need no decryption.
    def score(item):
        label, cks = item
        has_sess = any(looks_like_session(c["name"]) for c in cks)
        return (has_sess, label == "Firefox", len(cks))
    best_label, best = max(candidates.items(), key=score)
    print(f"\nSelected: {best_label}", file=sys.stderr)

    if args.show and not args.out:
        return
    out = args.out or f"/tmp/{args.domain.replace('.', '_')}_cookies.txt"
    write_jar(best, out)
    print(out)  # stdout = jar path, for scripting

if __name__ == "__main__":
    main()
