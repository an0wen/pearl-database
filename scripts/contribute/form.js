"use strict";

const kinds = {source: "Source", thermo: "Thermo data", eos: "EOS"};
let nextId = 0;

function element(tag, text, attributes = {}) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  return node;
}

function select(options) {
  const node = element("select");
  for (const [value, label] of options) node.append(element("option", label, {value}));
  return node;
}

function control(type) {
  if (type === "boolean" || type === "bool") {
    return select([["", "None"], ["true", "True"], ["false", "False"]]);
  }
  return type === "string" ? element("textarea", "", {rows: "1"}) : element("input");
}

function helpTooltip(label, description, id) {
  const help = element("span", "", {class: "help"});
  const button = element("button", "?", {
    type: "button", "aria-label": `Help for ${label}`, "aria-describedby": id
  });
  button.addEventListener("click", event => event.stopPropagation());
  help.append(button, element("span", description, {id, role: "tooltip"}));
  return help;
}

function isWideField(label) {
  return /(?:^|[._\s])(?:notes|status)$/i.test(label);
}

function labeled(label, input, metadata = {}) {
  const wide = isWideField(label);
  const field = element("div", "", {class: wide ? "field field-wide" : "field"});
  const captionGroup = element("div", "", {class: "field-caption"});
  input.id = `field-${++nextId}`;
  const caption = element("label", label, {for: input.id});
  if (metadata.required) {
    caption.append(element("span", " *", {class: "required", "aria-hidden": "true"}));
  }
  captionGroup.append(caption);
  if (metadata.unit && !["-", "—"].includes(metadata.unit)) {
    captionGroup.append(element("span", ` (${metadata.unit})`, {class: "unit"}));
  }
  if (metadata.description) {
    captionGroup.append(helpTooltip(label, metadata.description, `${input.id}-help`));
  }
  field.append(captionGroup, input);
  return field;
}

function quoted(value) {
  return JSON.stringify(value).replace(/\u007f/g, "\\u007f");
}

function scalar(value, type) {
  if (type === "string") return quoted(value);
  if (type === "boolean" || type === "bool") {
    if (value === "true" || value === "false") return value;
    throw new Error("Choose True or False.");
  }
  const numeric = value.trim();
  if (type === "integer") {
    if (!/^[+-]?\d+$/.test(numeric)) throw new Error("Enter a whole number.");
    const integer = BigInt(numeric);
    if (integer < -(2n ** 63n) || integer >= 2n ** 63n) {
      throw new Error("Enter a signed 64-bit integer.");
    }
    return String(integer);
  }
  if (!/^[+-]?\d+(?:\.\d+)?(?:e[+-]?\d+)?$/i.test(numeric) ||
      !Number.isFinite(Number(numeric))) {
    throw new Error("Enter a finite number, such as 1.5 or 2e-3.");
  }
  // Preserve the entered precision while removing leading zeros prohibited by TOML.
  const normalized = numeric.replace(/^([+-]?)0+(?=\d)/, "$1");
  return /[.e]/i.test(normalized) ? normalized : `${normalized}.0`;
}

function readControl(input, type, required) {
  input.setCustomValidity("");
  if (!input.value.trim()) {
    if (!required) return undefined;
    input.setCustomValidity("This field is required.");
    throw input;
  }
  try {
    return scalar(input.value, type);
  } catch (error) {
    input.setCustomValidity(error.message);
    throw input;
  }
}

function definedField(path, definition) {
  const label = path.split(".").at(-1);
  const first = control(definition.type);
  if (definition.required) first.setAttribute("aria-required", "true");
  const field = labeled(label, first, definition);
  const inputs = [first];
  const list = element("input", "", {type: "checkbox"});
  if (definition.allow_list) {
    const toggle = element("label", "", {class: "list-toggle"});
    toggle.append(list, "Multiple values");
    const extra = element("div");
    const add = element("button", "Add value", {type: "button", hidden: ""});
    list.addEventListener("change", () => { extra.hidden = add.hidden = !list.checked; });
    add.addEventListener("click", () => {
      const input = control(definition.type);
      const row = element("div", "", {class: "row"});
      const remove = element("button", "Remove", {type: "button"});
      remove.addEventListener("click", () => {
        inputs.splice(inputs.indexOf(input), 1);
        row.remove();
        add.focus();
      });
      row.append(labeled(`Additional ${label}`, input), remove);
      extra.append(row);
      inputs.push(input);
      input.focus();
    });
    extra.hidden = true;
    field.append(toggle, extra, add);
  }
  return {path, field, input: first, read() {
    const active = list.checked ? inputs : [first];
    if (!definition.required && active.every(input => !input.value.trim())) return undefined;
    const values = active.map(input => readControl(input, definition.type, true));
    return list.checked ? `[${values.join(", ")}]` : values[0];
  }};
}

