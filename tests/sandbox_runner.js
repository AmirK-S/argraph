'use strict';
// Reads {sandbox, cases:[{off_conflicts, off_premises}]} per graph from a JSON file and prints
// what src/argraph/static/sandbox.js computes for each case.
const fs = require('fs');
const { evaluate } = require(process.argv[2]);
const graphs = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
console.log(JSON.stringify(graphs.map(g => g.cases.map(c =>
  evaluate(g.sandbox, { conflicts: c.off_conflicts, premises: c.off_premises })))));
