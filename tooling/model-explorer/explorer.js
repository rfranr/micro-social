'use strict';

const $ = id => document.getElementById(id);
let graph, cy, ids, history, state;
let loadSequence = 0;

function element(tag, text) {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  return el;
}

function options(select, label, values) {
  select.replaceChildren(new Option(label, ''), ...values.map(value => new Option(value, value)));
}

$('file').addEventListener('change', async () => {
  const file = $('file').files[0];
  if (!file) return;
  const sequence = ++loadSequence;
  $('file').value = ''; // Allow reloading the same file after re-exporting.
  $('explorer').hidden = true;
  $('status').textContent = `Reading ${file.name}…`;
  try {
    const contents = await file.text();
    if (sequence !== loadSequence) return;
    graph = explorerGraph.parseExport(contents);
    ids = new Map(graph.nodes.map((node, i) => [node.uid, `n${i}`]));
    history = [];
    state = {mode: 'list', focus: null, depth: 1};
    $('search').value = '';
    options($('type'), 'All types', graph.types);
    options($('role'), 'All roles', graph.roles);
    $('explorer').hidden = false;
    cy?.destroy();
    cy = cytoscape({container: $('graph'), minZoom: 0.02, maxZoom: 3, autoungrabify: true,
      boxSelectionEnabled: false, style: [
        {selector: 'node', style: {label: 'data(label)', 'background-color': 'data(color)',
          width: 23, height: 23, 'font-size': 10, 'text-wrap': 'wrap', 'text-max-width': 150,
          'text-valign': 'bottom', 'text-margin-y': 5}},
        {selector: 'node[focused]', style: {'border-color': '#17243b', 'border-width': 4}},
        {selector: 'edge', style: {label: 'data(role)', 'curve-style': 'bezier',
          'control-point-step-size': 70, 'target-arrow-shape': 'triangle',
          'target-arrow-color': '#52637a', 'line-color': '#52637a', width: 1.5,
          'font-size': 9, 'text-background-color': '#fafbfd', 'text-background-opacity': 1,
          'text-background-padding': 2}},
      ]});
    cy.on('tap', 'node', event => focus(event.target.data('uid')));
    render();
    $('status').textContent = `${graph.scope} · schema v${graph.schema_version} · ${graph.nodes.length} nodes · ${graph.edges.length} edges`;
  } catch (error) {
    if (sequence !== loadSequence) return;
    $('explorer').hidden = true;
    $('status').textContent = `Could not load ${file.name}: ${error.message}`;
  }
});

function focus(uid) {
  if (state.focus === uid) return;
  history.push(state);
  state = {mode: 'focus', focus: uid, depth: 1};
  render();
}

$('back').onclick = () => { state = history.pop(); render(); };
$('full').onclick = () => {
  if (state.mode !== 'full') history.push(state);
  state = {mode: 'full', focus: null, depth: 1};
  render();
};
$('expand').onclick = () => { state = {...state, depth: state.depth + 1}; render(); };
$('fit').onclick = () => cy.fit(undefined, 34);
$('search').oninput = $('type').onchange = $('role').onchange = () => render();

const label = node => node.title ? `${node.uid} — ${node.title}` : node.uid;
const color = type => `hsl(${(graph.types.indexOf(type) * 137.508) % 360}, 58%, 54%)`;

function jump(node) {
  const button = element('button', label(node));
  button.className = 'jump';
  if (node.uid === state.focus) button.setAttribute('aria-current', 'true');
  button.onclick = () => {
    focus(node.uid);
    $('selection').focus();
  };
  return button;
}