function expandable(section, names, readFields) {
  const container = element("div");
  const rows = element("div");
  const add = element("button", "Add field", {type: "button"});
  add.addEventListener("click", () => {
    const row = element("div", "", {class: "row"});
    const name = select([["", "Choose a field"], ...names.map(key => [key, key])]);
    const type = select([["string", "Text"], ["float", "Number"], ["integer", "Integer"],
      ["boolean", "Boolean"], ["array", "List"]]);
    type.value = section === "parameters" ? "float" : "string";
    let value;
    let valueField;
    function updateValue() {
      value = control(type.value === "array" ? "string" : type.value);
      valueField?.remove();
      valueField = labeled(type.value === "array" ? "List (e.g. [1, 2])" : "Value", value);
      valueField.classList.toggle("field-wide", isWideField(name.value));
      row.insertBefore(valueField, remove);
    }
    const remove = element("button", "Remove", {type: "button"});
    const entry = {
      section,
      get path() { return `${section}.${name.value}`; },
      read() {
        name.setCustomValidity("");
        if (!name.value) {
          if (!value.value.trim()) return undefined;
          name.setCustomValidity("Choose a field name.");
          throw name;
        }
        if (type.value !== "array") return readControl(value, type.value, type.value !== "boolean");
        value.setCustomValidity("");
        try {
          const items = JSON.parse(value.value);
          if (!Array.isArray(items) || items.some(item =>
            !["string", "number", "boolean"].includes(typeof item) ||
            (typeof item === "number" && (!Number.isFinite(item) ||
              (Number.isInteger(item) && !Number.isSafeInteger(item)))))) throw new Error();
          return `[${items.map(item => typeof item === "string" ? quoted(item) : String(item)).join(", ")}]`;
        } catch {
          value.setCustomValidity('Enter a list of text, numbers, or booleans, such as [1, 2] or ["a", "b"].');
          throw value;
        }
      },
      name,
    };
    remove.addEventListener("click", () => {
      readFields.splice(readFields.indexOf(entry), 1);
      row.remove();
      add.focus();
    });
    type.addEventListener("change", updateValue);
    name.addEventListener("change", () => {
      valueField.classList.toggle("field-wide", isWideField(name.value));
    });
    row.append(labeled("Field name", name), labeled("Value type", type), remove);
    updateValue();
    rows.append(row);
    readFields.push(entry);
    name.focus();
  });
  container.append(rows, add);
  return container;
}

function serialize(fields, sectionDefinitions = {}) {
  const values = new Map();
  for (const entry of fields) {
    const value = entry.read();
    if (value === undefined) continue;
    const path = entry.path;
    if ([...values.keys()].some(key => key === path || key.startsWith(`${path}.`) ||
        path.startsWith(`${key}.`))) {
      entry.name.setCustomValidity("Choose a field that does not duplicate or overlap another field.");
      throw entry.name;
    }
    values.set(path, {value, section: entry.section});
  }
  const tables = new Map([["", []]]);
  for (const [path, {value, section: declaredSection}] of values) {
    // A dotted allowed name belongs to its declaring section, e.g. [columns].
    const section = declaredSection ?? path.split(".").slice(0, -1).join(".");
    const key = path.slice(section ? section.length + 1 : 0);
    if (!tables.has(section)) tables.set(section, []);
    tables.get(section).push(`${tomlKey(key)} = ${value}`);
  }
  return [...tables].filter(([, lines]) => lines.length).map(([section, lines]) => {
    if (!section) return lines.join("\n");
    const description = sectionDefinitions[section]?.description;
    return [`[${tomlKey(section)}]`, ...(description ? commentLines(description) : []), ...lines].join("\n");
  }).join("\n\n") + "\n";
}

function tomlKey(path) {
  return path.split(".").map(part => /^[a-zA-Z0-9_-]+$/.test(part) ? part : quoted(part)).join(".");
}

function commentLines(text) {
  return text.split(/[\r\n]+/).map(line => `# ${line}`);
}

