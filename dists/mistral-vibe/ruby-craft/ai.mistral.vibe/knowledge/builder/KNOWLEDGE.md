---
name: builder
description: Step-by-step construction of complex objects with many optional parts
  or staged validation.
display_name: Builder
---

# Builder

**Force:** Step-by-step construction of complex objects with many optional parts or staged validation.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

class CampaignBuilder
  def initialize = @attrs = {}
  def with_channel(ch) = tap { @attrs[:channel] = ch }
  def build = Campaign.new(**@attrs)
end
```

**Guardrail:** Validate invariants in `#build` and return an immutable `Data.define` product; for simple objects, keyword arguments on `.new` suffice.
