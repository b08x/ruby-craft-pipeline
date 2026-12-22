# Modern Ruby Features (3.x+)

## Pattern Matching (Ruby 2.7+, stabilized 3.0+)

### Case/In Expressions

```ruby
# Value patterns
case status_code
in 200 then "OK"
in 404 then "Not Found"
in (500..) then "Server Error"
end

# Array patterns with rest/find
case [1, 2, 3, 4, 5]
in [Integer => first, *rest, Integer => last]
  "First: #{first}, Last: #{last}, Middle: #{rest}"
end

# Hash patterns with variable punning
case response
in { status: 200, body: { users: [{ name: }, *] } }
  "First user: #{name}"
in { status: (400..), error: message }
  "Error: #{message}"
end

# Find pattern (Ruby 3.0+)
case [1, 2, 3, "hello", 4, 5]
in [*, String => str, *]
  "Found string: #{str}"
end
```

### Guard Clauses in Patterns

```ruby
case user
in { role: "admin", active: true } => admin
  grant_admin_access(admin)
in { role: "admin", active: false }
  "Inactive admin"
in { age: (..17) }
  "Minor user"
in { age: age } if age >= 18
  "Adult user aged #{age}"
end
```

### Pin Operator & Conditionals

```ruby
expected_status = 200

case response
in { status: ^expected_status, body: }
  process(body)
in { status: }
  "Unexpected status: #{status}"
end

# Single pattern check (Ruby 3.0+)
if user in { role: "admin" }
  # admin-specific logic
end

# Rightward assignment with deconstruct
{ name: "John", age: 30 } => { name:, age: }
```

## Ractors (Ruby 3.0+) - True Parallelism

```ruby
config = Ractor.make_shareable({ timeout: 30, retries: 3 }.freeze)

r = Ractor.new(config) do |cfg|
  value = Ractor.receive
  value * cfg[:retries]
end

r.send(14)
result = r.take  # => 42
```

- Only immutable or `Ractor.make_shareable` objects can cross Ractor boundaries.
- Best for CPU-bound parallel work; avoid for gems that rely on mutable globals.

## Fiber Scheduler (Ruby 3.0+)

```ruby
require "async"
require "async/http/internet"

Async do
  internet = Async::HTTP::Internet.new
  urls = %w[https://example.com https://example.org]
  tasks = urls.map do |url|
    Async { [url, internet.get(url).status] }
  end
  tasks.map(&:wait)
ensure
  internet&.close
end
```

## RBS Type Signatures (Ruby 3.0+)

```rbs
# sig/user.rbs
class User
  attr_reader name: String
  attr_reader email: String
  attr_reader age: Integer?

  def initialize: (name: String, email: String, ?age: Integer?) -> void
  def adult?: () -> bool
  def full_name: () -> String
end
```

Tooling: `typeprof`, `bundle exec steep check`, `rbs validate`, `rbs prototype rb <file>`.

## Other Notable Features

```ruby
# Endless methods (Ruby 3.0+)
def square(x) = x * x
def full_name = "#{first_name} #{last_name}"

# Numbered block parameters (Ruby 2.7+)
[1, 2, 3].map { _1 * 2 }

# Hash#except (Ruby 3.0+)
params.except(:password, :admin)

# Enumerable#tally and #filter_map (Ruby 2.7+)
%w[apple banana apple].tally
[1, 2, 3, 4, 5].filter_map { |n| n * 2 if n.odd? }

# Data class - immutable value objects (Ruby 3.2+)
Point = Data.define(:x, :y)
p = Point.new(x: 1, y: 2)
p.with(x: 3)
```
