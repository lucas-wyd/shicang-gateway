import MiniSearch from "minisearch";
import { readFileSync } from "node:fs";

// Exact replica of shicang src/lib/retrieval/search.ts createBookmarkIndex
const stopWords = new Set("a an and are as at be by for from in is it of on or that the this to was with 的 了 和 与 是 在 一个 这 那 如何 什么 可以 收藏 保存 内容 示例 关于 我们 你 我".split(" "));
const segmenter = new Intl.Segmenter("zh", { granularity: "word" });
const normalize = (value) => value.normalize("NFKC").toLowerCase();
function terms(value) {
  return [...segmenter.segment(normalize(value))]
    .filter((part) => part.isWordLike && part.segment.length <= 64 && !stopWords.has(part.segment))
    .map((part) => part.segment);
}
function content(item) {
  return {
    title: /^https?:\/\//i.test(item.title) ? "" : item.title,
    description: item.description || "",
    topics: item.topics.join(" "), tags: item.tags.join(" "),
    note: item.note, summary: item.summary, excerpt: item.excerpt,
  };
}

const corpus = JSON.parse(readFileSync("data/corpus-snapshot-2026-12-18.json", "utf-8"));
const items = corpus.items;
const index = new MiniSearch({
  fields: ["title", "description", "topics", "tags", "note", "summary", "excerpt", "url", "source", "author"],
  tokenize: terms,
  searchOptions: { boost: { title: 4, description: 3, topics: 3, tags: 3, note: 2, summary: 2 }, combineWith: "OR" },
});
index.addAll(items.map((item) => ({ ...item, ...content(item) })));

// Parse pool file: task id, query, grades by item id
const poolPath = process.argv[2] || "data/pool-dev.md";
const text = readFileSync(poolPath, "utf-8");
const tasks = {};
for (const section of text.split(/^## /m)) {
  const m = section.match(/^([AU]\d+) (.+)/);
  if (!m) continue;
  const grades = {};
  for (const g of section.matchAll(/- grade=(\S+) \|.*\n {2}desc:.*\n {2}tags:.*\n {2}id: (\S+)/g)) {
    grades[g[2]] = g[1];
  }
  tasks[m[1]] = { query: m[2], grades };
}

const RELEVANCE = { "0": 0, "1": 1, "1+": 1, "2": 2 };
function ndcgAt5(ids, grades) {
  const dcg = ids.slice(0, 5).reduce((s, id, i) => s + (RELEVANCE[grades[id]] || 0) / Math.log2(i + 2), 0);
  const ideal = Object.values(grades).map((g) => RELEVANCE[g]).sort((a, b) => b - a).slice(0, 5);
  const idcg = ideal.reduce((s, rel, i) => s + rel / Math.log2(i + 2), 0);
  return idcg ? dcg / idcg : null;
}
function recallAt10(ids, grades, wanted) {
  const total = Object.values(grades).filter((g) => wanted.includes(g)).length;
  if (!total) return null;
  const hit = ids.slice(0, 10).filter((id) => wanted.includes(grades[id])).length;
  return hit / total;
}

const rows = [];
for (const [taskId, { query, grades }] of Object.entries(tasks).sort()) {
  const results = index.search(query, { prefix: true, fuzzy: 0.15 });
  const ids = results.map((r) => String(r.id));
  const row = {
    task: taskId,
    query,
    returned: ids.length,
    ndcg5: ndcgAt5(ids, grades),
    recall10: recallAt10(ids, grades, ["1", "1+", "2"]),
    actionable10: recallAt10(ids, grades, ["1+", "2"]),
    top5: results.slice(0, 5).map((r) => ({ id: String(r.id), score: r.score, grade: grades[String(r.id)] || "0" })),
  };
  rows.push(row);
  console.log(taskId, query);
  console.log(`  site-search returned=${row.returned} nDCG@5=${row.ndcg5?.toFixed(3)} Recall@10=${row.recall10?.toFixed(3)} actionable=${row.actionable10?.toFixed(3)}`);
}

const answerable = rows.filter((r) => r.task.startsWith("A"));
const mean = (key) => {
  const vals = answerable.map((r) => r[key]).filter((v) => v !== null);
  return vals.reduce((a, b) => a + b, 0) / vals.length;
};
console.log("\nmean over answerable tasks (A*)");
console.log(`site-search nDCG@5=${mean("ndcg5").toFixed(3)} Recall@10=${mean("recall10").toFixed(3)} actionable=${mean("actionable10").toFixed(3)}`);
console.log("\nU tasks returned counts (no refusal mechanism):");
for (const r of rows.filter((r) => r.task.startsWith("U"))) {
  console.log(`  ${r.task} returned=${r.returned} top1_grade=${r.top5[0]?.grade ?? "-"}`);
}
