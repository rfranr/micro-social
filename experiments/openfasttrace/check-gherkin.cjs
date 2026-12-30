// Syntax only: no step definitions or application behavior are executed.
const fs = require('node:fs');
const { generateMessages } = require('@cucumber/gherkin');
const { IdGenerator, SourceMediaType } = require('@cucumber/messages');
const path = process.argv[2];
const envelopes = generateMessages(fs.readFileSync(path, 'utf8'), path,
  SourceMediaType.TEXT_X_CUCUMBER_GHERKIN_PLAIN, {
    newId: IdGenerator.incrementing(), includeSource: false,
    includeGherkinDocument: true, includePickles: true
  });
const errors = envelopes.filter(e => e.parseError);
if (errors.length) {
  console.error(JSON.stringify(errors, null, 2));
  process.exit(1);
}
console.log(`Gherkin syntax OK; ${envelopes.filter(e => e.pickle).length} scenarios; behavior NOT executed`);
