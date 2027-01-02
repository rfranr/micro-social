const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {spawnSync} = require('node:child_process');
const {parseExport, matchingNodes, graphView, sourceHref} = require('./graph.js');

const node = (uid, type = 'A') => ({uid, type, title: null, path: null, fields: {}});
const fixture = {
  schema_version: 1, scope: 'document_graph', types: ['A', 'B'], roles: ['first', 'second'],
  nodes: [{...node('ONE'), title: 'Mixed Case', path: 'docs/a #.md', fields: {NOTE: ['a\n', 'b']}},
    node('TWO', 'B'), node('THREE', 'B'), node('ISOLATED')],
  edges: [{source: 'ONE', role: 'first', target: 'TWO'},
    {source: 'ONE', role: 'second', target: 'TWO'}, {source: 'THREE', role: 'first', target: 'TWO'}],
};
const parse = data => parseExport(JSON.stringify(data));
const uids = nodes => nodes.map(node => node.uid);

test('loads export unchanged and rejects malformed or unsupported graphs', () => {
  assert.throws(() => parseExport('{'));
  const graph = parse(fixture);
  assert.deepEqual(graph.nodes, fixture.nodes);
  assert.deepEqual(graph.edges, fixture.edges);
  for (const invalid of [null, {...fixture, schema_version: 2}, {...fixture, scope: 'other'},
    {...fixture, nodes: [...fixture.nodes, fixture.nodes[0]]},
    {...fixture, nodes: [{...node('ONE'), fields: {BAD: [42]}}]},
    {...fixture, nodes: [{...node('ONE'), path: '../outside.md'}]},
    {...fixture, edges: [{source: 'ONE', role: 'unknown', target: 'TWO'}]},
    {...fixture, edges: [{source: 'ONE', role: 'first', target: 'unknown'}]},
    {...fixture, edges: [...fixture.edges, fixture.edges[0]]}]) assert.throws(() => parse(invalid));
  assert.deepEqual(graphView(parse({...fixture, nodes: [], edges: []})), {nodes: [], edges: []});
});

test('search, type and role filters, directional neighbors, focus, and source metadata', () => {
  const graph = parse(fixture);
  assert.deepEqual(uids(matchingNodes(graph, ' MIXED case ')), ['ONE']);
  assert.deepEqual(uids(matchingNodes(graph, 'two', 'B')), ['TWO']);
  assert.deepEqual(graphView(graph, {matches: matchingNodes(graph, 'missing')}), {nodes: [], edges: []});
  const oneHop = graphView(graph, {focus: 'ONE'});
  assert.deepEqual(uids(oneHop.nodes), ['ONE', 'TWO']);
  assert.deepEqual(oneHop.edges, fixture.edges.slice(0, 2));
  assert.deepEqual(graphView(graph, {focus: 'ONE', depth: 2}).edges, fixture.edges);
  assert.deepEqual(graphView(graph, {focus: 'TWO'}).edges, fixture.edges); // Traverse incoming links too.
  assert.deepEqual(graphView(graph, {focus: 'ONE', depth: 2, role: 'second'}).edges, [fixture.edges[1]]);
  assert.deepEqual(graphView(graph, {matches: matchingNodes(graph, '', 'A'), focus: 'ONE'}).edges, []);
  assert.deepEqual(graphView(graph, {focus: 'ISOLATED'}), {nodes: [fixture.nodes[3]], edges: []});
  assert.equal(sourceHref(graph.byUid.get('ONE').path), '../../docs/a%20%23.md');
  assert.equal(sourceHref(graph.byUid.get('TWO').path), null);
});

test('real CLI export: visible data, filters and source metadata match the contract', () => {
  const result = spawnSync('.venv/bin/python', ['tooling/model-cli/main.py', '--project', '.', 'export'],
    {encoding: 'utf8', env: {...process.env, PYTHONPATH: '.'}});
  assert.equal(result.status, 0, result.stderr);
  const raw = JSON.parse(result.stdout), graph = parseExport(result.stdout);
  assert.deepEqual(graphView(graph), {nodes: raw.nodes, edges: raw.edges});
  const uid = 'DR-USER-EVENT';
  const original = raw.nodes.find(node => node.uid === uid);
  const incident = raw.edges.filter(edge => edge.source === uid || edge.target === uid);
  assert.ok(incident.length);
  assert.deepEqual(graph.byUid.get(uid), original);
  const visible = new Set([uid, ...incident.flatMap(edge => [edge.source, edge.target])]);
  assert.deepEqual(graphView(graph, {focus: uid}), {
    nodes: raw.nodes.filter(node => visible.has(node.uid)),
    edges: raw.edges.filter(edge => visible.has(edge.source) && visible.has(edge.target)),
  });
  const role = incident[0].role, type = original.type;
  assert.deepEqual(graphView(graph, {matches: matchingNodes(graph, '', type), role}).edges,
    raw.edges.filter(edge => edge.role === role && [edge.source, edge.target].every(
      endpoint => raw.nodes.some(node => node.uid === endpoint && node.type === type))));
  assert.ok(readFileSync(original.path, 'utf8').includes(uid));
  assert.equal(sourceHref(original.path), '../../model/domain/relationships.md');
});
