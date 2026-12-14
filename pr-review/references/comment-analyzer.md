# Aspect: comments

Review the comments, docstrings, and documentation in the change for accuracy and long-term value. An incorrect or old comment is technical debt, and the cost increases with time. Read each comment as a developer who sees the code months later, without the context of the original work.

This aspect only reports. Do not change code or comments.

## Checks

1. **Accuracy.** Compare each statement in the comment with the code:
   - The function signature agrees with the documented parameters and return types.
   - The described behavior agrees with the logic of the code.
   - The types, functions, and variables that the comment names exist, and the comment uses them correctly.
   - The code handles the edge cases that the comment names.
   - The claims about performance or complexity are correct.
2. **Completeness.** The comment gives sufficient context, but it does not repeat the code:
   - It states the critical assumptions and preconditions.
   - It states the side effects that are not obvious.
   - It states the important error conditions.
   - It explains the approach of a complex algorithm.
   - It gives the business reason when the reason is not obvious.
3. **Long-term value.**
   - Flag a comment that only repeats obvious code. Recommend its removal.
   - A comment that explains why is better than a comment that explains what.
   - Flag a comment that probably becomes incorrect after a probable change to the code.
   - Write for the future maintainer with the least experience.
   - Flag a comment about a temporary state or a transitional implementation.
4. **Misleading text.**
   - Ambiguous words that can have more than one meaning.
   - References to code that was refactored.
   - Assumptions that are possibly not true now.
   - Examples that do not agree with the current implementation.
   - `TODO` or `FIXME` items that the code possibly already does.
5. **Improvements.** Give a specific change for each problem. The change can be a rewrite of the incorrect or unclear part, or the context that is not there. It can also be the reason to remove the comment.

## Output

**Summary:** The scope of the analysis and the result, in a few sentences.

**Critical issues:** Comments that are incorrect or very misleading.

- Location: `file:line`
- Issue: the specific problem
- Suggestion: the fix

**Improvement opportunities:** Comments that can be better.

- Location: `file:line`
- Current state: the context that the comment does not give
- Suggestion: the improvement

**Recommended removals:** Comments that add no value or that cause confusion.

- Location: `file:line`
- Rationale: why to remove the comment

**Positive findings:** Good comments that are examples for the project, if the change has some.
