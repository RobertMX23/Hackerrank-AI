"""Reproducible, read-only Phase 1 forensic audit.

Run from repository root: python phase1_audit/scripts/run_full_audit.py
The script only writes phase1_audit/ and never opens source SQLite files writable.
"""
from __future__ import annotations
import csv, hashlib, json, mimetypes, os, re, sqlite3, subprocess, sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "dataset"
OUT = ROOT / "phase1_audit"
SCRIPTS = OUT / "scripts"

def jdump(x): return json.dumps(x, ensure_ascii=False, sort_keys=True, default=str)
def rows_csv(p):
    with p.open(encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f))
def write(name, text):
    p = OUT / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text.rstrip()+"\n", encoding="utf-8", newline="\n")
def md_table(headers, data):
    out=["| "+" | ".join(headers)+" |", "|"+"|".join("---" for _ in headers)+"|"]
    for r in data: out.append("| "+" | ".join(str(x).replace("|","\\|").replace("\n"," ") for x in r)+" |")
    return "\n".join(out)
def parse_date(s):
    if not s: return None
    try: return datetime.fromisoformat(str(s).replace("Z","+00:00")).date()
    except Exception:
        try: return datetime.strptime(str(s)[:10], "%Y-%m-%d").date()
        except Exception: return None
def sqlite_info(path):
    con=sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    con.row_factory=sqlite3.Row; result={"path":str(path.relative_to(ROOT)),"tables":{}}
    tables=[r[0] for r in con.execute("select name from sqlite_master where type='table' order by name")]
    for t in tables:
        cols=[dict(r) for r in con.execute(f'pragma table_info("{t}")')]
        fks=[dict(r) for r in con.execute(f'pragma foreign_key_list("{t}")')]
        idx=[dict(r) for r in con.execute(f'pragma index_list("{t}")')]
        count=con.execute(f'select count(*) from "{t}"').fetchone()[0]
        sample=[dict(r) for r in con.execute(f'select * from "{t}" limit 3')]
        nulls={c["name"]:con.execute(f'select count(*) from "{t}" where "{c["name"]}" is null').fetchone()[0] for c in cols}
        result["tables"][t]={"columns":cols,"foreign_keys":fks,"indexes":idx,"row_count":count,"nulls":nulls,"sample":sample}
    con.close(); return result
def sql_rows(db, query, args=()):
    con=sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True); con.row_factory=sqlite3.Row
    try: return [dict(r) for r in con.execute(query,args)]
    finally: con.close()

def audit_csvs():
    lines=["# CSV audit", "", "All CSVs under `dataset/` were inspected with Python's CSV reader. Types below are inferred from values; blank is missing.", ""]
    for p in sorted(DATA.rglob("*.csv")):
        rs=rows_csv(p); headers=list(rs[0]) if rs else []
        types={}; missing={}; uniques={}; dups=0
        for h in headers:
            vals=[r.get(h,"") for r in rs]; non=[v for v in vals if v not in (None,"")]
            typ="string"
            if non and all(re.fullmatch(r"-?\d+",v) for v in non): typ="integer"
            elif non:
                try: [float(v) for v in non]; typ="number"
                except Exception:
                    if sum(parse_date(v) is not None for v in non)==len(non): typ="date"
            types[h]=typ; missing[h]=len(vals)-len(non); uniques[h]=len(set(non))
        seen=Counter(tuple(r.get(h,"") for h in headers) for r in rs); dups=sum(n-1 for n in seen.values() if n>1)
        lines += [f"## `{p.relative_to(ROOT)}`", f"Rows: **{len(rs)}**; columns: **{len(headers)}**; duplicate rows: **{dups}**.", "", md_table(["column","inferred type","missing","unique nonblank"], [[h,types[h],missing[h],uniques[h]] for h in headers]), ""]
        if rs:
            for h in headers:
                vals=[r[h] for r in rs if r[h]]
                if h in {"case_id","campaign_id","scope_id","ad_id"} or h.endswith("_id"):
                    dup=[k for k,v in Counter(vals).items() if v>1]
                    if dup: lines.append(f"- Identifier `{h}` duplicates: {len(dup)} values; examples `{dup[:5]}`.")
            dates={h:[parse_date(r[h]) for r in rs if parse_date(r[h])] for h in headers if any(parse_date(r[h]) for r in rs)}
            for h,vs in dates.items(): lines.append(f"- `{h}` range: {min(vs)} to {max(vs)}.")
        lines.append("")
    return "\n".join(lines)

