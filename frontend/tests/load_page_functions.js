// Loads named top-level functions straight out of public/index.html into a sandbox, so the tests run
// the exact code the page ships instead of a copy.
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const INDEX_HTML = path.join(__dirname, '..', 'public', 'index.html');

function extractFunction(source, name) {
  let start = source.indexOf(`function ${name}(`);
  if (start === -1) throw new Error(`function ${name} not found in index.html`);
  if (start >= 6 && source.slice(start - 6, start) === 'async ') {
    start -= 6;
  }
  const bodyStart = source.indexOf('{', source.indexOf(')', start));
  let depth = 0;
  for (let i = bodyStart; i < source.length; i += 1) {
    if (source[i] === '{') depth += 1;
    else if (source[i] === '}') {
      depth -= 1;
      if (depth === 0) return source.slice(start, i + 1);
    }
  }
  throw new Error(`unbalanced braces in function ${name}`);
}

function loadPageFunctions(names, globals = {}) {
  const source = fs.readFileSync(INDEX_HTML, 'utf8');
  const sandbox = {
    NO_PHOTO_PLACEHOLDER_SVG: 'data:image/svg+xml;utf8,%3Csvg%3E%3C%2Fsvg%3E',
    COMPANY_PHONE_E164: '+918200859223',
    COMPANY_PHONE_DISPLAY: '+91 8200859223',
    COMPANY_CONTACT_NAME: 'KP Auction Realty',
    isAdminUser: () => false,
    ...globals,
  };
  vm.createContext(sandbox);
  vm.runInContext(names.map(n => extractFunction(source, n)).join('\n\n'), sandbox);
  return sandbox;
}

module.exports = { loadPageFunctions };
