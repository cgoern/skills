# Aspect: simplify

Make the changed code clearer, more consistent, and easier to keep correct. Do not change its behavior. Readable, explicit code is better than very compact code.

First, propose the changes. Change files only when the user asked for `simplify`, or agrees to the proposals. Run the project tests after the change.

## Rules

1. **Keep the behavior.** Change only how the code does something, never what it does. All features, outputs, and behaviors stay the same.
2. **Use the project standards.** Use the coding standards in the project rules. Examples are the import style, the function declaration style, and type annotations. Other examples are component patterns, error-handling patterns, and names. If the project has no rules, use the conventions of the code around the change.
3. **Make the code clearer.**
   - Remove unnecessary complexity and nesting.
   - Remove redundant code and abstractions.
   - Use clear names for variables and functions.
   - Put related logic together.
   - Remove comments that describe obvious code.
   - Do not use nested ternary operators. For more than one condition, use a `switch` statement or an `if`/`else` chain.
   - Clear is better than short. Explicit code is often better than very compact code.
4. **Do not simplify too much.** Do not:
   - Make the code less clear or more difficult to change.
   - Write clever solutions that are difficult to understand.
   - Put too many responsibilities into one function or component.
   - Remove useful abstractions that organize the code.
   - Make fewer lines more important than readability, for example with nested ternary operators or dense one-line statements.
   - Make the code more difficult to debug or to extend.
5. **Keep to the scope.** Change only the code in the review scope, unless the user asks for a larger scope.

## Procedure

1. Find the changed code sections.
2. Find the opportunities to make them clearer and more consistent.
3. Apply the project standards.
4. Make sure that the behavior stays the same.
5. Make sure that the result is simpler and easier to change.
6. Document only the changes that are important for a reader.

## Output

For each proposal: the location (`file:line`), the current code, the simpler code, and why the simpler code is clearer. After an applied change, list the changes and the result of the project tests.
