"use strict";
const query = document.getElementById("query");
const expected = document.getElementById("expected");
function renderRanking(id, ranking, relevant, passages) {
  const list = document.getElementById(id);
  list.replaceChildren();
  if (!ranking.length) {
    const li = document.createElement("li");
    li.className = "miss";
    li.textContent = "No matching passages";
    list.append(li);
    return;
  }
  ranking.slice(0, 5).forEach((key, i) => {
    const li = document.createElement("li");
    const isRelevant = relevant.includes(key);
    li.className = isRelevant ? "hit" : "miss";
    const title = document.createElement("strong");
    title.textContent = (i + 1) + ". " + key + (isRelevant ? " · Relevant" : "");
    const excerpt = document.createElement("span");
    excerpt.textContent = passages[key];
    li.append(title, excerpt);
    list.append(li);
  });
}
fetch("scenarios.json").then(response => {
  if (!response.ok) throw new Error("Failed to fetch scenarios");
  return response.json();
}).then(data => {
  query.replaceChildren();
  data.cases.forEach((row, index) => {
    const option = document.createElement("option");
    option.value = String(index);
    option.textContent = row.question;
    query.append(option);
  });
  function update() {
    const row = data.cases[Number(query.value)];
    expected.textContent = "Expected: " + (row.expected.join(", ") || "No relevant passages");
    renderRanking("baseline", row.bm25, row.expected, data.passages);
    renderRanking("fusion", row.fusion, row.expected, data.passages);
  }
  query.value = String(data.cases.findIndex(row => row.question === "RAG"));
  query.addEventListener("change", update);
  query.disabled = false;
  update();
}).catch(() => { expected.textContent = "Could not load evaluation data. Open the JSON link below."; });
