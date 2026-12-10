import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL, fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const runtimeTool = process.env.ARTIFACT_TOOL_PATH || "C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1208-852-0_26.1208.852.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";
const { Presentation, PresentationFile } = await import(pathToFileURL(runtimeTool).href);

const output = path.join(root, "S5CSPE04_ABL2_1SI24CS157_Satyakam_Vats.pptx");
const draftDir = path.join(root, "submission", "ppt_artifact_render");
const slides = [
  ["P09: Prefetch-aware LLC replacement", "S5CSPE04 ABL2 | Satyakam Vats | 1SI24CS157\n5-7 minute talk", "Introduce the identity and scope."],
  ["Why the LLC needs prefetch awareness", "Berti and Pythia can add useful lines\nInaccurate fills can evict demand-useful data\nQuestion: which low-state policy transfers across DPC4 collections?", "Explain why a prefetch line can be harmful."],
  ["Gap and research question", "PACMan is the conceptual ancestor\nNewer related work narrows the claim\nStudy the fixed DPC4 Berti+Pythia setup with storage-normalized comparison", "State the narrowed question honestly."],
  ["Method and trace split", "Manifest-only deterministic SHA-256 selection\n8 traces per collection: 5 training, 3 held-out\nNo result-driven trace choice or future knowledge", "Explain that selection is fixed before results."],
  ["Policies and provenance", "Baseline policy: read from actual JSON\nLRU, SRRIP, SHiP-PC, PACMan-M/H/HM\nPrefetch bit per LLC line; writebacks excluded from demand use", "Describe each policy in one sentence."],
  ["Configurations and baseline", "1C FullBW: 4800 MTPS\n1C LimitBW: 800 MTPS\nBerti at L1D and Pythia at L2 only after source verification", "Mention that JSON and commit facts are pending until verified."],
  ["Main result", "PENDING REAL RUNS in the current artifact\nAfter runs: IPC speedup, demand MPKI, prefetch fills and useless evictions\nGeomean plus seeded 10,000-resample 95% CI", "Do not claim a number until the CSV exists."],
  ["Analysis, cost and limits", "Storage table is generated from declared state bits\nTraining-only tuning and held-out reporting\nLimits: pilot scale, fork API, provenance and host resources", "Separate sampling uncertainty from model limitations."],
  ["Conclusion", "Reproducible modules and analysis pack are ready\nStudent must run, inspect, rewrite notes and tag the repository\nNegative or inconclusive evidence is acceptable; invented results are not", "Close with the student-only actions and honesty rule."]
];

function addText(slide, name, text, position, style) {
  const shape = slide.shapes.add({ name, geometry: "textbox", position, fill: "none", line: { style: "solid", fill: "none", width: 0 } });
  shape.text = text;
  shape.text.style = style;
  return shape;
}

const presentation = Presentation.create({ slideSize: { width: 1280, height: 720 } });
for (let i = 0; i < slides.length; i++) {
  const [title, body, note] = slides[i];
  const slide = presentation.slides.add();
  slide.background.fill = "#F8FAFC";
  addText(slide, "title", title, { left: 72, top: 52, width: 1136, height: 70 }, { fontSize: "28pt", bold: true, color: "#1F4E79" });
  addText(slide, "body", body, { left: 105, top: 200, width: 1080, height: 260 }, { fontSize: "22pt", color: "#111827" });
  addText(slide, "folio", `P09 | ${i + 1}/9`, { left: 1090, top: 670, width: 110, height: 22 }, { fontSize: "10pt", color: "#111827" });
  slide.speakerNotes.text = [note];
  slide.speakerNotes.setVisible(true);
}

await fs.mkdir(draftDir, { recursive: true });
for (let i = 0; i < presentation.slides.items.length; i++) {
  const blob = await presentation.export({ slide: presentation.slides.items[i], format: "png", scale: 1 });
  await fs.writeFile(path.join(draftDir, `slide-${i + 1}.png`), new Uint8Array(await blob.arrayBuffer()));
}
const pptx = await PresentationFile.exportPptx(presentation);
await pptx.save(output);
console.log(output);
