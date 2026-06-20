const ALGO_ORDER = ["brute_force", "memoized", "iterative"];
const ALGO_LABELS = {
  brute_force: { name: "Força bruta", dot: "dot-brute" },
  memoized: { name: "Memoização", dot: "dot-memo" },
  iterative: { name: "Iterativo", dot: "dot-iter" },
};
const SERIES = [
  { key: "brute_force_ms", color: "var(--brute)" },
  { key: "memoized_ms", color: "var(--memo)" },
  { key: "iterative_ms", color: "var(--iter)" },
  { key: "greedy_ms", color: "var(--greedy)" },
];

const instanceN = document.getElementById("instance-n");
const instanceRun = document.getElementById("instance-run");
const summary = document.getElementById("instance-summary");
const itemsBody = document.querySelector("#items-table tbody");
const algoBody = document.querySelector("#algo-table tbody");
const instanceHint = document.getElementById("instance-hint");

const expMaxN = document.getElementById("exp-maxn");
const expBrute = document.getElementById("exp-brute");
const expInstances = document.getElementById("exp-instances");
const expReps = document.getElementById("exp-reps");
const expRun = document.getElementById("exp-run");
const chart = document.getElementById("chart");
const expBody = document.querySelector("#exp-table tbody");
const expHint = document.getElementById("exp-hint");
const verify = document.getElementById("verify");

const initialInstance = JSON.parse(document.getElementById("instance-data").textContent);
const initialExperiment = JSON.parse(document.getElementById("experiment-data").textContent);

function formatMs(ms) {
  if (ms === null || ms === undefined) {
    return "—";
  }
  if (ms >= 1000) {
    return (ms / 1000).toFixed(2) + " s";
  }
  if (ms >= 1) {
    return ms.toFixed(2) + " ms";
  }
  return ms.toFixed(3) + " ms";
}

function formatNumber(value) {
  return Number(value).toLocaleString("pt-BR", {
    minimumFractionDigits: 0,
    maximumFractionDigits: 1,
  });
}

function clampInput(input, low, high) {
  let value = parseInt(input.value, 10);
  if (!Number.isInteger(value)) {
    value = low;
  }
  value = Math.max(low, Math.min(high, value));
  input.value = value;
  return value;
}

function renderInstance(data) {
  instanceN.value = data.item_count;
  const chosenCount = data.results.iterative.chosen.length;
  summary.innerHTML = `
    <div class="metric"><div class="metric-label">Capacidade</div><div class="metric-value">${data.capacity}</div></div>
    <div class="metric metric-strong"><div class="metric-label">Valor ótimo</div><div class="metric-value">${data.optimal_value}</div></div>
    <div class="metric"><div class="metric-label">Peso usado</div><div class="metric-value">${data.used_weight}/${data.capacity}</div></div>
    <div class="metric"><div class="metric-label">Itens na carga</div><div class="metric-value">${chosenCount}/${data.item_count}</div></div>`;

  itemsBody.innerHTML = data.items
    .map(
      (item) => `
      <tr class="${item.chosen ? "is-chosen" : ""}">
        <td>${item.index + 1}</td>
        <td>${item.weight}</td>
        <td>${item.value}</td>
        <td>${(item.value / item.weight).toFixed(2)}</td>
        <td>${item.chosen ? '<span class="tag-yes">sim</span>' : '<span class="tag-no">—</span>'}</td>
      </tr>`
    )
    .join("");

  algoBody.innerHTML =
    ALGO_ORDER.map((key) => {
      const result = data.results[key];
      const meta = ALGO_LABELS[key];
      return `
        <tr>
          <td><span class="algo-name"><span class="dot ${meta.dot}"></span>${meta.name}</span></td>
          <td>${result.value}</td>
          <td>${formatMs(result.ms)}</td>
        </tr>`;
    }).join("") +
    `<tr class="algo-greedy">
        <td><span class="algo-name"><span class="dot dot-greedy"></span>Guloso <span class="algo-note">não-ótimo</span></span></td>
        <td>${data.greedy.value}</td>
        <td>${formatMs(data.greedy.ms)}</td>
      </tr>`;

  const greedyNote =
    data.greedy_gap === 0
      ? `O guloso por valor chegou ao mesmo <strong>${data.greedy.value}</strong> nesta instância.`
      : `O guloso por valor obteve <strong>${data.greedy.value}</strong>, ${data.greedy_gap_percent.toFixed(1)}% abaixo do ótimo.`;
  instanceHint.innerHTML =
    (data.agree
      ? `<span class="badge badge-ok">exatos concordam</span> Valor ótimo <strong>${data.optimal_value}</strong>. `
      : `<span class="badge badge-warn">divergência</span> Os algoritmos exatos divergiram. `) + greedyNote;
}

