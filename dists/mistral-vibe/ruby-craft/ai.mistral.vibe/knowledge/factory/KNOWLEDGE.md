---
name: factory
description: Encapsulating object instantiation or selecting concrete implementations
  from config/input.
display_name: Factory
---

# Factory

**Force:** Encapsulating object instantiation or selecting concrete implementations from config/input.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

PROCESSORS = { "nuvei" => NuveiProcessor, "zumrails" => ZumrailsProcessor }.freeze

def self.for(provider)
  PROCESSORS.fetch(provider) { fail(ArgumentError, "Unknown provider: #{provider}") }.new
end
```

**Guardrail:** Prefer a frozen dispatch hash + `Hash#fetch` over `case`/subclass factories when mapping keys to concrete classes.
