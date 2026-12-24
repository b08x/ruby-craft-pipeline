---
name: proxy
description: Controlling access, lazy loading, remote/auth gating, or shielding an
  expensive subject behind the same interface.
display_name: Proxy
---

# Proxy

**Force:** Controlling access, lazy loading, remote/auth gating, or shielding an expensive subject behind the same interface.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

class AuthorizedRepoProxy
  def initialize(repo:, policy:) = (@repo = repo; @policy = policy)

  def find(id, actor:)
    fail(UnauthorizedError) unless @policy.allowed?(actor, :read)
    @repo.find(id)
  end
end
```

**Guardrail:** Proxy controls *access/lifecycle* to the subject; Decorator *adds behavior*. Keep the proxy thin and transparent.
