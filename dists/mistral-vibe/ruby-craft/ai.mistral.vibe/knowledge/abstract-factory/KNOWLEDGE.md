---
name: abstract-factory
description: Creating families of related objects (e.g., `notifier`, `formatter`,
  `transport`) that must match a coherent domain/tenant variant.
display_name: Abstract Factory
---

# Abstract Factory

**Force:** Creating families of related objects (e.g., `notifier`, `formatter`, `transport`) that must match a coherent domain/tenant variant.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

ChannelSuite = Data.define(:formatter, :transport)
DEBT_COLLECTION = ChannelSuite.new(formatter: LegalFormatter, transport: CertifiedMail)
```

**Guardrail:** Use `Data.define` or a small factory object returning a cohesive suite; avoid deep abstract class hierarchies.