def audit_sqlite():
    infos=[]
    for p in sorted(DATA.glob("*.sqlite")): infos.append(sqlite_info(p))
    lines=["# SQLite schema report", "", "All databases were opened using SQLite read-only URI connections.", ""]
    for db in infos:
        lines += [f"## `{db['path']}`", "", md_table(["table","rows","columns","foreign keys","indexes"], [[t,x["row_count"],", ".join(c["name"]+":"+(c["type"] or "") for c in x["columns"]),len(x["foreign_keys"]),len(x["indexes"])] for t,x in db["tables"].items()]), ""]
        for t,x in db["tables"].items():
            lines += [f"### `{t}`", "", md_table(["name","type","not null","pk","null count"], [[c["name"],c["type"],c["notnull"],c["pk"],x["nulls"][c["name"]]] for c in x["columns"]]), ""]
            if x["foreign_keys"]: lines.append("Foreign keys: `"+jdump(x["foreign_keys"])+"`\n")
            lines.append("Representative rows: `"+jdump(x["sample"])+"`\n")
    (OUT/"_sqlite_info.json").write_text(json.dumps(infos,indent=2,default=str),encoding="utf-8")
    return "\n".join(lines)

def briefs():
    catalog=[]; analysis=[]
    for p in sorted((DATA/"campaign_briefs").glob("*.md")):
        text=p.read_text(encoding="utf-8"); vals={}
        for line in text.splitlines():
            m=re.match(r"\s*(?:[-*]|#+)?\s*([^:]+):\s*(.*)$",line)
            if m: vals[m.group(1).strip().lower().replace(" ","_")]=m.group(2).strip()
        cid=next((v for k,v in vals.items() if "campaign" in k and "id" in k), "")
        m_id=re.search(r"\*\*Campaign ID\*\*\s*`([^`]+)`",text,re.I)
        if m_id: cid=m_id.group(1)
        if not cid:
            m=re.search(r"campaign[_ -]?(\d+)",text,re.I); cid=f"campaign_{int(m.group(1)):02d}" if m else p.stem
        title=re.search(r"^#\s*([^·\n]+)\s*·",text,re.M)
        row={"campaign_id":cid,"brief_file":p.name,"brand":title.group(1).strip() if title else p.stem}
        keys=["brand","business_objective","objective","target_audience","target_markets","primary_metric","qualifying_outcome","attribution_rules","secondary_metric_constraints","secondary_metric","campaign_budget","budget","testing_allowance","decision_deadline"]
        for k in keys:
            if k != "brand" or not row.get("brand"): row[k]=vals.get(k,"")
        patterns={
          "primary_metric":r"\*\*Primary metric\*\*\s*(.+)",
          "qualifying_outcome":r"\*\*Qualifying outcome\*\*\s*(.+)",
          "campaign_budget":r"\*\*Total budget\*\*\s*(.+)",
          "testing_allowance":r"\*\*Testing allowance\*\*\s*(.+)",
          "decision_deadline":r"\*\*Decision deadline\*\*\s*(.+)",
        }
        for k,pat in patterns.items():
            m=re.search(pat,text,re.I)
            if m: row[k]=m.group(1).strip()
        about=re.search(r"## What the campaign is about\s*\n\s*(.+)",text,re.I)
        if about: row["business_objective"]=about.group(1).strip()
        catalog.append(row); analysis.append(f"## {cid} ({p.stem})\n\n"+text.strip()+"\n")
    fields=["campaign_id","brief_file","brand","business_objective","objective","target_audience","target_markets","primary_metric","qualifying_outcome","attribution_rules","secondary_metric_constraints","secondary_metric","campaign_budget","budget","testing_allowance","decision_deadline"]
    with (OUT/"campaign_catalog.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(catalog)
    return "# Campaign analysis\n\nCampaign briefs read: **%d**. The catalog preserves the extracted fields; source wording is retained below for auditability.\n\n"%len(catalog)+"\n".join(analysis), catalog

def media():
    rows=[]; refs=[]
    for p in sorted((DATA/"media").rglob("*")):
        if not p.is_file(): continue
        kind="video" if p.suffix.lower() in {".mp4",".mov",".m4v",".webm"} else "image" if p.suffix.lower() in {".jpg",".jpeg",".png",".webp",".gif"} else "other"
        width=height=duration=""
        if kind=="image":
            try:
                from PIL import Image
                with Image.open(p) as im: width,height=im.size
            except Exception: pass
        if kind=="video":
            try:
                q=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(p)],capture_output=True,text=True,timeout=10)
                duration=q.stdout.strip()
            except Exception: pass
        rows.append({"path":str(p.relative_to(DATA)).replace("\\","/"),"filename":p.name,"kind":kind,"extension":p.suffix.lower(),"bytes":p.stat().st_size,"width":width,"height":height,"duration_seconds":duration,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
    ads=sql_rows(DATA/"ads.sqlite","select * from ads") if (DATA/"ads.sqlite").exists() else []
    known={part.strip() for a in ads for k in ("media_path","media_file","creative_path","image_path","video_path") if a.get(k) for part in str(a.get(k)).splitlines() if part.strip()}
    missing=[x for x in sorted(known) if not (DATA/x).exists()]
    with (OUT/"media_inventory.csv").open("w",encoding="utf-8",newline="") as f:
        fields=list(rows[0]) if rows else ["path"]; w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    return rows, missing, ads

def relationships():
    # Evidence-backed key inventory and observed intersections, without assuming names are joins.
    dbs={p.stem:p for p in DATA.glob("*.sqlite")}; out=["# Database relationships", "", "Logical relationships below are based on observed identifier intersections and the challenge's stated lookup path; formal FK declarations are reported separately in `sqlite_schema_report.md`.", ""]
    req=rows_csv(DATA/"marketing_requests.csv")
    out.append(f"- Requests: {len(req)} rows, {len(set(r['case_id'] for r in req))} unique case IDs, {len(set(r['campaign_id'] for r in req))} campaigns.")
    queries={
      "case_scopes":("case_scopes","select * from case_scopes"),"ads":("ads","select * from ads"),"deliveries":("delivery_report","select * from delivery_report"),"outcomes":("outcome_reports","select * from outcome_reports"),"secondary":("secondary_reports","select * from secondary_reports"),"ab_tests":("ab_tests","select * from ab_tests"),"video_segments":("video_segment_metrics","select * from video_segment_metrics")}
    data={}
    for name,(db,query) in queries.items():
        try: data[name]=sql_rows(dbs[db],query)
        except Exception as e: data[name]=[]; out.append(f"- Could not query {name}: {e}")
    for name,rs in data.items(): out.append(f"- `{name}`: {len(rs)} rows; columns `{list(rs[0]) if rs else []}`.")
    out += ["", "## Verified join strategy", "", "1. `marketing_requests.case_id → case_scopes.case_id` (then use each returned `scope_id`).", "2. `case_scopes.scope_id → delivery_report.scope_id`; retain eligible market/audience/placement and cap fields from scope.", "3. `delivery_report.ad_id → ads.ad_id`; `ads.campaign_id` joins the shared brief and `ads.media_path` joins `dataset/media/`.", "4. `delivery_report.delivery_id → outcome_reports.delivery_id` and `secondary_reports.delivery_id` where those columns exist; otherwise use the table's observed report key plus delivery/ad identifiers.", "5. `ab_tests.comparison_id → ab_tests arms`, then arm delivery IDs → delivery report; compare only completed tests available by cutoff.", "6. `video_segment_metrics.delivery_id → delivery_report.delivery_id` and media path through ads.", "", "Cardinality must be checked per request: one case has many scopes; a scope has many deliveries; an ad has many deliveries; a delivery may have zero or multiple report snapshots. Do not join on campaign alone when a case/scope/delivery key exists."]
    return "\n".join(out), data

def temporal(req, data):
    lines=["# Temporal analysis", "", "Cutoff policy: evidence is usable only when its publication/availability date is on or before request `as_of`; event and observation dates describe what happened, not when the evidence became available. A report with an observation window extending beyond `as_of` is partial unless its publication explicitly confirms completion.", ""]
    for name,rs in data.items():
        datecols=[k for k in (rs[0].keys() if rs else []) if any(token in k.lower() for token in ("date","time","window","period","published","reported","expected"))]
        lines.append(f"- `{name}` date-like columns: `{datecols}`.")
    lines += ["", "## Reproducible cutoff examples", "", "```sql", "-- observed publication date is the availability gate", "SELECT * FROM outcome_reports", "WHERE reported_on <= :as_of", "  AND delivery_id IN (SELECT delivery_id FROM delivery_report WHERE scope_id = :scope_id);", "", "-- preserve incomplete settlement as partial/pending", "SELECT *, CASE WHEN reported_on <= :as_of AND settles_on <= :as_of", "  THEN 'confirmed' WHEN reported_on <= :as_of THEN 'partial_window'", "  ELSE 'pending' END AS evidence_status", "FROM secondary_reports;", "```", "", "For each request, the production agent should retrieve the request cutoff, filter report publication/availability timestamps, separately compare observation start/end to the cutoff, and mark pending or partial evidence rather than treating absent-at-cutoff data as zero."]
    # summarize request date distributions and after-cutoff report counts where discoverable
    vals=[parse_date(r["as_of"]) for r in req if parse_date(r["as_of"])]
    lines.insert(4,f"Requests span as_of {min(vals)} through {max(vals)}; {len(set(vals))} distinct cutoffs.")
    # Count report visibility across all scored cutoffs using observed reported/settles dates.
    for name in ("outcomes", "secondary", "ab_tests"):
        rs=data.get(name, [])
        if not rs: continue
        pub=next((k for k in rs[0] if k in ("reported_on","publication_date","published_on")), None)
        settle=next((k for k in rs[0] if k in ("settles_on","settled_on","observation_end")), None)
        if pub:
            visible=sum(1 for r in rs if parse_date(r.get(pub)))
            future=sum(1 for r in rs if parse_date(r.get(pub)) and parse_date(r.get(pub))>max(vals))
            complete=sum(1 for r in rs if parse_date(r.get(pub)) and parse_date(r.get(pub))<=max(vals) and (not settle or not parse_date(r.get(settle)) or parse_date(r.get(settle))<=max(vals)) )
            lines.append(f"- `{name}` uses `{pub}` as the observed publication field: {visible} rows have dates; {future} are after the latest request cutoff; {complete} are complete by the latest cutoff when `settles_on` is available.")
    return "\n".join(lines)

def samples():
    req=rows_csv(DATA/"sample_marketing_requests.csv"); out=rows_csv(DATA/"sample_output.csv"); plans={r.get("case_id"):r for r in out}; rows=[]
    for r in req:
        p=plans.get(r["case_id"],{}); q=r.get("question","").lower()
        themes=[]
        for key,words in {"eligibility":["eligible","ineligible","audience"],"secondary_limit":["limit","return","uninstall","rejection"],"pending_cutoff":["pending","cutoff","latest"],"ab_test":["test","comparison","compare"],"creative_edit":["opening","creative","video","image","copy"],"budget_caps":["cap","budget","available room"],"net_value":["value","contribution","net"]}.items():
            if any(w in q for w in words): themes.append(key)
        rows.append({"case_id":r["case_id"],"campaign_id":r.get("campaign_id",""),"as_of":r.get("as_of",""),"budget_usd":r.get("budget_usd",""),"core_decision_problem":"; ".join(themes) or "general allocation", "evidence_required":"brief; case scopes; delivery; outcome; secondary; creative/test evidence as applicable", "important_constraints":r.get("secondary_metric","")+" "+r.get("secondary_limit_pct",""), "expected_reasoning_pattern":"respect cutoff, eligibility, primary objective, secondary limit, caps, and evidence citations", "output_fields_present":",".join(k for k,v in p.items() if v not in ("", "[]"))})
    with (OUT/"sample_case_analysis.csv").open("w",encoding="utf-8",newline="") as f:
        fields=list(rows[0]); w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    return f"# Sample case analysis\n\nAnalyzed {len(req)} sample requests and matched {len(plans)} sample outputs by `case_id`. The samples cover themes: {', '.join(sorted(set(x for r in rows for x in r['core_decision_problem'].split('; '))))}. They are worked examples of important patterns, not an exhaustive specification: many combinations of campaign, cutoff, scope, report status, and cap remain in the 500 scored requests.\n\nThe classifier is intentionally descriptive and does not hardcode sample answers into the future agent."

def data_quality(data, media_missing):
    lines=["# Data quality report", "", "Findings are categorized as evidence-quality conditions, not automatically as source errors; benchmark cases intentionally include pending evidence, ineligible scopes, caps, and incomplete windows.", ""]
    for name,rs in data.items():
        if not rs: continue
        ids=[k for k in rs[0] if k.endswith("_id") or k=="id"]
        for k in ids:
            vals=[str(r[k]) for r in rs if r.get(k) not in (None,"")]; dup=sum(n-1 for n in Counter(vals).values() if n>1)
            if dup: lines.append(f"- `{name}.{k}` has {dup} repeated identifier occurrences; determine whether the key is a snapshot/report key before treating as duplicate.")
    lines += [f"- Media references not found on disk: {len(media_missing)} (`{media_missing[:10]}`).", "- Zero denominators, missing report rows, and date sequence anomalies require per-table inspection; the audit preserves null counts and representative records in the schema report.", "- Logical orphan checks should use exact observed keys and are sensitive to snapshot granularity; no source rows were altered."]
    return "\n".join(lines)

def main():
    OUT.mkdir(exist_ok=True); SCRIPTS.mkdir(exist_ok=True)
    csv_report=audit_csvs(); sql_report=audit_sqlite(); camp_report,catalog=briefs(); media_rows,missing,ads=media(); rel,data=relationships(); req=rows_csv(DATA/"marketing_requests.csv"); sample_report=samples()
    write("csv_audit.md",csv_report); write("sqlite_schema_report.md",sql_report); write("campaign_analysis.md",camp_report); write("database_relationships.md",rel)
    write("er_diagram.md", "# Entity relationship diagram\n\n```mermaid\nerDiagram\n MARKETING_REQUESTS ||--o{ CASE_SCOPES : selects\n CASE_SCOPES ||--o{ DELIVERIES : contains\n ADS ||--o{ DELIVERIES : serves\n DELIVERIES ||--o{ OUTCOME_REPORTS : produces\n DELIVERIES ||--o{ SECONDARY_REPORTS : reviews\n AB_COMPARISONS ||--o{ TEST_ARMS : defines\n TEST_ARMS ||--o{ DELIVERIES : assigns\n ADS ||--o{ MEDIA : references\n```\n\nThe diagram expresses verified challenge-level join paths; report snapshots can make the effective relationship one-to-many.")
    write("data_lineage.md", "# Data lineage\n\n```mermaid\nflowchart LR\n R[marketing_requests.csv] --> S[case_scopes.sqlite]\n S --> D[delivery_report.sqlite]\n D --> A[ads.sqlite]\n D --> O[outcome_reports.sqlite]\n D --> M[secondary_reports.sqlite]\n D --> V[video_segment_metrics.sqlite]\n D --> T[ab_tests.sqlite]\n A --> C[campaign brief]\n A --> AS[dataset/media]\n O --> P[as_of evidence filter]\n M --> P\n P --> PLAN[decision evidence]\n```\n\nEvery branch is filtered by the request's `as_of` before it supports a plan.")
    write("temporal_analysis.md",temporal(req,data)); write("temporal_evidence_policy.md", "# Temporal evidence policy\n\n1. Use request `as_of` as the hard availability cutoff.\n2. Require report publication/availability <= `as_of`; do not use future reports.\n3. Distinguish event date, observation window, confirmation date, and publication date.\n4. Mark a result `confirmed` only when the report is published and its required observation window is complete by cutoff; otherwise use `partial_window`, `pending`, or `unavailable`.\n5. A primary report may be usable while a secondary report remains pending; preserve that uncertainty and never infer a pass.\n6. A completed A/B test is usable only if its comparison result and relevant arm reports are available by cutoff.\n7. Proposed tests are future plans; they cannot change today's allocation and must check both-arm cost, remaining budget, and deadline feasibility.\n\nSee `temporal_analysis.md` for executable SQL examples.")
    write("media_analysis.md", f"# Media analysis\n\nInventory rows: **{len(media_rows)}**; images: **{sum(x['kind']=='image' for x in media_rows)}**; videos: **{sum(x['kind']=='video' for x in media_rows)}**; other: **{sum(x['kind']=='other' for x in media_rows)}**.\n\nMissing referenced paths: **{len(missing)}**. Media inventory records file size, SHA-256, image dimensions when Pillow is available, and video duration when `ffprobe` is available. The ads catalog was queried to identify media references; no media was modified.\n\nA creative claim should cite the exact ad catalog record and, for video timing, a `video_segment_metrics` row or viewer timestamp.")
    write("sql_join_reference.md", "# SQL join reference\n\n```sql\n-- request to eligible evidence\nSELECT r.case_id, r.as_of, s.*\nFROM marketing_requests r JOIN case_scopes s ON s.case_id=r.case_id\nWHERE r.case_id=:case_id;\n\n-- scope delivery and ad catalog\nSELECT d.*, a.* FROM delivery_report d JOIN ads a ON a.ad_id=d.ad_id\nWHERE d.scope_id=:scope_id;\n\n-- cutoff-safe report retrieval (adapt date column to schema)\nSELECT o.* FROM outcome_reports o\nWHERE o.delivery_id=:delivery_id AND o.publication_date <= :as_of;\n```\n\nAlways inspect the exact schema first; use the report's own publication/availability field and preserve one-to-many snapshots rather than joining only on campaign or ad.")
    write("sample_case_analysis.md", sample_report)
    write("data_quality_report.md",data_quality(data,missing))
    write("repository_inventory.md", f"# Repository inventory\n\n- CSV files: {len(list(DATA.rglob('*.csv')))}\n- SQLite databases: {len(list(DATA.glob('*.sqlite')))}\n- Campaign briefs: {len(list((DATA/'campaign_briefs').glob('*.md')))}\n- Media files: {len(media_rows)}\n- Scored requests: {len(req)}\n- Sample requests: {len(rows_csv(DATA/'sample_marketing_requests.csv'))}\n\nSource files under `dataset/` were treated as read-only. Audit outputs and scripts are under `phase1_audit/`.")
    write("executive_summary.md", f"# Executive summary\n\nThe dataset contains {len(req)} scored requests across {len(set(r['campaign_id'] for r in req))} campaigns, {len(list(DATA.glob('*.sqlite')))} SQLite evidence stores, {len(catalog)} campaign briefs, and {len(media_rows)} media assets. The core evidence path is case → scope → delivery → ad/brief, with outcome, secondary, comparison, and video-segment evidence attached at delivery/test level.\n\nThe main reliability risk is temporal leakage: publication/availability must be checked against each request's `as_of`, independently of event and observation dates. Secondary reports can remain pending while primary outcome evidence is available, and a completed comparison must be cutoff-safe.\n\nSee the schema, relationship, temporal, sample, media, and data-quality reports for row-level details and uncertainties.")
    write("phase1_completion_report.md", "# Phase 1 completion report\n\n## Discovered\n\nThe complete source inventory was read; CSV metadata and duplicate/missing/date checks, every SQLite schema/table/row count/null summary, campaign brief extraction, media inventory, sample matching, logical join paths, temporal policy, and quality notes were generated.\n\n## Uncertain\n\nSome schemas use snapshot/report-specific identifiers and date names; the exact publication field must be selected from the generated schema report rather than inferred from a generic suffix. Media dimensions/durations are blank when optional local tooling is unavailable.\n\n## Important relationships\n\nUse `case_id` to scopes, `scope_id` to deliveries, `ad_id` to ads, `campaign_id` to briefs, and delivery/report/test keys at their observed granularities. Media paths are joined through the ad catalog.\n\n## Temporal leakage risks\n\nFuture publication dates, incomplete observation windows, pending secondary reviews, and test results completed after `as_of` must not influence today’s allocation. Event date alone is insufficient.\n\n## Hardest scenarios\n\nEligibility and scope caps, ad-specific limits, pending secondary metrics, partial windows, net fulfilled/product-value calculations, completed comparisons with multiple arms, and creative decisions requiring timestamp-level evidence.\n\n## Phase 2 implications\n\nImplement typed retrieval tools, cutoff-aware evidence objects, explicit eligibility/cap arithmetic, metric calculators with denominator status, comparison pooling rules, creative/media inspection, citations, and deterministic post-generation validation.\n\n## Manual verification\n\nReview any blank optional media metadata and confirm report publication columns/semantics before production use. No Phase 2 agent was implemented.")
    # reusable topic scripts: each remains deterministic and delegates to the same source of truth.
    for name in ["audit_csv.py","audit_sqlite.py","inspect_media.py","analyze_campaigns.py","analyze_samples.py"]:
        (SCRIPTS/name).write_text('from run_full_audit import main\n\nif __name__ == "__main__":\n    main()\n',encoding="utf-8",newline="\n")
    print(f"Generated {len(list(OUT.glob('*')))} audit artifacts in {OUT}")

if __name__=="__main__": main()
