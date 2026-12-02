# Multiline layout

Make nested structure visible while keeping complete short expressions compact.

17. **Show each level.** Keep a complete short call, declaration or single condition on one line when it fits. Once it spans lines, show each item and nesting level separately. Swift forms:

    **Step paragraphs.** Split function bodies by step: one step per paragraph, with a blank line between paragraphs. Keep creating related values together, then storing them, presenting and notifying as separate steps. This is a review rule, not linted: step boundaries are semantic.

    ```swift
    func showDetails() {
        let viewModel = makeViewModel()
        let screen = DetailScreen(viewModel: viewModel)

        self.viewModel = viewModel
        self.screen = screen

        navigationController.setViewControllers([screen], animated: false)

        onNavigation?(.detailsShown)
    }
    ```

    **Conditions.** For two or more conditions, put `guard`, `if` or `while` on its own line, each comma-separated condition on its own indented line, and `else {` or `{` on its own line aligned with the keyword. Conditional bodies span lines even when the condition list is short. Single-condition statements are unchanged by `condition-layout`. Commas inside patterns, tuples, generics, calls, strings or closures do not separate conditions. Keep `} else if` together, with its conditions below; trailing comments may stay on their lines. Nested condition expressions keep their own layout.

    ```swift
    guard
        case let .loaded(items) = state,
        !items.isEmpty
    else {
        return
    }
    ```

    **Arguments and parameters.** In a multiline call or declaration, put each argument or parameter on its own line with trailing commas. Trailing commas in argument and parameter lists need Swift 6.1 or later; on older toolchains, omit the final comma. Initializer parameters have no blank lines between groups, as in rule 15.

    **Nested calls.** If an inner call spans lines, expand its enclosing call too. Give each opening argument boundary and closing parenthesis its own nesting level and line; never combine closing parentheses as `))`.

    ```swift
    state = .loaded(
        ListContent(
            items: items,
            selection: nil,
        ),
    )
    ```
