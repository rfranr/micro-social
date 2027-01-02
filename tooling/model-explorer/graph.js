const record = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const text = value => typeof value === 'string';
const name = value => text(value) && value.trim().length > 0;
const nullableText = value => value === null || text(value);
const relativePath = value => name(value) && !/[\\\u0000]/.test(value)
  && value.split('/').every(part => part && part !== '.' && part !== '..');

function sourceHref(path) {
  return relativePath(path) ? '../../' + path.split('/').map(encodeURIComponent).join('/') : null;
}

function parseExport(json) {
  const graph = JSON.parse(json);
  function require(condition, message) {
    if (!condition) throw new Error(message);
  }
  require(record(graph), 'Expected an export object.');
  require(graph.schema_version === 1 && graph.scope === 'document_graph',
    'Unsupported export: expected schema version 1 and scope document_graph.');
  for (const key of ['types', 'roles']) {
    const values = graph[key];
    require(Array.isArray(values) && values.every(name) && new Set(values).size === values.length,
      `Invalid ${key} declarations.`);
  }
  require(Array.isArray(graph.nodes) && Array.isArray(graph.edges), 'Expected nodes and edges arrays.');
  const types = new Set(graph.types), roles = new Set(graph.roles);
  const byUid = new Map(), adjacent = new Map();
  for (const [i, node] of graph.nodes.entries()) {
    require(record(node) && name(node.uid) && !byUid.has(node.uid) && types.has(node.type)
      && nullableText(node.title) && (node.path === null || relativePath(node.path))
      && record(node.fields) && Object.values(node.fields).every(value => text(value)
        || (Array.isArray(value) && value.every(text))), `Invalid node at index ${i}.`);
    byUid.set(node.uid, node);
    adjacent.set(node.uid, []);
  }
  const seen = new Set();
  for (const [i, edge] of graph.edges.entries()) {
    require(record(edge) && byUid.has(edge.source) && byUid.has(edge.target) && roles.has(edge.role),
      `Invalid edge at index ${i}.`);
    const key = JSON.stringify([edge.source, edge.role, edge.target]);
    require(!seen.has(key), `Duplicate edge at index ${i}.`);
    seen.add(key);
    adjacent.get(edge.source).push(edge);
    if (edge.target !== edge.source) adjacent.get(edge.target).push(edge);
  }
  return {...graph, byUid, adjacent};
}

function matchingNodes(graph, query = '', type = '') {
  const needle = query.trim().toLowerCase();
  return graph.nodes.filter(node => (!type || node.type === type)
    && (node.uid.toLowerCase().includes(needle) || node.title?.toLowerCase().includes(needle)));
}

// A role filter gates both traversal and visible edges. Search/type gate nodes,
// except that the selected focus stays visible to keep navigation anchored.
function graphView(graph, {matches = graph.nodes, role = '', focus = null, depth = 1} = {}) {
  const allowed = new Set(matches.map(node => node.uid));
  let visible = allowed;
  if (focus !== null) {
    allowed.add(focus);
    visible = new Set([focus]);
    let frontier = [focus];
    for (let hop = 0; hop < depth && frontier.length; hop++) {
      const next = [];
      for (const uid of frontier) {
        for (const edge of graph.adjacent.get(uid)) {
          if (role && edge.role !== role) continue;
          const other = edge.source === uid ? edge.target : edge.source;
          if (!allowed.has(other) || visible.has(other)) continue;
          visible.add(other);
          next.push(other);
        }
      }
      frontier = next;
    }
  }
  return {
    nodes: graph.nodes.filter(node => visible.has(node.uid)),
    edges: graph.edges.filter(edge => (!role || edge.role === role)
      && visible.has(edge.source) && visible.has(edge.target)),
  };
}

const explorerGraph = {sourceHref, parseExport, matchingNodes, graphView};
if (typeof module !== 'undefined') module.exports = explorerGraph;
