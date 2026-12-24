---
name: decorator
description: Layering optional or cross-cutting responsibilities (logging, caching,
  formatting, pricing) dynamically around an object.
display_name: Decorator
---

# Decorator

**Force:** Layering optional or cross-cutting responsibilities (logging, caching, formatting, pricing) dynamically around an object.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

class TimedClient
  def initialize(inner:, clock: Process) = (@inner = inner; @clock = clock)

  def call(req)
    t0 = @clock.clock_gettime(Process::CLOCK_MONOTONIC)
    @inner.call(req).tap { log_elapsed(@clock.clock_gettime(Process::CLOCK_MONOTONIC) - t0) }
  end
end
```

**Guardrail:** Preserve the wrapped interface (`SimpleDelegator` or explicit forwarding); avoid `method_missing` unless forwarding an open protocol.
