// Sortery: one game, several variants. Each variant is its own page in its own folder, with its own
// look and its own renderer (Nuts & Bolts: three.js; Water: a 2D canvas); they share the rules in
// core.js and this switch, which sits in every variant's lobby (GameLobby.choice).
//
// Loaded as a classic script after i18n.js and gamelobby.js:
//   <script src="../variants.js" data-variant="water"></script>
// It remembers the variant the player is in, so the hub's Sortery card (index.html) opens it next time.
(function () {
  "use strict";
  var KEY = "sortery.variant";
  var me = document.currentScript && document.currentScript.getAttribute("data-variant");
  var ICON = {
    "nuts-and-bolts": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="M7.5 3.5h9L21 12l-4.5 8.5h-9L3 12zM12 8.6a3.4 3.4 0 1 0 0 6.8 3.4 3.4 0 0 0 0-6.8z"/></svg>',
    water: '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" d="M8.5 2.5h7M9.5 2.5v6.2L5.2 17a3 3 0 0 0 2.7 4.5h8.2a3 3 0 0 0 2.7-4.5l-4.3-8.3V2.5"/><path fill="currentColor" d="M7.2 15h9.6l1.4 2.7a1.6 1.6 0 0 1-1.4 2.3H7.2a1.6 1.6 0 0 1-1.4-2.3z"/></svg>'
  };
  var VARIANTS = ["nuts-and-bolts", "water"];

  I18n.add({
    en: {
      "sortery.variant": "Variant",
      "sortery.nuts-and-bolts": "Nuts & Bolts",
      "sortery.nuts-and-bolts.note": "Screw the nuts",
      "sortery.water": "Water",
      "sortery.water.note": "Pour the colours",
    },
    nl: {
      "sortery.variant": "Variant",
      "sortery.nuts-and-bolts": "Nuts & Bolts",
      "sortery.nuts-and-bolts.note": "Draai de moeren",
      "sortery.water": "Water",
      "sortery.water.note": "Schenk de kleuren",
    },
  });

  function remember(v) { try { localStorage.setItem(KEY, v); } catch (e) { /* storage blocked: the hub opens the default */ } }
  if (me) remember(me);

  window.Sortery = {
    variants: VARIANTS,
    current: me,
    /** The variant switch for a lobby. Choosing another variant opens its page (in place of this one). */
    choice: function () {
      return GameLobby.choice({
        label: I18n.t("sortery.variant"),
        value: me,
        options: VARIANTS.map(function (v) { return { value: v, label: I18n.t("sortery." + v), note: I18n.t("sortery." + v + ".note"), icon: ICON[v] }; }),
        onChoose: function (v) { remember(v); location.replace("../" + v + "/index.html"); },
      });
    },
  };
})();
