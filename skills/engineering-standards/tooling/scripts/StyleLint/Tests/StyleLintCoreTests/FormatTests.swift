import StyleLintCore
import Testing

private let step = "step-paragraph-spacing"

@Test func stepFixRoundTripAndIdempotence() {
    let source = "func work() {\n    let view = make()\n    // Configure the value.\n    view.title = title\n    super.work()\n    finish()\n}"
    let result = format(source: source, rules: [step])
    #expect(result.contains("make()\n\n    // Configure"))
    #expect(result.contains("super.work()\n\n    finish()"))
    #expect(lint(sources: ["Example.swift": result]).filter { $0.rule == step }.isEmpty)
    #expect(format(source: result, rules: [step]) == result)
    #expect(format(source: source.replacingOccurrences(of: "\n", with: "\r\n"), rules: [step]) ==
        result.replacingOccurrences(
            of: "\n",
            with: "\r\n",
        ))
}

@Test func stepFixPreservesSuppressionAndLiteralContents() {
    for source in [
        "func work() {\n// stylelint:disable:next step-paragraph-spacing - Keep generated steps together.\nlet x = make()\nx.run()\n}",
        "let x = make()\nx.run()",
        "func work() { let x = make(); x.run() }",
        "func work() {\nlet text = \"super.work()\\nfinish()\"\n}",
    ] {
        #expect(format(source: source, rules: [step]) == source)
    }
}

@Test func multilineFixRoundTripAndIdempotence() {
    let rule = "multiline-statement-spacing"
    for body in ["call(\n    value\n)", "if ready {\n    act()\n} else {\n    recover()\n}"] {
        let source = "func work() {\nprepare()\n// Attached explanation.\n" + body + " // Trailing explanation.\nfinish()\n}"
        let result = format(source: source, rules: [rule])
        #expect(result.contains("prepare()\n\n// Attached explanation."))
        #expect(result.contains("// Trailing explanation.\n\nfinish()"))
        #expect(lint(sources: ["Example.swift": result]).filter { $0.rule == rule }.isEmpty)
        #expect(format(source: result, rules: [rule]) == result)
    }
    for source in [
        "func work() {\ncall(\nvalue\n)\n}",
        "func work() {\nprepare()\n// stylelint:disable:next multiline-statement-spacing - Preserve generated layout.\ncall(\nvalue\n)\nfinish()\n}",
        "func work() {\nlet text = \"\"\"\ntext\n\"\"\"\nfinish()\n}",
    ] {
        #expect(format(source: source, rules: [rule]) == source)
    }
}

@Test func closureFixRoundTripAndIdempotence() {
    let rule = "trailing-closure-layout"
    for source in [
        "func work() {\n    run { act() }\n}",
        "run { value in act(value) } completion: { finish() }",
        "run { act()\n}",
        "run {\n    act() }",
        "run { print(\"{ untouched }\") }",
    ] {
        let result = format(source: source, rules: [rule])
        #expect(result != source)
        #expect(lint(sources: ["Example.swift": result]).filter { $0.rule == rule }.isEmpty)
        #expect(format(source: result, rules: [rule]) == result)
    }
    #expect(format(source: "func work() {\n    run { act() }\n}", rules: [rule]) ==
        "func work() {\n    run {\n        act()\n    }\n}")
    for source in [
        "run { /* Keep this comment attached. */ act() }",
        "// stylelint:disable:next trailing-closure-layout - Preserve generated layout.\nrun { act() }",
        "let body = { act() }",
        "run(body: { act() })",
        "run {}",
    ] {
        #expect(format(source: source, rules: [rule]) == source)
    }
}

@Test func statementFixRoundTripAndIdempotence() {
    let rule = "statement-order"
    let source = "func work() {\n    view.longName = 1\n    view.x = 2\n}"
    let result = format(source: source, rules: [rule])
    #expect(result == "func work() {\n    view.x = 2\n    view.longName = 1\n}")
    #expect(lint(sources: ["Example.swift": result]).filter { $0.rule == rule }.isEmpty)
    #expect(format(source: result, rules: [rule]) == result)
    for body in [
        "a.longName = b.x\n    b.x = 2",
        "view.longName = 1 // Keep order.\n    view.x = 2",
        "// Attached explanation.\n    view.longName = 1\n    view.x = 2",
        "view.longName = 1\n    // Boundary.\n    view.x = 2",
        "unknown()\n    view.longName = 1\n    view.x = 2",
        "view.longName = 1\n    view.x = 2\n    unknown()",
        "// stylelint:disable:next statement-order - Preserve observer order.\n    view.longName = 1\n    view.x = 2",
        "view.snp.makeConstraints { make in\n        make.bottom.equalTo(0)\n        make.top.equalTo(0)\n    }",
    ] {
        let input = "func work() {\n    " + body + "\n}"
        #expect(format(source: input, rules: [rule]) == input)
    }
}

@Test func gapBatchHandlesLargeBodiesAndSharedBoundaries() {
    let body = (0..<110).map { "    let value\($0) = make()\n    use(value\($0))" }
        .joined(separator: "\n")
    let source = "func work() {\n" + body + "\n}"
    let result = format(source: source)
    #expect(lint(sources: ["Example.swift": result]).filter { $0.rule == "step-paragraph-spacing" }
        .isEmpty)
    #expect(format(source: result) == result)
    let adjacent = "func work() {\nlet x = call(\n1\n)\nuse(x)\n}"
    let spaced = format(source: adjacent)
    #expect(spaced.contains(")\n\nuse(x)"))
    #expect(!spaced.contains("\n\n\n"))
    #expect(format(source: spaced) == spaced)
}

@Test func argumentClosureDescendantsKeepTheirExemption() {
    let rule = "trailing-closure-layout"
    for source in [
        "make(loadValue: { stored.withLock { $0 } })",
        "make(loadValue: { stored.withLock { nested.withLock { $0 } } })",
        "#expect(make(loadValue: { stored.withLock { $0 } }))",
        "make(loadValue: {\n    stored.withLock { $0 }\n})",
    ] {
        #expect(lint(sources: ["Example.swift": source]).filter { $0.rule == rule }.isEmpty)
        #expect(format(source: source, rules: [rule]) == source)
    }
    let standalone = "run {\n    stored.withLock { $0 }\n}"
    #expect(lint(sources: ["Example.swift": standalone]).count(where: { $0.rule == rule }) == 1)
    #expect(format(source: standalone, rules: [rule]) != standalone)
}

@Test func movedEOFStatementRetainsASeparator() {
    let source = "box.bb = 1\nbox.a = 2"
    let result = format(source: source, rules: ["statement-order"])
    #expect(result == "box.a = 2\nbox.bb = 1\n")
    #expect(lint(sources: ["Example.swift": result]).filter { $0.rule == "statement-order" }
        .isEmpty)
    #expect(format(source: result, rules: ["statement-order"]) == result)
}

@Test func loneCarriageReturnsAreLeftForReview() {
    for source in [
        "func work() {\rlet x = make()\ruse(x)\r}",
        "func work() {\nlet x = make()\ruse(x)\r\n}",
        "run { act() }\r",
    ] {
        #expect(format(source: source) == source)
    }
}
