// Experimental pure domain fragment of domain/policies.md (DD-003).
// Not an application, state machine, or proof of conformance.
// Local configuration is an input: suspension changes the effective set only.
module capabilities {
  // [mdl~capability-intersection~1 -> rule~RN-009~1, rule~RN-010~1, rule~RN-012~1]
  pure def effective(local: Set[str], parentEffective: Set[str]): Set[str] =
    local.intersect(parentEffective)

  // Immediate-parent subset composes transitively along the accepted hierarchy.
  pure def bounded(local: Set[str], parentEffective: Set[str]): bool =
    effective(local, parentEffective).subseteq(parentEffective)
}
