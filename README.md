# release-kit

A small Make pipeline that turns a git range into a launch kit: a changelog, a short release post, and an X thread. It is the same shape as `studio-pipeline/one-prompt`: switches in `config/pipeline.mk` (every one set with `?=`), prompts in `config/`, Python standard-library scripts in `scripts/`, and staged files in `out/`.

`out/02-changelog.md` is the human checkpoint. Edit it and run `make` again. Stages 01 and 02 stay put, and the blog post and the X thread rebuild from the edit. The blog and the thread both read the changelog and the tone stamp, and the thread does not read the blog, so `make -j2` runs those two stages together.

Model calls go to xAI's OpenAI-compatible chat endpoint (`CHAT_URL`) with the key in the environment variable named by `KEY_ENV` (default `XAI_API_KEY`). The repo does not contain a key. `STUB=1` is the offline switch: canned output, no request, no credits.

## 30-second quick start

```bash
git clone git@github.com:eunicequest1964/release-kit.git
cd release-kit
export XAI_API_KEY=your-key
make
```

That reads the bundled commit fixture (no repo required) and writes:

- `out/01-commits.txt`
- `out/02-changelog.md`
- `out/03-blog-post.md`
- `out/04-x-thread.txt`

Offline, skip the key:

```bash
make STUB=1
```

`make help` lists the targets. `make clean` removes `out/`.

## Six demos

1. **Plan, no model call.** `make -n` prints the recipes and does not run them.
2. **Fixture build.** `make` on a fresh tree builds all four files from `fixtures/sample-commits.txt`.
3. **Edit the checkpoint.** Delete a line in `out/02-changelog.md`, then `make`. Stages 01 and 02 are skipped. Stages 03 and 04 rebuild.
4. **Switch tone.** `make TONE=casual` (or `TONE=casual make`) rebuilds 03 and 04. Stages 01 and 02 are skipped. Tone files checked in together share a timestamp, so 03 and 04 depend on `out/tone.stamp`. That file stores the resolved tone path and a hash of its contents, and it is rewritten only when one of those changes.
5. **Parallel stages.** `make -j2` runs 03 and 04 at the same time once the changelog exists.
6. **A real repo.** `make REPO=../some-app FROM=v1.0 TO=v1.1` reads `git log --no-merges v1.0..v1.1` with `--shortstat`. Empty `REPO` keeps the fixture. `out/source.stamp` records the resolved repo, `FROM`, and `TO`, so a new range rebuilds from stage 01.

Add `STUB=1` to any of these when you want the canned path.

## Config

Set in `config/pipeline.mk`, or override with the environment or `make VAR=value`.

| Variable | Default | Meaning |
|---|---|---|
| `REPO` | empty | Git repo to read. Empty uses `FIXTURE`. |
| `FROM` | `v1.0` | Start ref. Used when `REPO` is set. |
| `TO` | `HEAD` | End ref. Used when `REPO` is set. |
| `TONE` | `plain` | Picks `config/tones/<name>.md`. |
| `TONE_FILE` | `config/tones/$(TONE).md` | One-off tone file path. |
| `MODEL` | `grok-4.7` | Chat model. |
| `CHAT_URL` | `https://api.x.ai/v1/chat/completions` | OpenAI-compatible chat endpoint. |
| `MAX_TOKENS` | `4096` | `max_tokens` for each chat call. |
| `REASONING` | `low` | `reasoning_effort` sent with the chat call. Empty omits it. |
| `CHAT_TIMEOUT` | `180` | Seconds to wait for the chat endpoint. |
| `KEY_ENV` | `XAI_API_KEY` | Name of the environment variable that holds the key. |
| `STUB` | empty | `STUB=1` returns canned output and skips the API. |
| `FIXTURE` | `fixtures/sample-commits.txt` | Commit log used when `REPO` is empty. |
| `CHANGELOG_PROMPT` | `config/02-changelog.txt` | Changelog prompt. |
| `BLOG_PROMPT` | `config/03-blog.txt` | Blog post prompt. |
| `X_PROMPT` | `config/04-x-thread.txt` | X thread prompt. |

Shipped tones: `config/tones/plain.md` (neutral, factual) and `config/tones/casual.md` (first person, upbeat). The knob is `TONE`. It is a writing style, not audio.

Stage 02 fails if the changelog is empty or is missing `## Breaking`, `## Added`, `## Changed`, and `## Fixed` in that order. Stage 04 fails if a post is over 280 characters, if the thread is empty, or if it is not 3 to 5 numbered lines. A missing key fails before any call, with the variable name and the `STUB=1` hint.
