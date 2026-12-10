/* Trsee search: reads plain phrases the way an owner would type them, in Azerbaijani, Russian or English.
 * "3-cü blokda itkin ağaclar", "blok 4 cərgə 18", "az meyvəli Gala", "пропавшие в блоке 2", "best trees block 5".
 * It picks out a block (number or apple variety), a row, a problem (missing, low fruit, high fruit) and,
 * for people who have one, a tree code like B04-R18-T012. Rule based, no AI model: the same words always
 * give the same answer, and it works offline.
 *
 * TrseeSearch.run(query, {trees, blocks, farmPer}) returns
 *   {q, block, blocks, row, tree, problem, variety, matches, ranked, empty}
 * where matches is every tree that fits and ranked is the order to show them in (most in need of attention first).
 */
(function (g) {
  'use strict';
  // Fold case and Azerbaijani letters so "Ağac", "agac" and "AĞAC" are the same word
  function fold(s) {
    return String(s || '').replace(/İ/g, 'i').replace(/I/g, 'ı').toLowerCase()
      .replace(/ı/g, 'i').replace(/ə/g, 'e').replace(/ö/g, 'o').replace(/ü/g, 'u')
      .replace(/ğ/g, 'g').replace(/ş/g, 's').replace(/ç/g, 'c').replace(/ё/g, 'е');
  }
  var BLOCK = '(?:blok|block|блок)[a-zа-я]*';
  var ROW = '(?:cerge|row|ряд)[a-zа-я]*';
  var ORD = '-?\\s*(?:ci|cu|nci|ncu|inci|unci|uncu|th|st|nd|rd|й|ый|ий|ой|ом|ем)';
  var TREE = '(?:agac|tree|дерев)[a-zа-я]*';
  // Problem words, already folded. Order matters: "en az" is low, "en cox" is high.
  var PROBLEMS = [
    ['missing', /(itkin|quru|olu|bos yer|yeniden ek|missing|dead|gap|empty|replant|пропав|сух|мертв|пуст|подсад)/],
    ['high', /(en cox|cox meyve|yaxsi|guclu|en guclu|high|best|top|most|strong|много|лучш|высок|сильн)/],
    ['low', /(en az|az meyve|\baz\b|zeif|asagi|pis|xeste|problem|low|weak|poor|few|sick|bad|мало|слаб|низк|плох|болезн|проблем)/]
  ];
  function num(re, s) { var m = s.match(re); return m ? +m[1] : null; }

  function parse(q, ctx) {
    var s = fold(q).replace(/[«»"“”]/g, ' ');
    var out = { q: q, block: null, blocks: null, row: null, tree: null, problem: null, variety: null };
    // A tree code anywhere: B04-R18-T012, b4 r18 t12
    var code = s.match(/b\s*0*(\d+)\s*[-\s.]*\s*r\s*0*(\d+)\s*[-\s.]*\s*t\s*0*(\d+)/);
    if (code) { out.block = +code[1]; out.row = +code[2]; out.tree = +code[3]; }
    // "blok 3", "3-cü blok", "блок 3", "block #3", "b3"
    // An ordinal before the word wins ("4-cü blok", "18-ci cərgə", "3rd row"), then a number after it ("blok 4")
    if (out.block == null) out.block = num(new RegExp('(\\d+)\\s*' + ORD + '\\s+' + BLOCK), s);
    if (out.block == null) out.block = num(new RegExp(BLOCK + '\\s*(?:no|n|№|#)?\\s*(\\d+)'), s);
    if (out.block == null) out.block = num(/\bb\s*0*(\d+)\b/, s);
    if (out.row == null) out.row = num(new RegExp('(\\d+)\\s*' + ORD + '\\s+' + ROW), s);
    if (out.row == null) out.row = num(new RegExp(ROW + '\\s*(?:no|n|№|#)?\\s*(\\d+)'), s);
    if (out.row == null) out.row = num(/\br\s*0*(\d+)\b/, s);
    if (out.tree == null) out.tree = num(new RegExp(TREE + '\\s*(?:no|n|№|#)\\s*(\\d+)'), s);
    for (var i = 0; i < PROBLEMS.length; i++) if (PROBLEMS[i][1].test(s)) { out.problem = PROBLEMS[i][0]; break; }
    // Variety names pick their blocks: "Gala" means blocks 4 and 6
    (ctx.blocks || []).forEach(function (b) {
      var v = fold(b.v), first = v.split(' ')[0];
      if (s.indexOf(v) >= 0 || (first.length > 2 && new RegExp('\\b' + first + '\\b').test(s))) {
        out.variety = b.v; (out.blocks = out.blocks || []).push(b.n);
      }
    });
    if (out.variety) out.blocks = (ctx.blocks || []).filter(function (b) { return b.v === out.variety; }).map(function (b) { return b.n; });
    // Bare numbers with no words around them: 3 → block 3, "4 18" → block 4 row 18, "4 18 12" → that tree
    var words = s.replace(/\d+/g, ' ').replace(/[^a-zа-я]+/g, ' ').trim();
    if (out.block == null && out.row == null && !words) {
      var ns = (s.match(/\d+/g) || []).map(Number);
      if (ns.length) { out.block = ns[0]; out.row = ns[1] == null ? null : ns[1]; out.tree = ns[2] == null ? null : ns[2]; }
    }
    if (out.block != null && !(ctx.blocks || []).some(function (b) { return b.n === out.block; })) out.badBlock = out.block;
    return out;
  }

  function run(q, ctx) {
    var r = parse(q, ctx), avg = ctx.farmPer || 1;
    r.empty = !(r.block != null || r.blocks || r.row != null || r.tree != null || r.problem);
    if (r.empty || r.badBlock != null) { r.matches = []; r.ranked = []; return r; }
    var inBlocks = r.block != null ? [r.block] : r.blocks;
    r.matches = ctx.trees.filter(function (t) {
      if (inBlocks && inBlocks.indexOf(t.b) < 0) return false;
      if (r.row != null && t.row !== r.row) return false;
      if (r.tree != null && t.k !== r.tree) return false;
      if (r.problem === 'missing') return t.miss;
      if (r.problem === 'low') return !t.miss && t.f < avg * 0.8;
      if (r.problem === 'high') return !t.miss && t.f > avg * 1.2;
      return true;
    });
    // Rank: what needs attention first. Missing trees, then the least fruit; "high" ranks the most fruit first.
    r.ranked = r.matches.slice().sort(function (a, b) {
      if (r.problem === 'high') return b.f - a.f;
      if (r.problem === 'missing') return a.b - b.b || a.row - b.row || a.k - b.k;
      if (a.miss !== b.miss) return a.miss ? -1 : 1;
      return a.f - b.f;
    });
    return r;
  }

  g.TrseeSearch = { run: run, parse: parse, fold: fold };
})(window);
