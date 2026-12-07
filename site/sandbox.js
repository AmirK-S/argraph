'use strict';
/* Recomputes grounded labels and proposition statuses from the framework exported by
   argraph/sandbox.py. It must give exactly what the Python solver gives; tests/test_sandbox.py
   compares the two on every single switch and every pair of switches. */
(function (root) {
  const IN = 'IN', OUT = 'OUT', UNDEC = 'UNDEC';
  const asSet = x => (x instanceof Set ? x : new Set(x || []));

  // An item exists when every conflict of at least one listed set is on. No `when` means always.
  function holds(when, offConflicts) {
    return when === undefined || when.some(set => set.every(c => !offConflicts.has(c)));
  }

  // Caminada-style iteration: IN when every attacker is OUT, OUT when some attacker is IN, repeat.
  function groundedLabelling(ids, defeats) {
    const attackers = new Map(ids.map(id => [id, []]));
    defeats.forEach(([from, to]) => attackers.get(to).push(from));
    const label = new Map();
    let changed = true;
    while (changed) {
      changed = false;
      for (const id of ids) {
        if (!label.has(id) && attackers.get(id).every(b => label.get(b) === OUT)) { label.set(id, IN); changed = true; }
      }
      for (const id of ids) {
        if (!label.has(id) && attackers.get(id).some(b => label.get(b) === IN)) { label.set(id, OUT); changed = true; }
      }
    }
    return new Map(ids.map(id => [id, label.get(id) || UNDEC]));
  }

  // off = {conflicts: Set|Array, premises: Set|Array}. Returns {labels: {argumentId: label}, statuses: {propositionId: status}}.
  function evaluate(sb, off) {
    const offC = asSet(off && off.conflicts), offP = asSet(off && off.premises);
    const present = sb.arguments.filter(a => holds(a.when, offC) && !a.uses.some(p => offP.has(p)));
    const ids = present.map(a => a.id), idSet = new Set(ids);
    const defeats = sb.defeats.filter(d => idSet.has(d.attacker) && idSet.has(d.target) && holds(d.when, offC))
      .map(d => [d.attacker, d.target]);
    const label = groundedLabelling(ids, defeats);
    const byConclusion = new Map();
    present.forEach(a => { if (!byConclusion.has(a.conclusion)) byConclusion.set(a.conclusion, []); byConclusion.get(a.conclusion).push(a.id); });
    const labelsOf = lit => (byConclusion.get(lit) || []).map(id => label.get(id));
    const statuses = {};
    sb.propositions.forEach(p => {
      if (p.declined) { statuses[p.id] = 'declined'; return; }
      const pro = labelsOf(p.literal);
      const con = (sb.contraries[p.literal] || []).filter(c => holds(c.when, offC)).flatMap(c => labelsOf(c.lit));
      statuses[p.id] = pro.includes(IN) && con.includes(IN) ? 'inconsistent'
        : pro.includes(IN) ? 'accepted'
        : con.includes(IN) ? 'rejected'
        : pro.includes(UNDEC) || con.includes(UNDEC) ? 'undecided' : 'unsupported';
    });
    return { labels: Object.fromEntries(label), statuses };
  }

  const api = { evaluate, groundedLabelling };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.Sandbox = api;
})(typeof window !== 'undefined' ? window : globalThis);