function tickLabel(power) {
  const ms = Math.pow(10, power);
  if (ms >= 1000) {
    return ms / 1000 + " s";
  }
  if (ms >= 1) {
    return ms + " ms";
  }
  return ms.toFixed(Math.abs(power)) + " ms";
}

function buildChart(rows) {
  const width = 720;
  const height = 360;
  const padLeft = 60;
  const padRight = 18;
  const padTop = 16;
  const padBottom = 42;
  const plotWidth = width - padLeft - padRight;
  const plotHeight = height - padTop - padBottom;

  const allTimes = [];
  rows.forEach((row) =>
    SERIES.forEach((series) => {
      const time = row[series.key];
      if (time !== null && time > 0) {
        allTimes.push(time);
      }
    })
  );
  if (allTimes.length === 0) {
    return '<div class="chart-loading">sem dados</div>';
  }

  const floor = 0.001;
  const logLow = Math.floor(Math.log10(Math.max(floor, Math.min(...allTimes))));
  const rawHigh = Math.ceil(Math.log10(Math.max(...allTimes)));
  const logHigh = rawHigh === logLow ? logLow + 1 : rawHigh;

  const xAt = (index) =>
    rows.length === 1 ? padLeft + plotWidth / 2 : padLeft + (index / (rows.length - 1)) * plotWidth;
  const yAt = (time) => {
    const position = (Math.log10(Math.max(floor, time)) - logLow) / (logHigh - logLow);
    return padTop + plotHeight - position * plotHeight;
  };

  let svg = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Tempo médio por número de itens">`;
  svg += `<rect class="chart-frame" x="${padLeft}" y="${padTop}" width="${plotWidth}" height="${plotHeight}"></rect>`;

  for (let power = logLow; power <= logHigh; power += 1) {
    const y = yAt(Math.pow(10, power)).toFixed(1);
    svg += `<line class="chart-grid-line" x1="${padLeft}" y1="${y}" x2="${width - padRight}" y2="${y}"></line>`;
    svg += `<text class="chart-axis-text" x="${padLeft - 9}" y="${(Number(y) + 3).toFixed(1)}" text-anchor="end">${tickLabel(power)}</text>`;
  }

  const labelEvery = Math.max(1, Math.ceil(rows.length / 9));
  rows.forEach((row, index) => {
    if (index % labelEvery === 0 || index === rows.length - 1) {
      svg += `<text class="chart-axis-text" x="${xAt(index).toFixed(1)}" y="${height - padBottom + 18}" text-anchor="middle">${row.n}</text>`;
    }
  });
  svg += `<text class="chart-axis-text" x="${(padLeft + plotWidth / 2).toFixed(1)}" y="${height - 6}" text-anchor="middle">n (número de itens)</text>`;

  SERIES.forEach((series) => {
    const points = [];
    rows.forEach((row, index) => {
      const time = row[series.key];
      if (time !== null) {
        points.push([xAt(index), yAt(time)]);
      }
    });
    if (points.length === 0) {
      return;
    }
    const path = points.map((point) => `${point[0].toFixed(1)},${point[1].toFixed(1)}`).join(" ");
    svg += `<polyline class="chart-series" points="${path}" style="stroke:${series.color}"></polyline>`;
    points.forEach((point) => {
      svg += `<circle cx="${point[0].toFixed(1)}" cy="${point[1].toFixed(1)}" r="3" fill="${series.color}" stroke="#fff" stroke-width="1"></circle>`;
    });
  });

  svg += "</svg>";
  return svg;
}

