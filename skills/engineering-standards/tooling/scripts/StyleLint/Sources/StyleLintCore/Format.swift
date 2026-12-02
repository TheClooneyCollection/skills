import Foundation
import SwiftParser
import SwiftSyntax

struct TextEdit: Hashable {
    let start: Int
    let end: Int
    let text: String
}

struct ProposedFix {
    let line: Int
    let rule: String
    let edits: [TextEdit]
}

/// Syntax fixes share lint recognition and suppression handling. Malformed input
/// and edits that would introduce parser errors are left unchanged.
public func format(
    source: String,
    path: String = "Example.swift",
    rules: Set<String>? = nil,
) -> String {
    var result = source
    let selected = rules ?? ["step-paragraph-spacing", "multiline-statement-spacing"]
    while true {
        let file = Source(path: path, text: result)
        guard !file.tree.hasError else {
            return result
        }

        let visitor = RuleVisitor(file: file)
        visitor.walk(file.tree)
        let findings = lint(sources: [path: result])
        let fixes = visitor.fixes.filter { fix in
            selected.contains(fix.rule) && findings
                .contains { $0.line == fix.line && $0.rule == fix.rule }
        }
        // Apply one proposal at a time, then reparse: offsets and suppression
        // targets are always current, including nested statements.
        guard let fix = fixes.first else {
            return result
        }

        var bytes = Array(result.utf8)
        for edit in Set(fix.edits).sorted(by: { $0.start > $1.start }) {
            bytes.replaceSubrange(edit.start..<edit.end, with: edit.text.utf8)
        }
        let next = String(decoding: bytes, as: UTF8.self)
        guard next != result, !Parser.parse(source: next).hasError else {
            return result
        }

        result = next
    }
}

extension RuleVisitor {
    func gapEdit(after end: Int, before start: Int) -> TextEdit? {
        guard start > end, !file.blankBetween(first: end, second: start) else {
            return nil
        }

        let bytes = Array(file.text.utf8)
        var offset = 0
        var line = 1
        while line < start, offset < bytes.count {
            if bytes[offset] == 10 {
                line += 1
            }
            offset += 1
        }
        return TextEdit(
            start: offset,
            end: offset,
            text: file.text.contains("\r\n") ? "\r\n" : "\n",
        )
    }
}
