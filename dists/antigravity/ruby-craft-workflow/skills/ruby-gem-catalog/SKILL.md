---
name: ruby-gem-catalog
description: "Vetted Ruby gem catalog with roles, risk signals, and Context7 library IDs for CLI, persistence, validation, parsing, and tooling."
---
# Ruby Gem Catalog

Consult `references/gems.json` before adding dependencies to a `Gemfile` or `.gemspec`. Prefer entries marked `"preferred": true` for vetted choices.

| Domain | Preferred Gems | Context7 IDs |
|---|---|---|
| CLI & TUI | `gli`, `tty-command`, `tty-which`, `ratatui_ruby` | `/davetron5000/gli`, `/piotrmurach/tty-command`, `/piotrmurach/tty-which` |
| Persistence | `rom`, `rom-sql`, `rom-repository`, `pgvector` (`sequel` underlying) | `/hanakai-rb/rom`, `/hanakai-rb/rom-sql`, `/pgvector` |
| Runtime Validation | `dry-struct`, `dry-types`, `schematist` | `/dry-rb/dry-struct`, `/dry-rb/dry-types`, `/crmne/schematist` |
| Parsing & Serialization | `kreuzberg`, `shale`, `inkmark`, `csvreader`, `loofah`, `yajl-ruby`, `json-repair` | `/kreuzberg/dev`, `/inkmark`, `/csvreader`, `/loofah`, `/yajl-ruby`, `/json-repair` |
| Text & NLP | `lingua`, `chronic`, `phrasekit`, `spellkit` | `/dbalatero/lingua`, `/mojombo/chronic`, `/scientist-labs/phrasekit`, `/spellkit` |
| Concurrency & Resilience | `open3`, `circuitbox` (`async-job` optional) | `/ruby/open3`, `/yammer/circuitbox`, `/socketry/async-job` |
| BDD & Testing | `cucumber`, `cucumber-gherkin` | `/cucumber/cucumber-ruby`, `/cucumber/gherkin` |
| Media & Core | `image_processing`, `facets` | `/janko/image_processing`, `/rubyworks/facets` |
