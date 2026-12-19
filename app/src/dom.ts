// DOM helpers shared by the pages: every string reaches the page as a text node, never as markup.
export type Kid = Node | string | number | null | false | undefined | Kid[];
export type Attrs = Record<string, unknown> | null;

export const flat = (k: Kid): (Node | string)[] => Array.isArray(k) ? k.flatMap(flat) : k == null || k === false ? [] : [typeof k === 'number' ? String(k) : k];

function make<E extends Element>(node: E, attrs: Attrs, kids: Kid[]): E {
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'style') (node as unknown as ElementCSSInlineStyle).style.cssText = String(v); // the server's CSP drops style attributes; the CSSOM is allowed
    else if (typeof v === 'function') node.addEventListener(k.slice(2), v as EventListener);
    else node.setAttribute(k, v === true ? '' : String(v));
  }
  node.append(...flat(kids));
  return node;
}
export const h = (tag: string, attrs: Attrs, ...kids: Kid[]): HTMLElement => make(document.createElement(tag), attrs, kids);
export const s = (tag: string, attrs: Attrs, ...kids: Kid[]): SVGElement => make(document.createElementNS('http://www.w3.org/2000/svg', tag), attrs, kids);
