# Ruby Performance Optimization

## YJIT (Ruby 3.1+)

Enable YJIT for long-running Ruby processes (servers, workers) with consistent call-site types:

```bash
ruby --yjit app.rb
RUBY_YJIT_ENABLE=1 ruby app.rb
```

```ruby
RubyVM::YJIT.enable if defined?(RubyVM::YJIT)
```

## GC Monitoring & Allocation Counting

```ruby
before = GC.stat(:total_allocated_objects)
# ... measured operation ...
after = GC.stat(:total_allocated_objects)
puts "Allocated: #{after - before} objects"
```

## Benchmarking & Profiling

Always measure before and after keeping any optimization:

```ruby
require "benchmark/ips"

Benchmark.ips do |x|
  x.report("map + compact") { array.map { |i| transform(i) }.compact }
  x.report("filter_map")    { array.filter_map { |i| transform(i) } }
  x.compare!
end
```

```ruby
require "stackprof"

StackProf.run(mode: :cpu, out: "tmp/stackprof.dump") do
  expensive_operation
end
```

```ruby
require "memory_profiler"

report = MemoryProfiler.report { expensive_operation }
report.pretty_print
```

## Common Performance Patterns

- **Frozen string literals:** Put `# frozen_string_literal: true` at the top of every Ruby file; use `String.new` or `+"..."` when mutation is required.
- **String building:** Prefer `items.map(&:to_s).join` or `String#<<` (O(n)) over `+=` in loops (O(n²)).
- **Single-pass enumeration:** Prefer `each_with_object`, `filter_map`, `tally`, and `.lazy` for large streams.
- **Nil-safe memoization:** Use `return @var if defined?(@var)` when the memoized value can be `nil` or `false`.
- **Avoid N+1:** Batch-load external/database records and index by key before iterating.
