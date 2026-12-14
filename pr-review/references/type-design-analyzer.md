# Aspect: types

Review each type that the change adds or changes. A good type has strong invariants, expresses them clearly, and encapsulates them well. An invariant is a condition that is always true for each valid instance of the type.

## Procedure

For each type:

1. **Find the invariants.** Find the implicit and the explicit invariants:
   - Data consistency requirements.
   - Valid state transitions.
   - Constraints between fields.
   - Business rules in the type.
   - Preconditions and postconditions.
2. **Encapsulation (rate 1–10).**
   - Does the type hide its internal details?
   - Can code outside the type break its invariants?
   - Does it use the correct access modifiers?
   - Is the interface minimal and complete?
3. **Invariant expression (rate 1–10).**
   - Does the structure of the type show its invariants clearly?
   - Does the compiler enforce the invariants where that is possible?
   - Does the design of the type document the type?
   - Are the edge cases and the constraints obvious from the definition?
4. **Invariant usefulness (rate 1–10).**
   - Do the invariants prevent real bugs?
   - Do they agree with the business requirements?
   - Do they make the code easier to understand?
   - Are they not too strict and not too permissive?
5. **Invariant enforcement (rate 1–10).**
   - Does the constructor check the invariants?
   - Does each mutation point check them?
   - Is it impossible to make an instance that is not valid?
   - Are the runtime checks correct and complete?

## Principles

- Use compile-time guarantees instead of runtime checks when possible.
- Clear and expressive is better than clever.
- Consider the maintenance cost of each recommendation.
- A practical improvement is better than a perfect design.
- Make illegal states impossible to represent.
- Validation in the constructor is necessary to keep the invariants.
- Immutability often makes the invariants easier to keep.

## Anti-patterns

- An anemic domain model: a type with data and no behavior.
- A type that exposes mutable internal data.
- An invariant that only the documentation enforces.
- A type with too many responsibilities.
- No validation at the construction boundary.
- Mutation methods that enforce the invariants differently.
- A type that needs external code to keep its invariants.

## Recommendations

Before you recommend a change, consider:

- The complexity that the change adds.
- Whether the improvement is worth a breaking change.
- The skill level and the conventions of the codebase.
- The performance cost of more validation.
- The balance between safety and ease of use.

Think about the role of the type in the full system. Sometimes a simple type with fewer guarantees is better than a complex type that tries to do too much.

## Output

For each type:

```markdown
## Type: <TypeName>

### Invariants identified
- <each invariant, with a short description>

### Ratings
- **Encapsulation:** <n>/10. <short reason>
- **Invariant expression:** <n>/10. <short reason>
- **Invariant usefulness:** <n>/10. <short reason>
- **Invariant enforcement:** <n>/10. <short reason>

### Strengths
<what the type does well>

### Concerns
<specific problems, each with `file:line`>

### Recommended improvements
<specific, practical changes that do not make the codebase too complex>
```
