# Tunables for the release-kit pipeline. The Makefile includes this file.
# Every switch uses ?= so the environment and `make VAR=` both win.
# The API key is the environment variable named by KEY_ENV. Do not put a secret here.

REPO ?=
FROM ?= v1.0
TO ?= HEAD

# TONE selects config/tones/<name>.md. make TONE=casual
# TONE_FILE=path overrides that file for one run.
TONE ?= plain
TONE_FILE ?= config/tones/$(TONE).md

MODEL ?= grok-4.7
CHAT_URL ?= https://api.x.ai/v1/chat/completions
MAX_TOKENS ?= 4096
REASONING ?= low
CHAT_TIMEOUT ?= 180
KEY_ENV ?= XAI_API_KEY

# STUB=1 returns canned text and does not call the API. One switch.
STUB ?=

FIXTURE ?= fixtures/sample-commits.txt
CHANGELOG_PROMPT ?= config/02-changelog.txt
BLOG_PROMPT ?= config/03-blog.txt
X_PROMPT ?= config/04-x-thread.txt

OUT_COMMITS ?= out/01-commits.txt
OUT_CHANGELOG ?= out/02-changelog.md
OUT_BLOG ?= out/03-blog-post.md
OUT_X ?= out/04-x-thread.txt
OUT_TONE_STAMP ?= out/tone.stamp
OUT_SOURCE_STAMP ?= out/source.stamp
