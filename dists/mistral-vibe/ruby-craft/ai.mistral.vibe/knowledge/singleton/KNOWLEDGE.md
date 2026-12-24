---
name: singleton
description: Single shared instance for global coordination or resource pools (use
  sparingly; prefer dependency injection).
display_name: Singleton
---

# Singleton

**Force:** Single shared instance for global coordination or resource pools (use sparingly; prefer dependency injection).

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

require "singleton"

class ClockRegistry
  include Singleton
  attr_accessor :zone
end
```

**Guardrail:** Default to DI (`app.rb` container or `dry-system`); use `Singleton` only for truly process-global, stateless/synchronized registries, as global mutable state hurts test isolation.