function buildForm(kind, schema) {
  const form = element("form");
  form.noValidate = true;
  const fields = [];
  const dynamicFields = [];
  const timestamp = element("input", "", {type: "checkbox"});
  const addCreator = element("input", "", {type: "checkbox"});
  const creator = element("input", "", {type: "text", "aria-label": "Creator name", disabled: ""});
  addCreator.addEventListener("change", () => { creator.disabled = !addCreator.checked; });
  const metadata = element("div", "", {class: "file-options"});
  for (const [text, checkbox] of [["Add timestamp", timestamp], ["Add creator", addCreator]]) {
    const label = element("label");
    label.append(checkbox, text);
    metadata.append(label);
  }
  metadata.append(creator);
  form.append(metadata);

  const fileLabel = kind === "source" ? null : element("input", "", {
    type: "text", "aria-required": "true"
  });
  const groups = new Map();
  function group(section) {
    if (!groups.has(section)) {
      const details = element("details");
      const label = section[0].toUpperCase() + section.slice(1).replaceAll("_", " ");
      const summary = element("summary", label);
      const definition = schema.sections?.[section];
      const names = Object.keys(schema.fields)
        .filter(path => section === "additional_details"
          ? !path.includes(".") && !schema.fields[path].required
          : path.startsWith(`${section}.`))
        .map(path => section === "additional_details" ? path : path.slice(section.length + 1));
      const description = definition?.description ||
        [...new Set([...names, ...(definition?.allowed_names || [])])].join(", ");
      if (description) summary.append(helpTooltip(label, description, `section-help-${++nextId}`));
      const content = element("div", "", {class: "section-content"});
      details.append(summary, content);
      groups.set(section, {details, content});
    }
    return groups.get(section);
  }
  const optionalRoot = group("additional_details");
  optionalRoot.details.hidden = true;

  for (const [path, definition] of Object.entries(schema.fields)) {
    const section = path.split(".").slice(0, -1).join(".");
    const container = section ? group(section).content : definition.required ? form : optionalRoot.content;
    const field = definedField(path, definition);
    fields.push(field);
    container.append(field.field);
    if (definition.required && section) group(section).details.open = true;
    if (!section && !definition.required) optionalRoot.details.hidden = false;
    if (path === "source_id" && fileLabel) {
      const labelField = labeled("File label", fileLabel, {required: true});
      const hint = element("div", "Use fewer than 15 characters if possible. Spaces and underscores are excluded.", {
        class: "hint", id: `${fileLabel.id}-hint`
      });
      fileLabel.setAttribute("aria-describedby", hint.id);
      labelField.append(hint);
      container.append(labelField);
    }
  }
  for (const [section, definition] of Object.entries(schema.sections || {})) {
    const container = group(section).content;
    const names = definition.allowed_names?.filter(name => !Object.hasOwn(schema.fields, `${section}.${name}`));
    if (names?.length) container.append(expandable(section, names, dynamicFields));
  }
  for (const {details} of groups.values()) form.append(details);

  const actions = element("div", "", {class: "actions"});
  const status = element("p", "", {role: "status"});
  actions.append(element("button", "Generate and download", {type: "submit"}), status);
  form.append(actions);
  form.addEventListener("submit", event => {
    event.preventDefault();
    status.textContent = "";
    let contents;
    try {
      contents = serialize([...fields, ...dynamicFields], schema.sections);
      if (fileLabel) {
        fileLabel.setCustomValidity("");
        if (!fileLabel.value || /[_\s<>:"/\\|?*\x00-\x1f\x7f]/u.test(fileLabel.value)) {
          fileLabel.setCustomValidity("Enter a file label without spaces, underscores, or filename separators.");
          throw fileLabel;
        }
      }
      if (addCreator.checked) readControl(creator, "string", true);
      const header = [];
      if (timestamp.checked) header.push(`# Timestamp: ${new Date().toISOString()}`);
      if (addCreator.checked) header.push(...commentLines(`Creator: ${creator.value.trim()}`));
      if (header.length) contents = `${header.join("\n")}\n\n${contents}`;
    } catch (input) {
      if (!(input instanceof HTMLElement)) throw input;
      const section = input.closest("details");
      if (section) section.open = true;
      status.textContent = "Check the highlighted field.";
      status.className = "error";
      input.focus();
      input.reportValidity();
      return;
    }
    const sourceField = fields.find(field => field.path === "source_id");
    const source = sourceField?.input.value.trim()
      .replace(/[^a-zA-Z0-9_-]+/g, "_");
    const url = URL.createObjectURL(new Blob([contents], {type: "application/toml"}));
    const label = fileLabel ? `_${fileLabel.value}` : "";
    const link = element("a", "", {href: url, download: `${source || "submission"}${label}_${kind}.toml`});
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    status.className = "";
    status.textContent = "Download started.";
  });
  return form;
}

function load() {
  const status = document.querySelector("#load-status");
  try {
    const schemas = JSON.parse(document.querySelector("#form-schemas").textContent);
    const tabs = document.querySelector("#tabs");
    const panels = document.querySelector("#panels");
    const entries = Object.entries(kinds).map(([kind, label]) => {
      const tab = element("button", label, {type: "button", role: "tab", id: `tab-${kind}`,
        "aria-controls": `panel-${kind}`});
      const panel = element("section", "", {role: "tabpanel", id: `panel-${kind}`,
        "aria-labelledby": tab.id});
      panel.append(buildForm(kind, schemas[kind]));
      return {tab, panel};
    });
    function activate(index, focus = false) {
      entries.forEach(({tab, panel}, i) => {
        tab.setAttribute("aria-selected", String(i === index));
        tab.tabIndex = i === index ? 0 : -1;
        panel.hidden = i !== index;
      });
      if (focus) entries[index].tab.focus();
    }
    entries.forEach(({tab, panel}, index) => {
      tab.addEventListener("click", () => activate(index));
      tab.addEventListener("keydown", event => {
        const targets = {
          ArrowLeft: (index + entries.length - 1) % entries.length,
          ArrowRight: (index + 1) % entries.length,
          Home: 0,
          End: entries.length - 1,
        };
        if (!Object.hasOwn(targets, event.key)) return;
        event.preventDefault();
        activate(targets[event.key], true);
      });
      tabs.append(tab);
      panels.append(panel);
    });
    activate(0);
    status.remove();
  } catch (error) {
    status.className = "error";
    status.textContent = "The forms could not be loaded. Reload the page to try again.";
    console.error(error);
  }
}

load();
