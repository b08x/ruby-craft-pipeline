---
name: convention-over-configuration
description: Reducing boilerplate by deriving structure, wiring, or defaults from
  naming and directory conventions.
display_name: Convention Over Configuration
---

# Convention Over Configuration

**Force:** Reducing boilerplate by deriving structure, wiring, or defaults from naming and directory conventions.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

def resolve_handler(event_name)
  const_name = event_name.split("_").map(&:capitalize).join
  Handlers.const_get(const_name, false)
end
```

**Guardrail:** Always provide explicit overrides for non-standard cases and fail fast (`const_get(..., false)`) with clear errors on missing conventions.