function typeList(nodes) {
  const list = $('artifacts');
  const collapsed = new Set([...list.querySelectorAll('details:not([open])')].map(el => el.dataset.type));
  list.replaceChildren();
  if (!nodes.length) list.append(element('p', 'No matching artifacts.'));
  for (const type of graph.types) {
    const group = nodes.filter(node => node.type === type);
    if (!group.length) continue;
    const section = element('details'), ul = element('ul');
    section.dataset.type = type;
    section.open = !collapsed.has(type);
    section.style.setProperty('--type-color', color(type));
    for (const node of group) {
      const li = element('li');
      li.append(jump(node));
      ul.append(li);
    }
    section.append(element('summary', `${type} (${group.length})`), ul);
    list.append(section);
  }
}

function details(node) {
  const panel = $('details');
  const heading = element('h2', node ? node.uid : 'Artifact details');
  heading.id = 'selection';
  heading.tabIndex = -1;
  panel.replaceChildren(heading);
  if (!node) {
    panel.append(element('p', 'Select an artifact to see its authored fields and links.'));
    return;
  }
  const metadata = element('dl');
  function pair(term, value) {
    const dd = element('dd');
    dd.append(value);
    metadata.append(element('dt', term), dd);
  }
  pair('Type', node.type);
  pair('Title', node.title ?? 'Unavailable');
  const href = explorerGraph.sourceHref(node.path);
  if (href) {
    const link = element('a', node.path);
    link.href = href;
    link.target = '_blank';
    link.rel = 'noopener';
    pair('Source file', link);
  } else pair('Source file', 'Unavailable');
  panel.append(metadata, element('h3', 'Authored fields'));
  const fields = element('dl');
  for (const [field, value] of Object.entries(node.fields)) {
    fields.append(element('dt', field));
    for (const entry of Array.isArray(value) ? value : [value]) fields.append(element('dd', entry));
  }
  panel.append(fields);
  for (const [end, other, title] of [['source', 'target', 'Outgoing →'], ['target', 'source', 'Incoming ←']]) {
    const edges = graph.adjacent.get(node.uid).filter(edge => edge[end] === node.uid);
    panel.append(element('h3', `${title} (${edges.length})`));
    if (!edges.length) panel.append(element('p', 'None.'));
    else {
      const ul = element('ul');
      for (const edge of edges) {
        const li = element('li');
        li.append(`${edge.role}: `, jump(graph.byUid.get(edge[other])));
        ul.append(li);
      }
      panel.append(ul);
    }
  }
}

function render() {
  const matches = explorerGraph.matchingNodes(graph, $('search').value, $('type').value);
  const {mode, focus: uid, depth} = state;
  const view = mode === 'list' ? {nodes: [], edges: []}
    : explorerGraph.graphView(graph, {matches, role: $('role').value, focus: uid, depth});
  typeList(matches);
  details(graph.byUid.get(uid));
  $('back').disabled = !history.length;
  $('expand').disabled = mode !== 'focus' || depth >= graph.nodes.length;
  $('fit').disabled = !view.nodes.length;
  $('view').textContent = mode === 'list' ? 'Select an artifact to explore its neighborhood, or open the full graph.'
    : `${uid ? `${uid} · up to ${depth} hop${depth === 1 ? '' : 's'}` : 'Full graph (current filters)'} · ${view.nodes.length} nodes · ${view.edges.length} edges${view.nodes.length ? '' : ' · No matching artifacts'}`;
  cy.batch(() => {
    cy.elements().remove();
    cy.add([
      ...view.nodes.map(node => ({data: {id: ids.get(node.uid), uid: node.uid,
        label: `${node.uid}\n${node.type}`, color: color(node.type),
        ...(node.uid === uid ? {focused: true} : {})}})),
      ...view.edges.map((edge, i) => ({data: {id: `e${i}`, source: ids.get(edge.source),
        target: ids.get(edge.target), role: edge.role}})),
    ]);
  });
  if (view.nodes.length) cy.layout({name: 'breadthfirst', directed: false,
    roots: uid ? cy.getElementById(ids.get(uid)) : undefined,
    nodeDimensionsIncludeLabels: true, spacingFactor: 1.65, padding: 34}).run();
}
