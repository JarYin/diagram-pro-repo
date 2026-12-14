"""Sample diagrams for the gallery page (one per type, 23 in total).

Mermaid sources use two conventions that the page expands at run time:
  * `:::cl` etc. are classes from theme.js (cl client, sv service, db data, dm DMZ/queue, fw security, gw neutral)
  * a line `%%G <subgraphId> <colorToken>` becomes a dashed border for that subgraph
Hand-written SVG is used only for iso, rack, event, threat and bpmn.
"""

TEXT = "#E6EDF7"
MUTED = "#8FA3C4"
BORDER = "#2A3A5C"
BG = "#0B1220"
FONT = 'font-family="system-ui, sans-serif"'


def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" {FONT}>'
            f'<defs>{defs}<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{MUTED}"/></marker></defs>{body}</svg>')


def text(x, y, s, size=12, fill=TEXT, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{s}</text>')


# ---------- iso ----------
def _slab(y, top, left, right, stroke):
    return (f'<polygon points="50,{y+50} 150,{y+100} 150,{y+112} 50,{y+62}" fill="{left}" stroke="{stroke}"/>'
            f'<polygon points="150,{y+100} 250,{y+50} 250,{y+62} 150,{y+112}" fill="{right}" stroke="{stroke}"/>'
            f'<polygon points="150,{y} 250,{y+50} 150,{y+100} 50,{y+50}" fill="{top}" stroke="{stroke}" stroke-width="1.5"/>')


def _cube(cx, cy, t, l, r):
    return (f'<polygon points="{cx-20},{cy} {cx},{cy+10} {cx},{cy+26} {cx-20},{cy+16}" fill="{l}"/>'
            f'<polygon points="{cx},{cy+10} {cx+20},{cy} {cx+20},{cy+16} {cx},{cy+26}" fill="{r}"/>'
            f'<polygon points="{cx},{cy-10} {cx+20},{cy} {cx},{cy+10} {cx-20},{cy}" fill="{t}"/>')


def iso():
    layers = [  # bottom first, so the upper slab is drawn last
        (260, "Data", "Postgres, Redis, S3", "#12403D", "#0C3331", "#092826", "#2DD4BF", ("#5CE6D4", "#20B0A0", "#178A7E")),
        (140, "Services", "API, Auth, Orders", "#2A2650", "#1F1C40", "#17153A", "#A78BFA", ("#C4B0FF", "#8A6FE0", "#6A52B5")),
        (20, "Frontend", "Web and mobile", "#17294A", "#10203F", "#0B1730", "#4C8DFF", ("#6FA3FF", "#3A70D6", "#2B58AB")),
    ]
    b = ""
    for y, name, desc, top, left, right, stroke, cube in layers:
        b += _slab(y, top, left, right, stroke)
        b += _cube(120, y + 50, *cube) + _cube(180, y + 50, *cube)
        b += f'<line x1="256" y1="{y+50}" x2="288" y2="{y+50}" stroke="{MUTED}" stroke-dasharray="3 3"/>'
        b += f'<circle cx="256" cy="{y+50}" r="2.5" fill="{stroke}"/>'
        b += text(296, y + 47, name, 13, TEXT, 600) + text(296, y + 63, desc, 11, MUTED)
    return svg(460, 388, b)


# ---------- rack ----------
def rack():
    devices = [  # (top U, height in U, label, callout, stroke)
        (12, 1, "PP-01", "Patch panel, 24 port", "#8FA3C4"),
        (11, 1, "SW-01", "Core switch", "#4C8DFF"),
        (10, 1, "FW-01", "Firewall", "#F87171"),
        (9, 2, "APP-01", "App server", "#A78BFA"),
        (7, 2, "DB-01", "Database server", "#2DD4BF"),
        (5, 2, "NAS-01", "Storage array", "#2DD4BF"),
        (3, 3, "UPS-01", "UPS, 3 kVA", "#FBBF24"),
    ]
    b = f'<rect x="56" y="16" width="208" height="304" rx="6" fill="#0E1729" stroke="{BORDER}" stroke-width="2"/>'
    for n in range(12, 0, -1):
        y = 24 + (12 - n) * 24
        b += text(46, y + 16, n, 10, MUTED, 400, "end")
        b += f'<line x1="60" y1="{y}" x2="260" y2="{y}" stroke="#16223B"/>'
    for top, u, label, callout, stroke in devices:
        y = 24 + (12 - top) * 24 + 2
        h = u * 24 - 4
        b += f'<rect x="64" y="{y}" width="192" height="{h}" rx="3" fill="#17223A" stroke="{stroke}" stroke-width="1.3"/>'
        b += text(74, y + h / 2 + 4, label, 12, TEXT, 600)
        b += f'<circle cx="240" cy="{y + 8}" r="2.5" fill="{stroke}"/><circle cx="230" cy="{y + 8}" r="2.5" fill="{stroke}" opacity=".5"/>'
        cy = y + h / 2
        b += f'<line x1="264" y1="{cy}" x2="292" y2="{cy}" stroke="{MUTED}" stroke-dasharray="3 3"/>'
        b += text(298, cy + 4, callout, 12, TEXT)
    return svg(460, 336, b)


# ---------- event storming ----------
def event():
    notes = [  # (kind, lines, fill)
        ("COMMAND", ["Place order"], "#4C8DFF"),
        ("AGGREGATE", ["Order"], "#A78BFA"),
        ("EVENT", ["Order placed"], "#FBBF24"),
        ("EXTERNAL", ["Payment", "gateway"], "#8FA3C4"),
        ("EVENT", ["Payment", "received"], "#FBBF24"),
        ("READ MODEL", ["Order", "status"], "#2DD4BF"),
    ]
    b = f'<line x1="16" y1="170" x2="704" y2="170" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#ah)"/>'
    b += text(704, 190, "time", 11, MUTED, 400, "end")
    for i, (kind, lines, fill) in enumerate(notes):
        x = 24 + i * 112
        b += f'<rect x="{x}" y="64" width="96" height="64" rx="4" fill="{fill}"/>'
        b += text(x + 8, 80, kind, 9, BG, 700)
        for j, ln in enumerate(lines):
            b += text(x + 8, 100 + j * 15, ln, 12, BG, 700)
        b += f'<line x1="{x+48}" y1="128" x2="{x+48}" y2="170" stroke="{MUTED}" stroke-dasharray="2 3"/>'
        b += f'<circle cx="{x+48}" cy="170" r="3.5" fill="{fill}"/>'
    legend = [("Command", "#4C8DFF"), ("Aggregate", "#A78BFA"), ("Event", "#FBBF24"), ("Read model", "#2DD4BF"), ("External", "#8FA3C4")]
    for i, (name, fill) in enumerate(legend):
        x = 24 + i * 120
        b += f'<rect x="{x}" y="208" width="12" height="12" rx="2" fill="{fill}"/>' + text(x + 18, 218, name, 11, MUTED)
    return svg(720, 236, b)


# ---------- threat model ----------
def threat():
    red = "#F87171"
    zones = [("Internet", 8, 8, 444, 336), ("DMZ", 24, 84, 412, 244), ("VPC", 40, 156, 380, 160), ("Internal", 56, 232, 348, 72)]
    b = ""
    for name, x, y, w, h in zones:
        b += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{red}" fill-opacity=".04" '
              f'stroke="{red}" stroke-width="1.3" stroke-dasharray="6 4"/>')
        b += text(x + 12, y + 16, name, 11, red, 600)
    nodes = [("User", 28, "#17294A", "#4C8DFF"), ("Web server", 108, "#3A2F12", "#FBBF24"),
             ("API", 180, "#2A2650", "#A78BFA"), ("Database", 256, "#12403D", "#2DD4BF")]
    for name, y, fill, stroke in nodes:
        b += f'<rect x="170" y="{y}" width="120" height="32" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        b += text(230, y + 20, name, 12, TEXT, 500, "middle")
    for y1, y2 in [(60, 108), (140, 180), (212, 256)]:
        b += f'<line x1="230" y1="{y1}" x2="230" y2="{y2}" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#ah)"/>'
    for y, letter in [(84, "S"), (156, "T"), (232, "I")]:
        b += f'<circle cx="230" cy="{y}" r="10" fill="{red}"/>' + text(230, y + 4, letter, 11, BG, 700, "middle")
    legend = ["S Spoofing", "T Tampering", "R Repudiation", "I Info disclosure", "D Denial of service", "E Elevation of privilege"]
    for i, s in enumerate(legend):
        x = 24 + (i % 3) * 140
        y = 366 + (i // 3) * 18
        b += f'<circle cx="{x+6}" cy="{y-4}" r="6" fill="{red}"/>' + text(x + 6, y - 1, s[0], 8, BG, 700, "middle") + text(x + 18, y, s[2:], 11, MUTED)
    return svg(460, 404, b)


# ---------- BPMN ----------
def bpmn():
    def task(x, y, w, label):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="48" rx="8" fill="#17294A" stroke="#4C8DFF" stroke-width="1.5"/>'
                + text(x + w / 2, y + 28, label, 12, TEXT, 500, "middle"))

    def arrow(d):
        return f'<path d="{d}" fill="none" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#ah)"/>'

    b = f'<circle cx="32" cy="80" r="14" fill="none" stroke="#2DD4BF" stroke-width="1.5"/>' + text(32, 112, "Start", 10, MUTED, 400, "middle")
    b += task(72, 56, 112, "Receive order")
    b += f'<polygon points="232,56 256,80 232,104 208,80" fill="#3A2F12" stroke="#FBBF24" stroke-width="1.5"/>'
    b += f'<path d="M224,72 L240,88 M240,72 L224,88" stroke="#FBBF24" stroke-width="2"/>' + text(232, 46, "In stock?", 10, MUTED, 400, "middle")
    b += task(296, 56, 112, "Ship order") + task(296, 126, 112, "Notify customer")
    b += f'<circle cx="456" cy="80" r="14" fill="none" stroke="#F87171" stroke-width="4"/>' + text(456, 56, "End", 10, MUTED, 400, "middle")
    b += arrow("M46,80 L72,80") + arrow("M184,80 L208,80") + arrow("M256,80 L296,80") + arrow("M408,80 L442,80")
    b += arrow("M232,104 L232,150 L296,150") + arrow("M408,150 L456,150 L456,94")
    b += text(270, 72, "yes", 10, MUTED, 400, "middle") + text(246, 142, "no", 10, MUTED, 400, "middle")
    return svg(500, 190, b)


