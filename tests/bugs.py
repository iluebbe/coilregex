"""Bugs that the tests and the proofs have to find: a file, what it has once, and what to put there."""

BUGS = [
    ("node.rt", "if b < a { b } else { a }", "if b < a { a } else { b }"),
    ("node.rt", "first.can_be_empty() && second.can_be_empty()", "first.can_be_empty() || second.can_be_empty()"),
    ("node.rt", "first.can_be_empty() || second.can_be_empty()", "first.can_be_empty()"),
    ("node.rt", "*ends = if set.has(byte) { start } else { NEVER };", "*ends = if set.has(byte) { start } else { *ends };"),
    ("node.rt", "second.step(between, byte)", "second.step(start, byte)"),
    ("node.rt", "if second.can_be_empty() { first.ends() } else { NEVER }", "NEVER"),
    ("node.rt", "let again = least(start, node.ends());", "let again = start;"),
    ("parse.rt", "if *byte == b'|' || *byte == b')' {", "if *byte == b')' {"),
    ("parse.rt", "Node::either(Node::repeat(node), Node::Empty)", "Node::repeat(node)"),
    ("parse.rt", "if depth == 0 {", "if depth <= 1 {"),
    ("parse.rt", "sequence_of(nodes, count - count / 2)", "sequence_of(nodes, count / 2)"),
    ("set.rt", "byte <= range.last", "byte < range.last"),
    ("set.rt", "only(b'\\n'), is_negated: true", "only(b'\\r'), is_negated: true"),
    ("set.rt", "if last < first {", "if last <= first {"),
    ("set.rt", "if ranges.is_empty() { None } else { Some((ranges, after)) }", "Some((ranges, after))"),
    ("set.rt", "first: b'_', last: b'_'", "first: b'-', last: b'-'"),
    ("regex.rt", "if rest.is_empty() { Some(Regex { node }) } else { None }", "Some(Regex { node })"),
    ("regex.rt", "start = NEVER;", "start = 0;"),
    ("regex.rt", "if node.ends() <= first {", "if node.ends() < first {"),
    ("regex.rt", "best.is_some() && left > first", "best.is_some()"),
]
