# Jobs and maintenance (`xyops`)

Every scheduled job and every maintenance action on the apps host lives in [xyOps](https://github.com/pixlcore/xyops) (the successor of
Cronicle). Since 2026-11-27 there is no script library on disk: the script **is** the event's body, edited in the
xyOps editor, with a full copy of the event kept on every save (event → Revision History). This replaced CronMaster
(scheduler + script library) and the OliveTin Maintenance console (buttons). The desktop's **Jobs & maintenance**
tile opens it.

| Piece | Where |
|---|---|
| [`compose.yml`](compose.yml) | The xyOps conductor: unprivileged, no host pid namespace, no local worker (`XYOPS_xysat_local=false`), fixed address on the `proxy` network |
| [`sso.example.json`](sso.example.json) | `conf/sso.json`: trusted-header sign-in from Authentik forward auth, accepted only from Traefik's address; group `app-xyops` = admin |
| xySat on the host | The native xyOps agent (`/opt/xyops/satellite`, systemd `xysat.service`) — every event targets its server group `hearth`, so jobs run on the host itself with docker and the stack files at hand |
| [`bodies/`](bodies) | The event bodies (Shell Plugin scripts; Python bodies start with a python shebang) |
| [`tools/`](tools) | `xy.py` (API client, admin API key in `/root/.xyops-api-key`, `secret(title)` reads a vault entry), `push-bodies.py` (write a body file into its event), `xy-test.py` (run an event, poll, print the log tail) |

## How the pieces of xyOps are used

- **Fields → arguments.** Each event field (text, checkbox, select) arrives as an environment variable. Dangerous
  actions (reboot, docker prune, Traefik restart, DNS changes, stack apply) need a *confirm* checkbox.
- **Secret Vault → credentials.** Cloudflare DNS token, Portainer login, the Baïkal feeds password, HortusFox cron
  password: each vault entry is assigned to the events that need it and delivered as environment variables. No
  credential files for jobs on disk.
- **Buckets → state and shared code.** `calfeeds` holds the calendar-feed config (bucket data) and one state file per
  feed; `jobstate` holds other jobs' state files; `containers` feeds the Container control menu (refreshed every 10
  min); `sharedcode` holds modules several jobs import. A *Fetch Bucket* action stages files into the job directory at
  start and a *Store Bucket* action saves them back on success, so scripts read and write state in their working
  directory (`os.getcwd()`).
- **Workflows → schedules.** *Calendar feeds* (one trigger per feed → the single *Calendar feed sync* event with
  `feed=`), *Stack updates (weekly)* (check Wednesday 07:00, apply Sunday 02:30, local time zone — no UTC tricks).
- **Tickets → failures and follow-ups.** Every event opens a ticket on error (frequent jobs retry twice first); the
  stack-update check tags its job `updates` when something applies, which opens a maintenance ticket. Ticket mail goes
  out through the SMTP settings in `conf/overrides.json` (Resend here).
- **Output → data.** With the plugin's JSON option on, a line `{"xy":1, ...}` on stdout hands xyOps data, files (to
  store in a bucket), a table or tags.

## Gotchas

- xyOps expands `{{ ... }}` in an event body **before** the script runs, and there is no escape. Split Docker's Go
  templates so two braces never touch: shell `'{''{.Names}}'`, Python `"{" "{.Names}}"`. `push-bodies.py` refuses a
  body that contains `{{`.
- The body file is written outside the job directory; staged bucket files are in the job directory — use the working
  directory, not the script's own path.
- `run_event/v1/wait` drops after about 30 s; poll `get_job` instead (`xy-test.py` does).
- Vault variables are exported into the job; a name like `GIT_DIR` changes how tools behave (`export -n` it).
- Completion actions fire only on the final attempt of a retried job.