GROUPS = [
    ("A", "Architecture"),
    ("B", "UML"),
    ("C", "Domain and process"),
    ("D", "Quantity and hierarchy"),
    ("E", "Security and network"),
]

# (group, code, title, tool, note, source)   tool: mermaid | svg
GALLERY = [
    ("A", "layered", "Layered architecture", "mermaid", "Tiers top to bottom, short arrows between tiers.", """flowchart TB
  subgraph T1[Client]
    web[Web app]:::cl
    mob[Mobile app]:::cl
  end
  subgraph T2[Gateway]
    gw[API gateway]:::gw
  end
  subgraph T3[Services]
    auth[Auth]:::sv
    ord[Orders]:::sv
    pay[Payments]:::sv
  end
  subgraph T4[Data]
    pg[(Postgres)]:::db
    rd[(Redis)]:::db
  end
  web --> gw
  mob --> gw
  gw --> auth
  gw --> ord
  gw --> pay
  auth --> rd
  ord --> pg
  pay --> pg
%%G T1 client
%%G T2 neutral
%%G T3 service
%%G T4 data"""),

    ("A", "block", "Block diagram", "mermaid", "Columns: ingress, services inside a VPC, third parties.", """flowchart LR
  subgraph IN[Ingress]
    cdn[CDN]:::gw
    lb[Load balancer]:::gw
  end
  subgraph VPC[VPC]
    api[API]:::sv
    wk[Worker]:::sv
    db[(Database)]:::db
  end
  subgraph EXT[Third party]
    mail[Email provider]:::gw
    pay[Payment provider]:::gw
  end
  cdn --> lb --> api
  api --> db
  api --> wk
  wk --> mail
  api --> pay
%%G IN neutral
%%G VPC service
%%G EXT neutral"""),

    ("A", "cloud", "Cloud architecture", "mermaid", "Region > VPC > subnets. The internet stays outside the border.", """flowchart LR
  user[Users]:::cl
  subgraph REG[Region]
    subgraph VPC[VPC]
      subgraph PUB[Public subnet]
        alb[Load balancer]:::gw
      end
      subgraph PRIV[Private subnet]
        app[App servers]:::sv
        rds[(Managed DB)]:::db
      end
    end
  end
  user --> alb --> app --> rds
%%G REG neutral
%%G VPC client
%%G PUB warn
%%G PRIV data"""),

    ("A", "flow", "Data flow", "mermaid", "Sources, ingestion, queue (a pill), processing, storage, serving.", """flowchart LR
  s1[App events]:::cl --> ing[Ingestion]:::sv
  s2[Logs]:::cl --> ing
  ing --> q([Queue]):::dm
  q --> proc[Processing]:::sv
  proc --> st[(Storage)]:::db
  st --> srv[Serving API]:::cl"""),

    ("A", "seq", "Sequence diagram", "mermaid", "At most 6 participants and 12 numbered messages.", """sequenceDiagram
  autonumber
  participant U as User
  participant A as API
  participant S as Auth
  participant D as Database
  U->>A: POST /login
  A->>S: verify credentials
  S->>D: find user
  D-->>S: user row
  S-->>A: token
  A-->>U: 200 and token"""),

    ("A", "c4", "C4 container view", "mermaid", "One C4 level per image: person on top, external systems grey.", """flowchart TB
  p[Customer<br/>person]:::cl
  subgraph SYS[Online shop]
    web[Web app]:::sv
    api[API]:::sv
    db[(Database)]:::db
  end
  pay[Payment provider<br/>external]:::gw
  mail[Email service<br/>external]:::gw
  p --> web --> api --> db
  api --> pay
  api --> mail
%%G SYS service"""),

    ("A", "mesh", "Service mesh", "mermaid", "Services as hexagons inside one namespace.", """flowchart LR
  ing[Ingress]:::gw
  subgraph NS[Namespace shop]
    a{{svc-a}}:::sv
    b{{svc-b}}:::sv
    c{{svc-c}}:::sv
    d{{svc-d}}:::sv
  end
  ing --> a
  a --> b
  a --> c
  b --> d
  c --> d
%%G NS service"""),

    ("A", "sketch", "Whiteboard sketch", "mermaid", "Mermaid hand-drawn look, edges straightened to right angles (D2 --sketch if D2 is installed). At most 8 nodes, no back-edges.", """---
config:
  look: handDrawn
---
flowchart LR
  idea([Idea]):::cl --> plan[Plan]:::sv --> build[Build]:::sv --> test{Works?}:::dm
  test -->|yes| ship([Ship]):::db
  test -->|no| fix[Fix]:::fw"""),

    ("A", "iso", "Isometric layers", "svg", "Hand-written SVG: three isometric slabs, cubes on each, callouts on the right.", iso()),

    ("B", "class", "Class diagram", "mermaid", "Relationships with multiplicity.", """classDiagram
  class Customer {
    +UUID id
    +String name
    +String email
  }
  class Order {
    +UUID id
    +Decimal total
    +place()
  }
  class OrderItem {
    +String sku
    +int qty
  }
  Customer "1" --> "*" Order : places
  Order "1" *-- "*" OrderItem : contains"""),

    ("B", "er", "Entity relationship", "mermaid", "Crow's foot notation, PK and FK marked. Keep it a chain so every line is straight.", """erDiagram
  CUSTOMER ||--o{ ORDER : places
  ORDER ||--|{ ORDER_ITEM : contains
  ORDER_ITEM }o--|| PRODUCT : "ordered as"
  CUSTOMER {
    uuid id PK
    string name
  }
  ORDER {
    uuid id PK
    uuid customer_id FK
    date placed_at
  }
  ORDER_ITEM {
    uuid order_id FK
    uuid product_id FK
    int qty
  }
  PRODUCT {
    uuid id PK
    string title
  }"""),

    ("B", "deploy", "Deployment", "mermaid", "One box per server, protocol on every edge.", """flowchart LR
  subgraph N1[Web server]
    nginx[Nginx]:::gw
    ui[Frontend files]:::cl
  end
  subgraph N2[App server]
    api[API service]:::sv
    job[Job runner]:::sv
  end
  subgraph N3[DB server]
    pg[(PostgreSQL)]:::db
  end
  nginx --> ui
  nginx -->|HTTP| api
  api -->|SQL| pg
  job -->|SQL| pg
%%G N1 client
%%G N2 service
%%G N3 data"""),

    ("B", "state", "State machine", "mermaid", "Start and end markers, events on transitions.", """stateDiagram-v2
  [*] --> Draft
  Draft --> Submitted: submit
  Submitted --> Approved: approve
  Submitted --> Rejected: reject
  Rejected --> Draft: revise
  Approved --> [*]"""),

    ("B", "activity", "Activity diagram", "mermaid", "Decision diamond, fork and join bars.", """flowchart TD
  classDef bar fill:#E6EDF7,stroke:#E6EDF7,color:#E6EDF7
  s((Start)):::cl --> a[Receive order]:::sv --> d{In stock?}:::dm
  d -->|yes| fk[" "]:::bar
  fk --> p1[Charge card]:::sv
  fk --> p2[Reserve items]:::sv
  p1 --> jn[" "]:::bar
  p2 --> jn
  jn --> e[Ship order]:::sv --> fin(((End))):::cl
  d -->|no| bo[Back-order]:::dm --> fin"""),

    ("C", "swim", "Swimlane", "mermaid", "One lane per role, steps flow left to right.", """flowchart LR
  subgraph L1[Customer]
    a[Place order]:::cl
  end
  subgraph L2[Sales]
    b[Confirm order]:::sv
  end
  subgraph L3[Warehouse]
    c[Pick and pack]:::dm
    d[Ship]:::dm
  end
  a --> b --> c --> d
%%G L1 client
%%G L2 service
%%G L3 warn"""),

    ("C", "bpmn", "BPMN process", "svg", "Hand-written SVG: start, task, exclusive gateway, end.", bpmn()),
    ("C", "event", "Event storming", "svg", "Hand-written SVG: sticky notes on a time line, colour by kind.", event()),

    ("D", "sankey", "Sankey", "mermaid", "Widths follow the values. Totals in equal totals out.", """sankey-beta

Visitors,Signed up,400
Visitors,Left,600
Signed up,Paid,150
Signed up,Free plan,250"""),

    ("D", "tree", "Hierarchy tree", "mermaid", "Siblings on one level.", """flowchart TD
  ceo[CEO]:::sv
  ceo --> cto[CTO]:::sv
  ceo --> cfo[CFO]:::sv
  ceo --> coo[COO]:::sv
  cto --> e1[Platform]:::cl
  cto --> e2[Product]:::cl
  cfo --> f1[Finance]:::db
  coo --> o1[Operations]:::dm
  coo --> o2[Support]:::dm"""),

    ("D", "volume", "Traffic volume", "mermaid", "Sankey with a rate on every link (here MB/s).", """sankey-beta

Clients,Gateway,800
Gateway,API,600
Gateway,CDN cache,200
API,Database,400
API,Queue,200"""),

    ("E", "zone", "Network zones", "mermaid", "Firewalls between zones. This card has both animation modes.", """flowchart LR
  subgraph NET[Internet]
    U[Users]:::gw
  end
  FW1{{Firewall 1}}:::fw
  subgraph DMZ[DMZ]
    W[Web]:::dm
    M[Mail]:::dm
  end
  FW2{{Firewall 2}}:::fw
  subgraph LAN[Internal LAN]
    A[App]:::sv
    I[IDS / IPS]:::fw
  end
  U --> FW1
  FW1 --> W
  FW1 --> M
  W --> FW2
  FW2 --> A
  A --> I
%%G NET muted
%%G DMZ warn
%%G LAN data"""),

    ("E", "threat", "Threat model", "svg", "Hand-written SVG: nested trust boundaries, STRIDE badges on flows that cross one.", threat()),
    ("E", "rack", "Server rack", "svg", "Hand-written SVG: 12U cabinet, devices fill their slots.", rack()),
]

assert len(GALLERY) == 23, len(GALLERY)
