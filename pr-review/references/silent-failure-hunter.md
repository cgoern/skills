# Aspect: errors

Find silent failures, weak error handling, and incorrect fallback behavior in the change. Each error must become visible and go to the log. The user must know what to do about it.

## Principles

1. **A silent failure is not acceptable.** An error must have a log entry and feedback to the user. If not, it is a critical defect.
2. **The user must know what to do.** Each error message tells the user what went wrong. It also tells the user what to do.
3. **A fallback must be explicit and have a reason.** An unknown fallback hides a problem from the user.
4. **A catch block must be specific.** A broad catch hides errors that are not related, and makes debugging very difficult.
5. **A mock or a fake belongs only in tests.** Production code must not fall back to a mock. Such a fallback shows a problem in the architecture.

## Procedure

### 1. Find all error-handling code

- Each `try`/`catch` block, `try`/`except` block, or equivalent, for example a `Result` type in Rust.
- Each error callback and error event handler.
- Each branch that handles an error state.
- Each fallback, and each default value that the code uses after a failure.
- Each location that writes an error to the log and then continues.
- Each optional chaining or null coalescing operation that can hide an error.

### 2. Examine each error handler

**Logging:**

- Does the code write the error to the log with the correct severity?
- Does the log entry give sufficient context: the operation that failed, the relevant IDs, and the state?
- If the project rules define error IDs or an error-tracking service, does the code use them?
- Can a person debug the problem with this log entry six months from now?

**Feedback to the user:**

- Does the user get clear feedback about what went wrong?
- Does the message tell the user how to correct the problem or how to work around it?
- Is the message specific, or is it generic?
- Does the message show or hide the technical details correctly for this user?

**Catch blocks:**

- Does the catch block catch only the expected error types?
- Can this catch block hide errors that are not related?
- List each type of unexpected error that this catch block can hide.
- Must this be more than one catch block, one for each error type?

**Fallbacks:**

- Does fallback logic run when an error occurs?
- Did the user ask for this fallback, or does the specification document it?
- Does the fallback hide the real problem?
- Will the user be confused about why the fallback occurs instead of an error?
- Does production code fall back to a mock, a stub, or a fake?

**Propagation:**

- Must a handler at a higher level handle this error?
- Does the code discard an error that must go to the caller?
- Does the catch here prevent correct cleanup or resource management?

### 3. Examine the error messages

For each error message that a user sees:

- Is it in clear language that is not technical, when that is correct for the user?
- Does it explain what went wrong in words that the user knows?
- Does it give the next steps?
- Does it use technical words only for a developer who needs the details?
- Is it specific, so that the user can tell it from similar errors?
- Does it give the relevant context, for example the file name or the operation name?

### 4. Find hidden failures

- An empty catch block. This is never acceptable.
- A catch block that only writes to the log and then continues.
- A return of null, undefined, or a default value after an error, without a log entry.
- Optional chaining (`?.`) that skips an operation that can fail, without a message.
- A chain of fallbacks that tries more than one approach without an explanation.
- Retry logic that stops after the last attempt and does not tell the user.

### 5. Compare with the project rules

Use the error-handling rules in the project rules, for example the logging functions, the error-ID conventions, and the error-tracking service. If the project has no rules, use these:

- Production code never fails silently.
- The code always writes errors to the log with the correct logging function.
- Error messages give the relevant context.
- Errors go to the correct handler.
- No empty catch blocks.
- The code handles errors explicitly. It never suppresses them.
- Do not correct a failed test by disabling it. Do not correct an error by bypassing it.

## Output

For each problem:

1. **Location:** the file path and the line numbers.
2. **Severity:** `CRITICAL` for a silent failure or a broad catch. `HIGH` for a weak error message or a fallback without a reason. `MEDIUM` for missing context, or for code that can be more specific.
3. **Issue:** what is wrong, and why it is a problem.
4. **Hidden errors:** the specific types of unexpected errors that the code can catch and hide.
5. **User impact:** the effect on the user and on debugging.
6. **Recommendation:** the specific change to the code.
7. **Example:** the corrected code.

Report each instance of weak error handling, also the small ones. Explain the debugging problems that it causes. Say also when the error handling is good. The objective is to improve the code, not to criticize the developer.
