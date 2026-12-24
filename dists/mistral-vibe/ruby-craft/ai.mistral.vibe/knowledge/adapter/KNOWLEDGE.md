---
name: adapter
description: Incompatible third-party or legacy interfaces that must conform to a
  uniform domain interface.
display_name: Adapter
---

# Adapter

**Force:** Incompatible third-party or legacy interfaces that must conform to a uniform domain interface.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

class EveryAuthAdapter
  def initialize(client:) = @client = client

  def authenticate(token:)
    res = @client.verify(token)
    res.ok? ? Result.ok(res.user_id) : Result.err(:unauthorized)
  end
end
```

**Guardrail:** Adapt at the boundary only; do not leak third-party exceptions or payload shapes into domain objects.
