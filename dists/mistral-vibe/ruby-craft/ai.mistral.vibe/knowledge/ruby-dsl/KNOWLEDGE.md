---
name: ruby-dsl
description: Expressive domain-specific configuration or declarative Ruby syntax (`instance_eval`,
  blocks, builder scopes).
display_name: Ruby DSL
---

# Ruby DSL

**Force:** Expressive domain-specific configuration or declarative Ruby syntax (`instance_eval`, blocks, builder scopes).

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

class RouteDsl
  def self.draw(&block) = new.tap { |d| d.instance_eval(&block) }
  def get(path, to:) = (@routes ||= []) << [path, to]
end
```

**Guardrail:** Keep DSL evaluators isolated from caller `self` surprises; yield a builder (`yield self`) when callers need access to their outer lexical `self`.
