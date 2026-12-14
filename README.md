# diagram-pro

A command-style skill for Claude that builds consistent, professional system diagrams.
Instead of letting the model place shapes by hand (which gets messy and costs many tokens),
it writes short [Mermaid](https://mermaid.js.org/) code with a fixed theme and lets the layout engine ([ELK](https://github.com/mermaid-js/mermaid/tree/develop/packages/mermaid-layout-elk), orthogonal edges) do the placement.

- 23 diagram types: layered, block, cloud, flow, sequence, C4, mesh, sketch, isometric, class, ER, deployment, state, activity, swimlane, BPMN, event storming, sankey, tree, volume, network zone, threat model, rack.
- One fixed dark theme: one colour per role (client, service, data, queue/DMZ, security).
- Optional animation for flowcharts: **flow** (dashed edges and a travelling packet) and **step** (build the system one step at a time, with captions).
- Runs only when you call it (`/diagram ...`), so it does not use context on unrelated chats.

> Status: all 23 types render in the gallery page (`examples/index.html`) in Chromium, checked by eye. Only `zone` has been tested with the animation modes, and nothing has been tested in other browsers. Issues and pull requests are welcome.

## Repository layout

```
diagram-pro/
├── README.md
├── LICENSE
├── skills/
│   └── diagram-pro/              <- this folder is the skill
│       ├── SKILL.md              <- instructions (loaded when the skill runs)
│       ├── references/
│       │   └── types.md          <- type table: code -> tool and layout rules
│       └── assets/
│           ├── theme.js          <- Mermaid config, ELK loader, classDef colours
│           └── animate.js        <- flow / step animation
├── examples/
│   └── index.html                <- gallery of all 23 types (generated)
└── scripts/
    ├── build-example.py          <- rebuilds examples/index.html
    └── gallery_data.py           <- the 23 sample diagrams
```

Only `skills/diagram-pro/` is needed to use the skill. The rest is documentation and a demo.

## Install

**Claude Code**

```bash
git clone https://github.com/<you>/diagram-pro.git
# personal (all projects)
cp -r diagram-pro/skills/diagram-pro ~/.claude/skills/
# or per project
cp -r diagram-pro/skills/diagram-pro <your-project>/.claude/skills/
```

To stop Claude from invoking it on its own, add `disable-model-invocation: true` to the frontmatter of `SKILL.md`
(a Claude Code option; check that your version supports it). The `description` already says "use only when the user types /diagram".

**Claude.ai**: zip the `diagram-pro` folder (with `SKILL.md` at the top level of the folder) and upload it as a custom skill
in your Claude settings. Menu names change, so check Anthropic's current docs for custom skills.

## Usage

```
/diagram list
/diagram zone "company network with DMZ"
/diagram seq "login flow with OAuth"
/diagram cloud "web app on AWS" --animate step
/diagram flow "ETL pipeline" --animate flow --format html
```

| Option | Meaning |
|---|---|
| `--animate flow` | edges flow, a packet loops over every connection |
| `--animate step` | system appears one step at a time (previous, next, auto, reset) |
| `--format widget` | show in the chat (when supported) |
| `--format html` | one self-contained HTML file |
| `--format mermaid` | source only, for editing |

Animation works only for Mermaid flowchart-based types.

## Try the gallery

Open `examples/index.html` in a browser (double-click works). It shows all 23 diagram types, grouped, with one card each (click a title to enlarge). The `zone` card has the flow and step-by-step animation. It is a single self-contained page: the theme and animation code are inlined,
and only Mermaid and ELK are loaded from a CDN, so internet access is required. If Mermaid cannot be loaded, the page shows an error message.

`examples/index.html` is generated. After editing files in `skills/diagram-pro/assets/` or `scripts/gallery_data.py`, rebuild it with:

```bash
python3 scripts/build-example.py
```

## Requirements and limits

- Rendering needs Mermaid 11 (loaded from a CDN in the examples) in a browser or widget.
- Icons and 3D-style diagrams are limited. `iso`, `rack`, `event`, `threat` and `bpmn` fall back to hand-written SVG.
- If you add icons, check each icon set's licence and trademark terms (for example Tabler Icons, Simple Icons, cloud vendors' official sets).
- Animation matches edges to nodes by geometry and assumes edges are listed in the order you wrote them.

## License

MIT, see `LICENSE`. Replace `<your name>` in the licence file with your own name.

---

## สรุปภาษาไทย

สกิลสำหรับ Claude ที่สร้าง diagram ให้ดูเป็นมืออาชีพและหน้าตาคงที่ โดยเขียนโค้ด Mermaid สั้นๆ แล้วให้เครื่องมือจัดเลย์เอาต์ให้ แทนการวางพิกัดเอง ประหยัดโทเค็นและไม่เละ

- มี 23 ชนิด ใช้ธีมสีเดียวกันทุกภาพ และมีแอนิเมชันสองแบบ คือเส้นไหล (`flow`) กับโชว์ทีละขั้น (`step`)
- ทำงานเฉพาะเมื่อพิมพ์ `/diagram` เช่น `/diagram zone "เครือข่ายบริษัท" --animate step`
- ติดตั้งโดยคัดลอกโฟลเดอร์ `skills/diagram-pro` ไปไว้ที่ `~/.claude/skills/` (Claude Code) หรือซิปโฟลเดอร์แล้วอัปโหลดเป็นสกิลใน Claude.ai
- เส้นเป็นมุมฉากด้วย ELK (ไม่ใช้ `curve: 'step'` เพราะทำให้หัวลูกศรชี้ไปด้านข้าง) ถ้าโหลด ELK ไม่ได้จะถอยไปใช้เส้นตรงธรรมดา
- เปิด `examples/index.html` เพื่อดูตัวอย่างครบทั้ง 23 แบบ (ดูผ่านเบราว์เซอร์ Chromium แล้ว) แอนิเมชันทดสอบจริงเฉพาะชนิด `zone`