function renderExperiment(data) {
  const rows = data.rows;

  expBody.innerHTML = rows
    .map(
      (row) => `
      <tr>
        <td>${row.n}</td>
        <td>${row.instances}</td>
        <td>${formatNumber(row.capacity)}</td>
        <td class="group-sep">${formatNumber(row.value)}</td>
        <td>${formatNumber(row.greedy_value)}</td>
        <td>${row.gap === 0 ? '<span class="tag-no">0</span>' : "&minus;" + formatNumber(row.gap)}</td>
        <td class="group-sep">${formatMs(row.brute_force_ms)}</td>
        <td>${formatMs(row.memoized_ms)}</td>
        <td>${formatMs(row.iterative_ms)}</td>
        <td>${formatMs(row.greedy_ms)}</td>
      </tr>`
    )
    .join("");

  chart.innerHTML = buildChart(rows);
  renderVerify(data.summary);

  const bruteRows = rows.filter((row) => row.brute_force_ms !== null);
  const maxN = rows[rows.length - 1].n;
  if (bruteRows.length === 0) {
    expHint.innerHTML = `Cada ponto do gráfico é a média de <strong>${data.summary.instances_per_size}</strong> entradas distintas por tamanho. Força bruta desativada. A programação dinâmica resolveu até n = <strong>${maxN}</strong>. O guloso por valor é O(n log n), mas não garante o ótimo.`;
    return;
  }
  const maxBruteN = bruteRows[bruteRows.length - 1].n;
  const combinations = Math.pow(2, maxBruteN).toLocaleString("pt-BR");
  expHint.innerHTML = `Cada ponto do gráfico é a média de <strong>${data.summary.instances_per_size}</strong> entradas distintas por tamanho. A força bruta testa todos os 2ⁿ subconjuntos, então só foi executada até n = <strong>${maxBruteN}</strong> (já são ${combinations} combinações por entrada). A programação dinâmica resolveu até n = <strong>${maxN}</strong>. O guloso por valor é O(n log n), rápido, mas nem sempre acha o ótimo.`;
}

function renderVerify(summary) {
  const exactOk = summary.exact_agree === summary.total;
  const dpOk = summary.dp_at_least_greedy === summary.total;
  verify.innerHTML = `
    <div class="verify-item">
      <span class="verify-flag ${exactOk ? "ok" : "bad"}">${exactOk ? "✓" : "!"}</span>
      <div class="verify-text">
        <strong>Algoritmos exatos concordam</strong>
        <span>mesmo valor ótimo em ${summary.exact_agree}/${summary.total} entradas (${summary.sizes} tamanhos, ${summary.instances_per_size} entradas/n)</span>
      </div>
    </div>
    <div class="verify-item">
      <span class="verify-flag ${dpOk ? "ok" : "bad"}">${dpOk ? "✓" : "!"}</span>
      <div class="verify-text">
        <strong>Ótimo &ge; guloso</strong>
        <span>vale em ${summary.dp_at_least_greedy}/${summary.total} entradas</span>
      </div>
    </div>
    <div class="verify-item verify-stat">
      <span class="verify-stat-num">+${summary.mean_improvement.toFixed(1)}%</span>
      <div class="verify-text">
        <strong>ganho médio do ótimo sobre o guloso</strong>
        <span>desvio padrão ${summary.stddev_improvement.toFixed(1)}% · guloso já ótimo em ${summary.greedy_optimal}/${summary.total}</span>
      </div>
    </div>`;
}

async function solveInstance() {
  const itemCount = clampInput(instanceN, 1, 22);
  const seed = Math.floor(Math.random() * 1000000000);
  instanceRun.disabled = true;
  try {
    const response = await fetch(`/api/solve?n=${itemCount}&seed=${seed}`);
    renderInstance(await response.json());
  } finally {
    instanceRun.disabled = false;
  }
}

async function runExperiment() {
  const maxN = clampInput(expMaxN, 8, 350);
  const bruteLimit = clampInput(expBrute, 0, 20);
  const instances = clampInput(expInstances, 10, 30);
  const repetitions = clampInput(expReps, 1, 3);
  expRun.disabled = true;
  expRun.textContent = "Calculando…";
  chart.innerHTML = '<div class="chart-loading">calculando…</div>';
  try {
    const response = await fetch(`/api/benchmark?max_size=${maxN}&brute_limit=${bruteLimit}&instances=${instances}&reps=${repetitions}&seed=7`);
    const data = await response.json();
    renderExperiment(data);
  } catch (error) {
    chart.innerHTML = '<div class="chart-loading">erro ao calcular o experimento</div>';
  } finally {
    expRun.disabled = false;
    expRun.textContent = "Rodar";
  }
}

renderInstance(initialInstance);
renderExperiment(initialExperiment);
instanceRun.addEventListener("click", solveInstance);
instanceN.addEventListener("change", solveInstance);
expRun.addEventListener("click", runExperiment);
