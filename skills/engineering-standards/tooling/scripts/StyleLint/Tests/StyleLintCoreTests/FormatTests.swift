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
