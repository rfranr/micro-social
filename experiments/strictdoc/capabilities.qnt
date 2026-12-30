// Experimental fragment of domain/policies.md, DD-003; not an implementation.
module capabilities {
  // @relation(RN-009, scope=range_start)
  pure def effective(local: Set[str], parentEffective: Set[str]): Set[str] =
    local.intersect(parentEffective)

  // Immediate-parent subsets compose transitively along the accepted hierarchy.
  pure def bounded(local: Set[str], parentEffective: Set[str]): bool =
    effective(local, parentEffective).subseteq(parentEffective)
  // @relation(RN-009, scope=range_end)
}
