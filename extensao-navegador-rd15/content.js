(function () {
  "use strict";

  var DICT = window.__XMIR_PT_BR_DICT__ || {};
  var KEYS = Object.keys(DICT);
  // Longest-first so a longer phrase is matched before a shorter substring of it.
  KEYS.sort(function (a, b) { return b.length - a.length; });

  var HAN_RE = /[\u4e00-\u9fff]/;
  var ATTRS_TO_TRANSLATE = ["placeholder", "title", "alt", "aria-label", "value"];
  var SKIP_TAGS = { SCRIPT: 1, STYLE: 1, NOSCRIPT: 1, TEXTAREA: 1 };

  function translateString(s) {
    if (!s || !HAN_RE.test(s)) return s;
    var exact = DICT[s];
    if (exact !== undefined) return exact;

    var out = s;
    // Replace any catalog phrase that appears inside this string.
    for (var i = 0; i < KEYS.length; i++) {
      var k = KEYS[i];
      if (out.indexOf(k) !== -1) {
        out = out.split(k).join(DICT[k]);
        if (!HAN_RE.test(out)) break;
      }
    }
    return out;
  }

  function translateTextNode(node) {
    var original = node.nodeValue;
    if (!original || !HAN_RE.test(original)) return;
    var translated = translateString(original);
    if (translated !== original) node.nodeValue = translated;
  }

  function translateElementAttrs(el) {
    for (var i = 0; i < ATTRS_TO_TRANSLATE.length; i++) {
      var attr = ATTRS_TO_TRANSLATE[i];
      if (!el.hasAttribute || !el.hasAttribute(attr)) continue;
      // Don't mangle real form input values (e.g. typed SSID/password fields).
      if (attr === "value" && (el.tagName === "INPUT" || el.tagName === "TEXTAREA")) continue;
      var val = el.getAttribute(attr);
      if (!val || !HAN_RE.test(val)) continue;
      var translated = translateString(val);
      if (translated !== val) el.setAttribute(attr, translated);
    }
  }

  function walk(root) {
    if (root.nodeType === Node.TEXT_NODE) {
      translateTextNode(root);
      return;
    }
    if (root.nodeType !== Node.ELEMENT_NODE && root.nodeType !== Node.DOCUMENT_FRAGMENT_NODE) return;
    if (root.nodeType === Node.ELEMENT_NODE) {
      if (SKIP_TAGS[root.tagName]) return;
      translateElementAttrs(root);
    }
    var child = root.firstChild;
    while (child) {
      walk(child);
      child = child.nextSibling;
    }
  }

  function translateDocumentTitle() {
    if (document.title && HAN_RE.test(document.title)) {
      document.title = translateString(document.title);
    }
  }

  function runFullPass() {
    translateDocumentTitle();
    if (document.body) walk(document.body);
  }

  // Initial pass as soon as there is a body, then keep retrying briefly while
  // the app's JS bundle renders the real UI.
  function start() {
    runFullPass();
    var tries = 0;
    var interval = setInterval(function () {
      runFullPass();
      tries++;
      if (tries > 20) clearInterval(interval); // ~10s of polling, then rely on the observer
    }, 500);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }

  // The MiWiFi panel re-renders chunks of the DOM via JS after XHR calls,
  // so a one-time pass isn't enough - watch for new/changed nodes.
  var observer = new MutationObserver(function (mutations) {
    for (var i = 0; i < mutations.length; i++) {
      var m = mutations[i];
      if (m.type === "characterData") {
        translateTextNode(m.target);
      } else if (m.type === "attributes") {
        if (ATTRS_TO_TRANSLATE.indexOf(m.attributeName) !== -1 && m.target.nodeType === Node.ELEMENT_NODE) {
          translateElementAttrs(m.target);
        }
      } else if (m.addedNodes && m.addedNodes.length) {
        for (var j = 0; j < m.addedNodes.length; j++) {
          walk(m.addedNodes[j]);
        }
      }
    }
  });

  function observeWhenReady() {
    if (document.body) {
      observer.observe(document.documentElement, {
        childList: true,
        subtree: true,
        characterData: true,
        attributes: true,
        attributeFilter: ATTRS_TO_TRANSLATE
      });
    } else {
      setTimeout(observeWhenReady, 50);
    }
  }
  observeWhenReady();
})();
