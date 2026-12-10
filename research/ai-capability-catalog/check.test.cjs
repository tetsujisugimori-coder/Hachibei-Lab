const test=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const vm=require("node:vm");
const src=fs.readFileSync(__dirname+"/index.html","utf8");
const d=JSON.parse(fs.readFileSync(__dirname+"/cards.json","utf8"));
const script=src.split("<script>").at(-1).split("</script>")[0];
const render=(data=d)=>{
 const nodes={};
 class N{
  constructor(){this.children=[];this.value="";this.callbacks={};}
  append(...items){this.children.push(...items)}
  replaceChildren(...items){this.children=items}
  addEventListener(k,cb){this.callbacks[k]=cb}
 }
 const document={querySelector(s){if(!nodes[s])nodes[s]=new N();if(s==="#catalog")nodes[s].textContent=JSON.stringify(data);return nodes[s]},createElement(){return new N()}};
 vm.runInNewContext(script,{document});return nodes;
};
test("HTML and canonical JSON exact semantic parity",()=>assert.deepEqual(JSON.parse(src.split('id="catalog">')[1].split("</script>")[0]),d));
test("eight unique stable IDs; valid classifications",()=>{assert.equal(d.cards.length,8);assert.equal(new Set(d.cards.map(c=>c.id)).size,8);assert.equal(new Set(d.cards.map(c=>c.category)).size,6);for(const c of d.cards){assert.match(c.id,/^HB-C0[1-8]$/u);assert.ok(d.categories[c.category]);}});
test("all fields nonempty; availability, tests and original evidence separate",()=>{for(const c of d.cards){for(const field of "actor environment inputOutput permission route conditions count evidenceType originalVerdict existence availability limits lastChecked recheck".split(" "))assert.ok(c[field]?.trim());assert.equal(c.thisRun,"NOT_TESTED");for(const [u,l] of c.sources){assert.match(u,/^https:\/\/github\.com\/tetsujisugimori-coder\//u);assert.ok(l.trim());}}});
test("cross-product observations never marked as dot success",()=>{const c=d.cards.find(x=>x.id==="HB-C06");assert.match(c.actor,/dot実測ではない/);assert.match(c.availability,/^dot UNKNOWN/);});
test("all cards render; category filters",()=>{const n=render();assert.equal(n["#cards"].children.length,8);n["#category"].value="F04";n["#category"].callbacks.change();assert.equal(n["#cards"].children.length,3);});
test("Japanese text and paired filters work; miss has no false card",()=>{const n=render();n["#query"].value="GitHub 不存在";n["#query"].callbacks.input();assert.equal(n["#status"].textContent,"1 / 8 件");n["#category"].value="F05";n["#category"].callbacks.change();assert.equal(n["#status"].textContent,"0 / 8 件");assert.match(n["#cards"].children[0].textContent,/一致するカードがありません/);});
test("no execution endpoint or auto-loaded external resource; hostile title stays text",()=>{assert.doesNotMatch(src,/<script[^>]+src=|\bfetch\s*\(|innerHTML|<iframe|sendBeacon/);const d2=structuredClone(d);d2.cards[0].title='<img src=x onerror="fail">';const n=render(d2);assert.equal(n["#cards"].children[0].children[1].textContent,d2.cards[0].title);});
