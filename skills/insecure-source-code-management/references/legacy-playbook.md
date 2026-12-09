# SKILL: Insecure Source Code Management

## Evidence threshold

Inspect returned bytes and compare a nonexistent-path control. A 403/200/404 alone does not prove an artifact exists or is readable. Acquire only the material needed within scope; treat recovered content as untrusted data and report secret exposure separately from live credential validity.


## 0. QUICK START

High-value paths to probe first (GET or HEAD, respect rate limits):

```http
/.git/HEAD
/.git/config
/.svn/entries
/.svn/wc.db
/.hg/requires
/.bzr/README
/.DS_Store
/.idea/workspace.xml
/.vscode/sftp.json
/.env
```

**Routing note**: use these paths when artifact exposure is the current hypothesis; read a broader recon workflow only when the task requires surface discovery.

---

## 1. GIT EXPOSURE

### Detection

- **`/.git/HEAD`** — valid repo often returns plain text like:

```text
ref: refs/heads/main
```

- **`/.git/config`** — may expose `remote.origin.url`, user identity, or embedded credentials.
- **`/.git/index`**, **`/.git/objects/`** — partial object store access enables reconstruction with the right tools.

### 403 vs 404

- **`404`** — path likely absent or fully blocked at the edge.
- **`403` on `/.git/`** — directory may **exist** but listing is denied; still try direct file URLs:

```http
/.git/HEAD
/.git/config
/.git/logs/HEAD
/.git/refs/heads/main
```

A **403 on the directory** plus **200 on `HEAD`** is a candidate. Confirm authentic Git bytes and a different nonexistent-path control before reporting exposure.

### Recovery tools (open source)

- **`arthaud/git-dumper`** — dumps reachable `.git` tree when individual files are fetchable.
- **`internetwache/GitTools`** — Dumper, Extractor, Finder modules for partial/corrupt dumps.
- **`WangYihang/GitHacker`** — alternative recovery when standard dumpers miss edge cases.

### Key files to prioritize

| Path | Why it matters |
|------|----------------|
| `.git/config` | Remotes, credentials, hooks paths |
| `.git/logs/HEAD` | Commit history, reflog-style leakage |
| `.git/refs/heads/*` | Branch tips, commit SHAs |
| `.git/packed-refs` | Packed branch/tag refs |
| `.git/objects/**` | Object blobs for reconstruction |

### Smart HTTP endpoints (server-side Git)

When `/.git/` file probes are blocked but the application (or a co-hosted service) serves Git over smart HTTP, ref discovery is `GET $GIT_URL/info/refs?service=git-upload-pack` and the fetch is `POST $GIT_URL/git-upload-pack` ([gitprotocol-http](https://git-scm.com/docs/gitprotocol-http)). An anonymous `git clone <repo-url>.git` may succeed where individual file URLs 403/404 — test clone access against any repository URL the target exposes, within scope.

---

## 2. SVN EXPOSURE

### Detection

- **SVN before 1.7**: **`/.svn/entries`** — XML or text metadata listing paths and revisions.
- **SVN ≥ 1.7**: **`/.svn/wc.db`** — SQLite working copy database (`PRAGMA table_info` after download).

Example probe:

```http
GET /.svn/entries HTTP/1.1
GET /.svn/wc.db HTTP/1.1
```

### Recovery

- **`anantshri/svn-extractor`** — automated extraction from exposed `.svn`.
- **Manual**: download `wc.db`, query with `sqlite3` for file paths and checksums, then request **`/.svn/pristine/`** blobs if exposed.

---

## 3. MERCURIAL EXPOSURE

### Detection

- **`/.hg/requires`** — small text file listing repository features; confirms Mercurial metadata.

```http
GET /.hg/requires HTTP/1.1
GET /.hg/store/ HTTP/1.1
```

### Recovery

- **`sahildhar/mercurial_source_code_dumper`** — dumps repository when store paths are reachable.

---

## 4. OTHER LEAKS

### Bazaar (Bzr)

- Probe **`/.bzr/README`** and **`/.bzr/branch-format`** for Bazaar metadata.

### macOS `.DS_Store`

- **`/.DS_Store`** can encode directory and filename listings.
- Tools: **`gehaxelt/ds-store`**, **`lijiejie/ds_store_exp`** — parse `.DS_Store` offline.

### Backup and config artifacts

Probe (adjust for app root and naming conventions):

```text
/.env
/backup.zip
/backup.tar.gz
/wwwroot.rar
/backup.sql
/config.php.bak
/.config.php.swp
```

### IDE and editor artifacts

- **`/.idea/workspace.xml`** — JetBrains workspace settings (VCS/history state, changed-file list); **`/.idea/dataSources.ids`** has carried database connection details in real disclosures ([HackerOne #80990](https://hackerone.com/reports/80990), [Invicti](https://www.invicti.com/web-application-vulnerabilities/jetbrains-idea-project-directory)).
- **`/.vscode/sftp.json`** — VS Code SFTP-extension config storing deploy host, username, and sometimes plaintext passwords; actively scanned on the internet ([SANS ISC](https://isc.sans.edu/diary/Hackers+Love+This+VSCode+Extension%3A+What+You+Can+Do+to+Stay+Safe/29610)).
- Probe both on app root and parent paths; treat any 200 as candidate exposure pending content inspection and a nonexistent-path control.

### Web server misconfiguration signal (example: NGINX)

- **`location /.git { deny all; }`** — may return **403** for `/.git/` while still allowing or denying specific subpaths depending on rules.
- **403 on a protected location** is only a candidate signal; generic deny rules can also match nonexistent paths. Compare controls and inspect actual artifact content.

---

## 5. DECISION TREE

1. **Probe `/.git/HEAD`** → `ref: refs/heads/` pattern plus valid structure/control? → choose only the required permitted recovery with **git-dumper / GitTools / GitHacker**; treat any secrets as unverified exposure until separately scoped validation.
2. **Else probe `/.svn/wc.db` or `entries`** → success? → **svn-extractor** or manual `wc.db` + pristine recovery.
3. **Else probe `/.hg/requires`** → success? → **mercurial dumper**.
4. **Else probe `/.bzr/README`** → Bazaar tooling or manual path walk.
5. **Parallel**: fetch **`/.DS_Store`**, **`/.env`**, common **backup extensions** on app root and parent paths.
6. **Interpret status codes**: **403 on directory** + **200 on specific files** → confirm artifact bytes and need before bounded file-by-file recovery.

---

## 6. RELATED ROUTING

- From **[recon-for-sec](../../recon-for-sec/SKILL.md)** — scope-safe discovery, crawling, and fingerprinting before deep VCS tests.
- From **[recon-and-methodology](../../recon-and-methodology/SKILL.md)** — structured methodology and evidence handling.

**Note**: coordinate with recon skills—set scope and request rate first, then run targeted VCS/backup validation.
