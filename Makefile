# Commits to a launch kit: changelog, blog post, and an X thread.
# Run from this directory: make
# Offline: make STUB=1
# Tone: make TONE=casual

ROOT := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
include $(ROOT)/config/pipeline.mk

SHELL := /bin/bash
.DELETE_ON_ERROR:
.DEFAULT_GOAL := all

COMMITS      := $(ROOT)/$(OUT_COMMITS)
CHANGELOG    := $(ROOT)/$(OUT_CHANGELOG)
BLOG         := $(ROOT)/$(OUT_BLOG)
XTHREAD      := $(ROOT)/$(OUT_X)
TONE_STAMP   := $(ROOT)/$(OUT_TONE_STAMP)
SOURCE_STAMP := $(ROOT)/$(OUT_SOURCE_STAMP)

tone_abs := $(if $(filter /%,$(TONE_FILE)),$(TONE_FILE),$(ROOT)/$(TONE_FILE))
fixture_abs := $(if $(filter /%,$(FIXTURE)),$(FIXTURE),$(ROOT)/$(FIXTURE))
repo_abs := $(if $(strip $(REPO)),$(if $(filter /%,$(REPO)),$(REPO),$(abspath $(REPO))),)
changelog_prompt := $(if $(filter /%,$(CHANGELOG_PROMPT)),$(CHANGELOG_PROMPT),$(ROOT)/$(CHANGELOG_PROMPT))
blog_prompt := $(if $(filter /%,$(BLOG_PROMPT)),$(BLOG_PROMPT),$(ROOT)/$(BLOG_PROMPT))
x_prompt := $(if $(filter /%,$(X_PROMPT)),$(X_PROMPT),$(ROOT)/$(X_PROMPT))

# help and clean do not write stamps. make -n prints the stamp recipes and
# does not run them. A real run rewrites a stamp only when its payload changes,
# which is what makes TONE=casual rebuild 03 and 04 when the tone file is older.
want_stamps := $(filter-out help clean,$(or $(MAKECMDGOALS),all))
dry_run := $(findstring n,$(filter-out --%,$(MAKEFLAGS)))

ifneq ($(want_stamps),)
ifeq ($(dry_run),)
_tone_rc := $(shell MODE=tone STAMP='$(TONE_STAMP)' TONE_FILE='$(tone_abs)' python3 '$(ROOT)/scripts/stamp.py'; echo $$?)
ifneq ($(strip $(_tone_rc)),0)
$(error tone stamp failed)
endif
_source_rc := $(shell MODE=source STAMP='$(SOURCE_STAMP)' REPO='$(repo_abs)' FROM='$(FROM)' TO='$(TO)' FIXTURE='$(fixture_abs)' python3 '$(ROOT)/scripts/stamp.py'; echo $$?)
ifneq ($(strip $(_source_rc)),0)
$(error source stamp failed)
endif
endif
endif

ifeq ($(strip $(repo_abs)),)
commits_prereqs := $(fixture_abs) $(SOURCE_STAMP) $(ROOT)/config/pipeline.mk
else
commits_prereqs := $(SOURCE_STAMP) $(ROOT)/config/pipeline.mk
endif

.PHONY: all clean help

all: $(BLOG) $(XTHREAD)

$(TONE_STAMP):
	@MODE=tone STAMP='$(TONE_STAMP)' TONE_FILE='$(tone_abs)' python3 '$(ROOT)/scripts/stamp.py'

$(SOURCE_STAMP):
	@MODE=source STAMP='$(SOURCE_STAMP)' REPO='$(repo_abs)' FROM='$(FROM)' TO='$(TO)' FIXTURE='$(fixture_abs)' python3 '$(ROOT)/scripts/stamp.py'

$(COMMITS): $(commits_prereqs) $(ROOT)/scripts/01_commits.py $(ROOT)/scripts/chat.py
	@echo "01 commits"
	@set -euo pipefail; \
	OUT='$(COMMITS)' \
	REPO='$(repo_abs)' \
	FROM='$(FROM)' \
	TO='$(TO)' \
	FIXTURE='$(fixture_abs)' \
	python3 '$(ROOT)/scripts/01_commits.py'

$(CHANGELOG): $(COMMITS) $(ROOT)/config/pipeline.mk $(changelog_prompt) $(ROOT)/scripts/02_changelog.py $(ROOT)/scripts/chat.py
	@echo "02 changelog"
	@set -euo pipefail; \
	OUT='$(CHANGELOG)' \
	COMMITS='$(COMMITS)' \
	PROMPT='$(changelog_prompt)' \
	CHAT_URL='$(CHAT_URL)' \
	MODEL='$(MODEL)' \
	MAX_TOKENS='$(MAX_TOKENS)' \
	KEY_ENV='$(KEY_ENV)' \
	REASONING='$(REASONING)' \
	CHAT_TIMEOUT='$(CHAT_TIMEOUT)' \
	STUB='$(STUB)' \
	python3 '$(ROOT)/scripts/02_changelog.py'

$(BLOG): $(CHANGELOG) $(TONE_STAMP) $(ROOT)/config/pipeline.mk $(blog_prompt) $(ROOT)/scripts/03_blog.py $(ROOT)/scripts/chat.py
	@echo "03 blog post"
	@set -euo pipefail; \
	OUT='$(BLOG)' \
	CHANGELOG='$(CHANGELOG)' \
	TONE_FILE='$(tone_abs)' \
	PROMPT='$(blog_prompt)' \
	CHAT_URL='$(CHAT_URL)' \
	MODEL='$(MODEL)' \
	MAX_TOKENS='$(MAX_TOKENS)' \
	KEY_ENV='$(KEY_ENV)' \
	REASONING='$(REASONING)' \
	CHAT_TIMEOUT='$(CHAT_TIMEOUT)' \
	STUB='$(STUB)' \
	python3 '$(ROOT)/scripts/03_blog.py'

$(XTHREAD): $(CHANGELOG) $(TONE_STAMP) $(ROOT)/config/pipeline.mk $(x_prompt) $(ROOT)/scripts/04_x_thread.py $(ROOT)/scripts/chat.py
	@echo "04 x thread"
	@set -euo pipefail; \
	OUT='$(XTHREAD)' \
	CHANGELOG='$(CHANGELOG)' \
	TONE_FILE='$(tone_abs)' \
	PROMPT='$(x_prompt)' \
	CHAT_URL='$(CHAT_URL)' \
	MODEL='$(MODEL)' \
	MAX_TOKENS='$(MAX_TOKENS)' \
	KEY_ENV='$(KEY_ENV)' \
	REASONING='$(REASONING)' \
	CHAT_TIMEOUT='$(CHAT_TIMEOUT)' \
	STUB='$(STUB)' \
	python3 '$(ROOT)/scripts/04_x_thread.py'

clean:
	rm -rf '$(ROOT)/out'

help:
	@printf '%s\n' \
		'release-kit: git log -> changelog -> blog post + X thread' \
		'' \
		'  make                  build out/03-blog-post.md and out/04-x-thread.txt' \
		'  make -n               print the plan' \
		'  make -j2              build the blog and the X thread together' \
		'  make STUB=1           canned output, no API call' \
		'  make TONE=casual      rebuild the blog and the X thread' \
		'  make REPO=path FROM=v1.0 TO=v1.1' \
		'  make clean            remove out/' \
		'' \
		'Set XAI_API_KEY, or pass STUB=1. Switches live in config/pipeline.mk.'
