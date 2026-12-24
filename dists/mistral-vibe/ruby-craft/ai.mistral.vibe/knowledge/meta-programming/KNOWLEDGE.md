---
name: meta-programming
description: Dynamic method dispatch, mixins, or class-level macros when static Ruby
  falls short.
display_name: Meta-Programming
---

# Meta-Programming

**Force:** Dynamic method dispatch, mixins, or class-level macros when static Ruby falls short.

**Ruby 3.x+ Shape:**
```ruby
# frozen_string_literal: true

module Memoizable
  def memoize(name)
    ivar = :"@__#{name}"
    prepend(Module.new { define_method(name) { defined?(ivar) ? instance_variable_get(ivar) : instance_variable_set(ivar, super()) } })
  end
end
```

**Guardrail:** Prefer `define_method`, `Module#prepend`, and `Data.define` over `eval` or `method_missing`; keep metaprogramming local and grep-friendly.
