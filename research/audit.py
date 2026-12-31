"""Recount the portable edition offline, using Python 3.10+.
Commands: find words or check. See evidence/LOCAL.md for the original archive limits.
"""
from collections import Counter, defaultdict
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile

if __package__:
    from . import edition, browse, relations_check, operators_check, fluency_check
else:
    import edition, browse, relations_check, operators_check, fluency_check

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
OUT = ROOT / "outputs"
LOG = ROOT / "RESEARCH_LOG.md"
REPORT = BASE / "VALIDATION.md"
MANIFEST = BASE / "evidence_sha256.csv"
PAGE = BASE / "BROWSE.html"
FOLDERS = dict(enumerate("""
Replication API-rerun Hard Integration EventMemory Adaptive Actor Pro Order
Execute Intervals Timeline Depth VSTAT Shell Workbench Compare Identity General
SimPilot Physics SelfSupervised Transfer Continuity Chronicle Pulse Inquiry
Resolve-complete/Resolve Branch Tempo Reader Vision Joint Tracks Motion Axes Relations Operators Fluency
""".split(), 1))
# A revision, staging directories and logs do not represent new experiments.
OTHER = {"Resolve", "work"}
SOURCES = defaultdict(set)
RESULTS = []
PANELS = {}
MATCHED = {}
PREVIOUS_QUESTIONS = {}

# Search expands compact roster labels. These are reader families, not revisions.
FIRST = "GPT Claude Gemini Qwen Qwen2.5-VL Qwen3-VL"
APIS = "GPT Claude Gemini Sonnet Astra Neon"
OPEN = "Qwen Qwen2.5-VL Qwen3-VL Qwen3.5 Qwen4 SmolVLM2 Muse Glimmer"
READER_GROUPS = {
    (1,): FIRST,
    (2,): "Claude Sonnet Gemini",
    (3,4,5,6): FIRST+" SmolVLM2 Muse Glimmer",
    (7,12,13,15,17,18,19,21,23,24,25,26,28,29,30): APIS+" "+OPEN,
    (8,): OPEN, (9,10,11): "Claude Sonnet "+OPEN,
    (14,22): APIS, (16,): "GPT Astra", (20,): "",
    (27,): "GPT Astra Claude Sonnet "+OPEN,
    (31,32,33,34,35,36,37,38): "Qwen Qwen3-VL",
    (39,): "Qwen Qwen3-VL SmolVLM2",
}


def keywords(i):
    names=next((names for ids,names in READER_GROUPS.items() if i in ids),"")
    if 22<=i<=34:
        names+=" self-supervised"
    if i in (31,32):
        names+=" fine-tuning"
    if i==35:
        names+=" tracker masks tracking identity direction interpretation estimated exact motion"
    if i==36:
        names+=" axis selection signed numbers motion interpretation temporal reasoning polarity coordinates endpoint reversal"
    if i==37:
        names+=" randomized event IDs relation selection answer expression response formats executable temporal reasoning identity order duration counting repetition tie program interpreter"
    if i==38:
        names+=" joint separate quantity comparison operator min max temporal reasoning supplied event IDs program selection answer expression coded letters plain words order start end duration counting conditional decoding"
    if i==39:
        names+=" joint separate independent conditional prefix smaller larger natural response format copy instruction following unrestricted generation min max start earlier later finish duration count before after temporal reasoning selected column operator quantity supplied event IDs visual controls reversal unrelated frames"
    if i in (25,26,27,28,29,30,31,32,37,38,39):
        names+=" Perception Test"
    return names


def require(ok, detail):
    if not ok:
        raise ValueError(str(detail))


def read(path):
    return path.read_text(encoding="utf-8-sig")


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def source(i, name):
    path = OUT / FOLDERS[i] / name
    if name == "predictions.jsonl" and i in (35,36,37,38):
        return edition.expanded(path)
    require(path.is_file(), f"Missing input {path}")
    SOURCES[i].add(path)
    return path


def rows(i, name):
    with source(i, name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def choose(data, **filters):
    return [r for r in data if all(r[k] == v for k, v in filters.items())]


def unique(data, cols):
    return {tuple(r[k] for k in cols.split()) for r in data}


def add(i, panel, columns, n, counts, expected, file):
    require(list(counts) == list(expected), f"E{i:02} {panel} changed. Expected {expected}. Found {counts}.")
    require(all(0 <= x <= n for x in counts), f"E{i:02} count outside range")
    require(len(columns.split(" / ")) == len(counts), f"E{i:02} labels")
    RESULTS.append((i, panel, columns, n, list(counts), source(i, file)))


def long(i, file, panel, arms, n, expected, *, data=None, field="arm", unit="model id",
         truth=None, pred=None, correct="correct", labels=None):
    """Require one record per unit per condition and the same targets throughout."""
    if data is None:
        data = rows(i, file)
    scores = []
    for arm in arms.split():
        part = choose(data, **{field: arm})
        require(len(part) == len(unique(part, unit)) == n, f"E{i:02} {panel} {arm} duplicate or missing unit")
        keys = unique(part, unit + (" " + truth if truth else ""))
        if not scores:
            original = keys
        require(keys == original, f"E{i:02} unmatched {arm}")
        if truth and pred:
            require(all(int(r[correct]) == int(r[truth] == r[pred]) for r in part),
                    f"E{i:02} {arm} stored correctness conflicts with parsed answers")
        scores.append(sum(int(r[correct]) for r in part))
    add(i, panel, labels or arms.replace(" ", " / "), n, scores, expected, file)


def wide(i, file, panel, data, cols, target, unit, n, expected, labels=None):
    require(len(data) == len(unique(data, unit)) == n, f"E{i:02} unmatched {panel}")
    totals = [sum(r[k] == r[target] for r in data) for k in cols.split()]
    add(i, panel, labels or cols.replace(" ", " / "), n, totals, expected, file)


def earlier_studies():
    for i, readers in [
        (1, {"gpt":[12,29], "qwen":[15,29], "qwen3":[13,18]}),
        (2, {"claude-sonnet-4-6":[12,21,29], "gemini-3.5-flash-lite":[11,30,32]}),
    ]:
        data = rows(i,"predictions.csv")
        key = "run" if i == 1 else "model"
        for name, counts in readers.items():
            long(i,"predictions.csv",name,"video opencv" + (" api_equal" if i==2 else ""),32,counts,
                 data=choose(data, **{key:name}), unit="id", truth="answer",pred="prediction")
    require(digest(OUT/"summary.csv") == digest(source(1,"summary.csv")), "Pilot copy changed")
    data = rows(3,"predictions.csv")
    for m, expected in [("claude",[8,34]), ("qwen3",[8,8])]:
        long(3,"predictions.csv",m,"frames guided",48,expected,data=choose(data,model=m),truth="answer",pred="prediction")
    twins = rows(3,"control/predictions.csv")
    counts = []
    for m in ("muse","gpt"):
        part = choose(twins,model=m,arm="frames")
        matches = Counter(r["id"].split("-")[0] for r in part if r["both_correct"]=="1")
        require(len(unique(part,"id")) == len(part) == 16, "Twin panel changed")
        counts.append(sum(k==2 for k in matches.values()))
    add(3,"All four variants","Muse / GPT",8,counts,[4,0],"control/predictions.csv")
    data = rows(4,"predictions.csv")
    for m, expected in [("gpt",[8,38,34]), ("qwen25",[24,38,37])]:
        long(4,"predictions.csv",m,"raw local reverse",50,expected,
             data=choose(data,model=m,variant="s256"),truth="target",pred="pred",correct="hit")
    data = [r for r in rows(5,"decisions.csv") if r["source"]!="Probes"]
    long(5,"decisions.csv","Original QA","direct memory",1533,[739,605],
         data=data,truth="target",pred="prediction",correct="hit")
    long(6,"decisions.csv","Before and after","direct uniform adaptive guide retry_uniform retry_adaptive",
         280,[122,128,125,89,137,137],truth="target",pred="prediction",correct="hit")
    actor = rows(7,"decisions.csv")
    pro = rows(8,"routed_decisions.csv")
    long(7,"decisions.csv","Balanced subset","global32 tracked",864,[518,520],
         data=choose(actor,suite="balanced"),truth="target",pred="pred",correct="hit")
    long(8,"routed_decisions.csv","Qwen4 replay","wide video wide_then_video",104,[36,62,69],
         data=choose(pro,run="rerun"),truth="target",pred="pred",correct="hit")
    data = [r for r in rows(9,"Challenge/decisions.csv") if r["model"] not in {"gemini","neon"}]
    long(9,"Challenge/decisions.csv","Moving gate","Y D E G",192,[25,31,23,34],data=data,
         labels="Direct / Python / guided / tracking",truth="target",pred="answer",correct="hit")
    exe = rows(10,"control_decisions.csv")
    wide(10,"control_decisions.csv","Original and authored",exe,"direct hybrid forced","target",
         "model id",832,[442,497,539])
    changes = Counter((r["direct"]==r["target"],r["hybrid"]==r["target"],r["eligible"]) for r in exe)
    require((changes[False,True,"1"],changes[False,True,"0"],changes[True,False,"0"])==(56,3,4),
            f"E10 answer decomposition changed {changes}")
    intervals = rows(11,"search_decisions.csv")
    wide(11,"search_decisions.csv","Search and retries",intervals,"direct semantic retry_focus retry_semantic",
         "target","tag id",832,[441,447,490,494])
    gaps=choose(rows(11,"gap_scores.csv"),tag="all",subset="both")[0]
    require(int(gaps["n"])==256,"E11 hidden pairs")
    add(11,"Both visibility questions","direct / hint / guard",256,
        [int(gaps[k]) for k in ("direct","assisted","guarded")],[44,72,82],"gap_scores.csv")
    for i,d in [(7,actor),(8,pro),(10,exe),(11,intervals)]:
        PREVIOUS_QUESTIONS[i] = unique(d,"id key target")
    require(len(PREVIOUS_QUESTIONS[7])==104 and all(x==PREVIOUS_QUESTIONS[7] for x in PREVIOUS_QUESTIONS.values()),
            "Question ID or answer key changed across E07, E08, E10 and E11")
    data = choose(rows(12,"main_decisions.csv"),tag="qwen3",source="controlled")
    wide(12,"main_decisions.csv","Qwen3-VL",data,"image ordered shuffled lookup","target","id",256,[58,65,67,198])
    r=choose(rows(12,"policy.csv"),tag="claude",subset="both")[0]
    require(int(r["n"])==128,"E12 display order")
    add(12,"Sonnet 4.6","chronological / aligned",128,
        [int(r["both"])+int(r[k]) for k in ("lost","fixed")],[107,128],"policy.csv")
    data = choose(rows(13,"decisions.csv"),primary="1")
    for m,expected in [("neon",480),("sonnet",479)]:
        part=choose(data,tag=m)
        require(len(part)==len(unique(part,"id"))==480,"Depth item count changed")
        add(13,m,"primary",480,[sum(int(r["hit"]) for r in part)],[expected],"decisions.csv")
    stress = rows(13,"stress_scores.csv")
    for m,expected in [("astra",[16,24]),("claude",[2,22])]:
        counts=[]
        for arm in ["live","blocks"]:
            part=choose(stress,tag=m,subset=arm)
            require(len(part)==1 and int(part[0]["n"])==24,"Stress size")
            counts.append(int(part[0]["correct"]))
        add(13,m + " follow-up","live / blocks",24,counts,expected,"stress_scores.csv")


def middle_studies():
    d = rows(14,"predictions.csv")
    specialist = [r for r in d if r["set"]!="development" and r["system"]=="state" and r["arm"]=="dense"]
    for family, n, expected in [("dice",48,46),("tilt_v2",48,48),("shell_game_rotate",48,24),("shell_game",8,1)]:
        part=choose(specialist, category=family)
        wide(14,"predictions.csv",family,part,"pred","gold","id",n,[expected],"dense code")
    long(14,"predictions.csv","Six hosted","direct matched dense",144,[71,83,80],
         data=[r for r in d if r["system"]!="state"],unit="system id",truth="gold",pred="pred")
    d = choose(rows(15,"tracking.csv"),dev="0")
    wide(15,"tracking.csv","Code on 56 games",d,"original greedy forward backward verified","gold","id",56,
         [25,21,35,37,39])
    long(15,"predictions.csv","Reader panel","direct dense tracked segments",144,[50,41,68,78],
         unit="tag id",truth="gold",pred="pred",labels="frames / old swaps / new swaps / maps")
    games={r["id"] for r in d if r["panel"]=="1"}
    events = json.loads(read(source(16,"evaluation_v2/test.json")))
    totals=[]
    for name in ["fps1","uniform","adaptive","learned","evolve"]:
        part=choose(events,method=name)
        require(len(part)==len(unique(part,"case"))==24 and
                all(len(set(r["frames"]))==10 and len(r["windows"])==6 for r in part), "E16 budget")
        totals.append(sum(any(a<=t<=b for t in r["frames"]) for r in part for a,b,*_ in r["windows"]))
    add(16,"Flashes captured","1 FPS / uniform / adaptive / learned / search",144,totals,[29,18,59,87,64],
        "evaluation_v2/test.json")
    for i,expected in [(17,[52,52,50,55]),(18,[46,58,78,79,64])]:
        d=rows(i,"trials.csv")
        require({r["clip"] for r in d}==games, f"E{i} shell IDs differ")
        long(i,"trials.csv","Shell QA","direct tools memory evolve"+(" hidden" if i==18 else ""),144,expected,
             data=d,unit="model clip",truth="truth",pred="prediction")
    long(19,"trials.csv","Six VSTAT families","direct adaptive dense python tools memory evolve",288,
         [127,131,148,127,136,144,137],unit="model clip",field="method",truth="truth",pred="prediction",
         labels="12 / adaptive / 36 / Python / tools / memory / evolved")
    for name,expected in [("tracking.csv",[3,3]),("supplemental.csv",[10,7])]:
        tr=rows(18,name)
        add(18,"ARC-SORT, "+("panel" if len(tr)==12 else "extra"),"ID returned / correct",len(tr),
            [sum(r["arc"]!="Lost" for r in tr),sum(r["arc"]==r["truth"] for r in tr)],expected,name)
    programs=choose(rows(19,"trials.csv"),method="python")
    add(19,"Program audit","executed / fixed / lost",288,
        [sum(int(r[k]) for r in programs) for k in ("executed","fixed","broke")],[209,33,33],"trials.csv")
    require("No model evaluation" in read(source(20,"README.md")), "Recheck prototype status")
    long(21,"trials.csv","Marble races","direct adaptive dense memory event timeline",288,[135,135,136,135,141,198],
         unit="tag clip",truth="answer",pred="pred")
    diag="../Transfer/race_diagnostic.csv"
    d=rows(22,diag)
    long(22,diag,"Six hosted","direct motion student oracle",144,[97,130,132,132],data=d,field="method",
         unit="model clip",truth="truth",pred="prediction")
    # No provider calls or experiment code. Reconcile saved predictions with present raw responses.
    raw=[]
    for model in sorted({r["model"] for r in d}):
        path=source(22,f"runs/{model}.jsonl")
        raw.extend((model,r["id"],r["arm"]) for r in map(json.loads,read(path).splitlines()))
    require(len(raw)==576 and set(raw)==unique(d,"model clip method"),"E22 incomplete response keys")
    for i, arms, n, expected in [
        (23,"uniform raw learned",288,[124,142,128]),
        (24,"uniform raw initial learned",288,[85,89,91,103]),
        (25,"uniform raw previous reset persistent",432,[223,235,234,227,224]),
        (26,"uniform raw previous motion dino burst",576,[287,296,280,293,292,278])]:
        long(i,"trials.csv","All readers",arms,n,expected,field="method",unit="model clip",
             truth="answer",pred="prediction")
    files = {}
    for i in (19,23,24):
        files[i]={r["sha256"] for r in rows(i,"sources.csv") if r.get("use","evaluation")=="evaluation"}
        require(len(files[i])==24,"Expected 24 hashes")
    require(files[19]==files[23] and files[24].isdisjoint(files[19]),"Unexpected VSTAT panel overlap")
    same=rows(23,"stability.csv")
    for tag,total,expected in [("hosted",137,42),("open",144,0)]:
        r=choose(same,model=tag)[0]
        require(int(r["valid_repeat"])==total, "E23 repeat rows changed")
        add(23,tag+" repeat","changed answer",total,[int(r["changed_repeat"])],[expected],"stability.csv")
    for i,modes,total,expected in [(25,["reset","persistent"],9069,[443,131]),
                                    (26,["previous","motion","dino"],12453,[132,2200,2193])]:
        counts=[]
        for m in modes:
            r=choose(rows(i,"tracking_summary.csv"),camera="all",mode=m)[0]
            require(int(r["links"])==total,"Identity link denominator")
            counts.append(int(r["same"]))
        add(i,"Preserved links"," / ".join(modes),total,counts,expected,"tracking_summary.csv")


def later_studies():
    ids=set()
    hashes=set()
    for i, n in zip((*range(25,33),37,38,39), (36,48,32,32,48,64,64,64,144,256,176),strict=True):
        d=rows(i,"sources.csv")
        group={r["source"] for r in d}
        h={r["sha256"] for r in d}
        require(len(d)==len(group)==len(h)==n and all(re.fullmatch("[0-9a-f]{64}",x) for x in h),f"E{i} manifest")
        require(group.isdisjoint(ids) and h.isdisjoint(hashes),f"Repeated recording ID or hash in E{i}")
        ids.update(group)
        hashes.update(h)
        PANELS[i]=group
    for i, arms, n, expected, test in [
        (27,"uniform blind even active swap",640,[382,388,387,387,384],"active"),
        (28,"uniform coverage blind active shuffled swap",768,[489,481,480,487,490,478],"active"),
        (29,"uniform simulation shuffle timeline",1152,[706,703,697,764],"simulation"),
        (30,"uniform simulation raw permuted adapter guided adaptguide",1536,[805,800,812,796,801,806,791],"adapter")]:
        d=rows(i,"trials.csv")
        key,pred,score=("gold","prediction","correct") if i==27 else ("key","answer","ok" if i==28 else "correct")
        long(i,"trials.csv","16-frame answers",arms,n,expected,data=d,truth=key,pred=pred,correct=score)
        require({r["source"] for r in d}==PANELS[i],f"E{i} source IDs")
        if i==28:
            base=choose(d,arm="uniform")
            wide(i,"trials.csv","Overview",base,"initial","key","model id",768,[503])
        pairs=defaultdict(dict)
        for r in d:
            if r["arm"] in ("uniform",test):
                require(len(set(map(int,r["frames"].split())))==16,f"E{i} frame count")
                pairs[r["model"],r["source"],r["id"]][r["arm"]]=int(r[score])
        require(len(pairs)==n and all(len(x)==2 for x in pairs.values()),f"E{i} pairing")
        MATCHED[i]={k:(v["uniform"],v[test]) for k,v in pairs.items()}
    demo=[v for k,v in MATCHED[29].items() if k[2]=="v03x"]
    require(len(demo)==12 and sum(b for b,t in demo)==1 and sum(t for b,t in demo)==8,"E29 palm example")
    rotated=choose(rows(31,"rotated_answers.csv"),reader="tuned")
    require(len(rotated)==len(unique(rotated,"id"))==128,"E31 rotations")
    add(31,"Choice order","changed meaning",128,[sum(len(set(r["answers"]))>1 for r in rotated)],
        [89],"rotated_answers.csv")
    for i,expected,pair_n,pair_hits in [(31,[59,63,62,65,60,64],13,[2,1]),(32,[62,60,64,63,66,62],14,[1,1])]:
        d=rows(i,"items.csv")
        published=choose(d,group="published")
        require({r["source"] for r in published}==PANELS[i], f"E{i} sources")
        wide(i,"items.csv","Original, tuned by selector",published,
             "uniform_original uniform_tuned simulation_original simulation_tuned adapter_original adapter_tuned",
             "answer","id",128,expected,"uniform / tuned / simulation / tuned / Tempo / tuned")
        pairs=defaultdict(list)
        for r in choose(d,group="action pair"):
            pairs[r["source"]].append(r)
        require(len(pairs)==pair_n and all(len(rs)==2 for rs in pairs.values()),f"E{i} pairs")
        counts=[sum(all(r["adapter_"+m]==r["answer"] for r in rs) for rs in pairs.values())
                for m in ("original","tuned")]
        add(i,"Both event questions","original / tuned",pair_n,counts,pair_hits,"items.csv")
    d=rows(33,"answers.csv")
    published=choose(d,kind="published")
    footage=choose(published,screen="footage")
    require(len(unique(footage,"video"))==118 and len(unique(published,"video"))==204,"E33 screen")
    wide(33,"answers.csv","Screened",footage,"original joint static","answer","id",575,[391,387,386])
    wide(33,"answers.csv","All sources",published,"original joint static","answer","id",946,[643,642,642])
    pairs=choose(rows(33,"pairs.csv"),screen="footage")
    require(len(unique(pairs,"video"))==27,"E33 reversal sources")
    wide(33,"pairs.csv","Both directions",pairs,"original joint static","answer","id",80,[14,14,15])
    methods="original tracks with_vector text"
    data=rows(34,"trials.csv")
    require(len(data)==len(unique(data,"j"))==804 and len(unique(data,"video"))==73,"E34 panel")
    wide(34,"trials.csv","Direction",choose(data,task="direction"),methods,
         "answer","id rev",268,[138,140,186,182],"original / visual / images + numbers / numbers")
    for task,axis,n,expected in [("direction",None,134,[7,8,79,70]),("direction","x",110,[7,8,79,70]),
                                 ("direction","y",24,[0,0,0,0]),("endpoint",None,134,[0,0,0,0])]:
        grouped=defaultdict(list)
        for r in choose(data,task=task):
            if axis is None or r["axis"]==axis:
                grouped[r["id"]].append(r)
        require(len(grouped)==n and all(len(rs)==2 and len(unique(rs,"rev"))==2 and len(unique(rs,"answer"))==2
                for rs in grouped.values()),"E34 reversal and target flip")
        counts=[sum(all(r[m]==r["answer"] for r in rs) for rs in grouped.values()) for m in methods.split()]
        add(34,"Both "+task+(" "+axis if axis else ""),"original / visual / images + numbers / numbers",
            n,counts,expected,"trials.csv")
    tracking=rows(34,"tracking.csv")
    require(len(tracking)==134 and all(r["mid_inside"]=="1" for r in tracking),"E34 corrected masks")
    add(34,"Object checks","sign / both masks / still / optical flow",134,
        [sum(int(r[k]) for r in tracking) for k in ["head_ok","track_both","still_both","lk_both"]],
        [101,22,19,13],"tracking.csv")
    neighbors=rows(34,"neighbors.csv")
    require(len(neighbors)==98,"E34 other-object denominator")
    add(34,"Direction sign","own / neighbor",98,
        [sum(int(r[k]) for r in neighbors) for k in ("own","other_ok")],[70,68],"neighbors.csv")
    require(all(r[r["with_vector"]]=="down" for r in data if r["axis"]=="y" and r["task"]!="endpoint"),
            "E34 vertical answer pattern")
    require(all(r[r["with_vector"]]=="last frame" for r in choose(data,task="endpoint")),"E34 endpoints")
    require(sum(int(r["head_ok"]) for r in tracking if r["axis"]=="y")==20, "E34 vertical sign")
    controls=rows(35,"controls.csv")
    points=rows(35,"point_controls.csv")
    for label,n,k,expected,anchors in [("main",320,160,[317,209],[35,137,127]),
                                      ("opposite",128,128,[128,59],[44,113,102])]:
        data=choose(controls,panel=label)
        tr=choose(points,panel=label)
        require(len(data)==len(unique(data,"id axis"))==n and len(tr)==len(unique(tr,"id"))==k,"E35 panel")
        add(35,label+" motion controls","grid / scene",n,
            [sum(float(r["exact"])*float(r["grid"])>0 for r in data),sum(int(r["scene_sign"])for r in data)],
            expected,"controls.csv")
        add(35,label+" endpoint controls","still / centroid / shifted dot",k,
            [sum(int(r[t+"_both"])for r in tr)for t in ["stationary","centroid","centroid_shift"]],
            anchors,"point_controls.csv")


def motion_study(expected):
    """Rebuild E35 from paired presentations and the original A/B score records."""
    labels=json.loads(source(35,"labels.json").read_bytes())
    items=rows(35,"trials.csv")
    by_key={(r["id"],r["axis"],r["form"],int(r["order"]),int(r["rev"])):r for r in items}
    methods="image estimate guided exact wrong text_estimate text_exact explicit_estimate explicit_exact".split()
    titles="images / estimate / guided / exact / wrong / estimate text / exact text / explicit estimate / explicit exact"
    require(len(by_key)==len(items)==3584 and len(labels)==288,"E35 complete presentations")
    require(len(unique(items,"video"))==len(unique(items,"source"))==224,"E35 recordings")
    require(len(unique(choose(items,panel="main"),"video"))==160 and
            len(unique(choose(items,panel="opposite"),"video"))==64,"E35 disjoint panels")
    seen=set()
    with source(35,"predictions.jsonl").open(encoding="utf8")as f:
        for line in f:
            obj=json.loads(line)
            k=(obj["id"],"xy"[obj["axis"]],obj["form"],obj["order"],obj["rev"])
            item=by_key[k]
            a=obj["arm"]
            require(a in methods and (k,a)not in seen,"E35 duplicate method")
            seen.add((k,a))
            answer="B" if obj["scores"][1]>obj["scores"][0]else "A"
            require(item[a]==answer==obj["answer"] and item["h"]==obj["h"],"E35 logits or input changed")
    require(len(seen)==32256,"E35 missing reader outputs")
    groups=defaultdict(list)
    for k,r in by_key.items():
        g=labels[k[0]]
        u="xy".index(k[1])
        direction=int(g["centers"][-1][u]>g["centers"][0][u])
        require("AB"[direction^k[3]^k[4]]==r["truth"] and g["source"]==r["source"],"E35 reference direction")
        groups[k[:3]].append(r)
    require(len(groups)==896 and all(len(g)==4 for g in groups.values()),"E35 four presentations per case")
    for scope,n in [("main",640),("main x direction",160),("main y direction",160),
                    ("main x endpoint",160),("main y endpoint",160),("opposite",256)]:
        parts=scope.split()
        cases=[g for (_,axis,form),g in groups.items()if g[0]["panel"]==parts[0]
               and (len(parts)==1 or [axis,form]==parts[1:])]
        require(len(cases)==n,"E35 scope "+scope)
        counts=[sum(all(q[m]==q["truth"]for q in g)for g in cases)for m in methods]
        add(35,scope+" all four",titles,n,counts,expected[scope],"trials.csv")
        if scope=="main":
            scores=Counter((all(q["estimate"]==q["truth"]for q in g),
                            all(q["exact"]==q["truth"]for q in g))for g in cases)
            add(35,"Strict paired changes","fixes / losses",n,[scores[False,True],scores[True,False]],
                expected["changes"],"trials.csv")
    main=choose(items,panel="main")
    add(35,"Main individual choices",titles,len(main),
        [sum(r[m]==r["truth"]for r in main)for m in methods],expected["main responses"],"trials.csv")
    require(all(r["estimate_tie"]==r["exact_tie"]=="0"for r in main),"E35 main ties")
    require(all(r[r["exact"]]=="down"for r in choose(main,form="direction",axis="y")) and
            all(r[r["exact"]]=="last frame"for r in choose(main,form="endpoint")),"E35 word preferences")
    x=choose(main,form="direction",axis="x")
    require(all(r["wrong"]!=r["truth"]for r in x)and
            sum(r["image"]==r["truth"]for r in x)==317,"E35 numerical override")
    primary=json.loads(source(35,"primary.json").read_bytes())
    require([primary[k]for k in ("recordings","n","fixed","lost","delta_pp","low_pp","high_pp",
            "clears_material_threshold")]==[160,640,29,0,4.5312,3.125,6.0938,False],"E35 paired result")
    # Match scores to the correct meaning with each answer order. The margin is
    # a diagnostic of the logits, never substituted for the model's actual choice.
    def gap(r,m):
        a=float(r[m+"_A"]);b=float(r[m+"_B"])
        return a-b if r["truth"]=="A" else b-a
    effects=[];ranks=[]
    for axis,form in [("x","direction"),("y","direction"),("x","endpoint"),("y","endpoint")]:
        blocks=[g for (_,u,f),g in groups.items()if g[0]["panel"]=="main"and u==axis and f==form]
        require(len(blocks)==160,"E35 score blocks")
        effects.append(sum(sum(gap(r,"exact")-gap(r,"wrong") for r in g)>0 for g in blocks))
        ranks.append(sum(sum(gap(r,"exact") for r in g)>0 for g in blocks))
    cells="left-right / up-down / rightmost / lowest"
    add(35,"Exact improves score margin over negated",cells,160,effects,expected["margin"],"trials.csv")
    add(35,"Positive mean correct margin with exact",cells,160,ranks,expected["ranking"],"trials.csv")
    for name in ["direction","endpoint"]:
        scenes=defaultdict(list)
        for r in choose(items,panel="opposite",form=name):
            scenes[r["video"]].append(r)
        require(len(scenes)==64 and all(len(g)==8 and len(unique(g,"id"))==2 for g in scenes.values()),
                "E35 paired objects")
        add(35,"Both objects, all four, "+name,titles,64,
            [sum(all(r[m]==r["truth"]for r in g)for g in scenes.values())for m in methods],
            expected["pairs "+name],"trials.csv")
    motion=rows(35,"motion.csv")
    spatial=rows(35,"tracking.csv")
    for panel,n,m in [("main",320,160),("opposite",128,128)]:
        records=choose(motion,panel=panel)
        require(len(records)==len(unique(records,"id axis"))==n,"E35 motion axis denominator")
        fields="estimate trajectory guided guided_path grid lk scene".split()
        add(35,panel+" direction","head / path / guided head / guided path / grid / flow / scene",n,
            [sum(float(r[t]or 0)*float(r["reference"])>0 for r in records)for t in fields],
            expected[panel+" sign"],"motion.csv")
        tracks=[choose(spatial,panel=panel,method=t)for t in ["stationary","scene","lk","estimate","guided"]]
        require(all(len(tr)==len(unique(tr,"id"))==m for tr in tracks),"E35 spatial denominator")
        add(35,panel+" both endpoint masks","still / scene / flow / learned / guided",m,
            [sum(r["first_inside"]==r["last_inside"]=="1" for r in tr)for tr in tracks],
            expected[panel+" tracking"],"tracking.csv")
    pairs=defaultdict(list)
    for r in choose(motion,panel="opposite"):
        pairs[r["video"]].append(r)
    require(len(pairs)==64 and all(len(p)==2 and p[0]["axis"]==p[1]["axis"]and
        float(p[0]["reference"])*float(p[1]["reference"])<0 for p in pairs.values()),"E35 opposite movement")
    add(35,"Both objects in a scene","estimate / guided / grid / scene",64,
        [sum(all(float(r[t]or 0)*float(r["reference"])>0 for r in p)for p in pairs.values())
            for t in ["estimate","guided","grid","scene"]],expected["opposed"],"motion.csv")
    for name in ["verification.json","runtime.json","preflight.json","features.jsonl","review.json",
                 "diagnostic.json","movies.json","clips.json","prompts.py","guided.py","audit.py",
                 "contrasts.csv","marker_sensitivity.csv","overrides.csv","interpretation.csv",
                 "stages.csv","pair_totals.csv","motion_effects.csv","sign_totals.csv","language.py",
                 "margins.py","margin_totals.csv","analysis.py","run_record.json","manifest.json"]:
        source(35,name)
    verified=json.loads(source(35,"verification.json").read_bytes())
    require(verified["passed"]and verified["predictions"]==len(seen),"E35 local verification")
    for name,h in verified["raw_sha256"].items():
        require(digest(source(35,name))==h,"E35 result digest "+name)
    manifest=json.loads(source(35,"manifest.json").read_bytes())
    for key,h in manifest.items():
        p=(ROOT/key).resolve()
        require(p.is_relative_to(OUT/"Motion") or p.is_relative_to(OUT/"Tracks"),"E35 replay path")
        require(edition.original_digest(p)==h,"E35 replay digest "+key)


def axes_panel():
    labels=json.loads(source(36,"labels.json").read_bytes())
    old={r["source"]for r in rows(35,"review.csv")}
    observed=rows(36,"sources.csv")
    require(len(labels)==len(observed)==len(unique(observed,"source"))==160,"E36 recordings")
    require(len(old)==252 and not old.intersection(r["source"]for r in observed),"E35 E36 overlap")
    require(all(r["source"]==labels[r["id"]]["source"]for r in observed),"E36 label link")
    cells=Counter(r["cell"]for r in observed)
    require(len(cells)==8 and set(cells.values())=={20},"E36 balance")
    add(36,"Input check, eligible motion","right / down / larger horizontal / signs agree",160,
        [sum(float(r["dx"])>0 for r in observed),sum(float(r["dy"])>0 for r in observed),
         sum(abs(float(r["dx"]))>abs(float(r["dy"]))for r in observed),
         sum(float(r["dx"])*float(r["dy"])>0 for r in observed)],[80]*4,"sources.csv")


def axes_study(expected):
    """Rebuild E36 from raw letters and mask positions with no study imports."""
    import math
    labels=json.loads(source(36,"labels.json").read_bytes())
    raw=source(36,"predictions.jsonl")
    check=json.loads(source(36,"verification.json").read_bytes())
    receipt=json.loads(source(36,"receipt.json").read_bytes())
    runtime=json.loads(source(36,"runtime.json").read_bytes())
    require(runtime["complete"]and runtime["frozen"]and not runtime["training"]and
            runtime["revision"]=="89644892e4d85e24eaac8bacfd4f463576704203","E36 reader")
    require(check["passed"]and check["predictions"]==receipt["decisions"]==94720 and
            check["small_mask_sign_agreement"]==320 and receipt["sha256"]==digest(raw),"E36 verified run")
    for k,h in check["hashes"].items():
        require(digest(source(36,k))==h,"E36 analysis digest "+k)
    complete=defaultdict(dict);totals=Counter();correct=Counter();words=Counter();ties=Counter();kinds=Counter()
    with raw.open(encoding="utf8")as f:
        for line in f:
            obj=json.loads(line)
            movie=obj["id"];g=labels[movie];axis=obj["axis"];task=obj["task"];arm=obj["arm"]
            run=obj["rev"];order=obj["order"]
            require(g["sheet"]==obj["sheet"]and {run,order,axis}<={0,1},"E36 presentation")
            series=("xy"[axis],task,arm)
            k=(movie,)+series;pair=order,run
            require(pair not in complete[k],"Duplicate E36 choice")
            numbers=g["centers"]
            d=(numbers[-1][axis]-numbers[0][axis])*(-1 if run else 1)
            require(abs(d)>=9.6,"E36 insufficient motion")
            positive=axis if task in ("axis","lookup")else int(d>0)^int(task=="opposite")
            truth=positive^order
            a,b=obj["scores"];ch=int(b>a);choices=re.findall(r"^[AB]\. (.+)$",obj["prompt"],re.M)
            require(len(choices)==2 and math.isfinite(a)and math.isfinite(b)and obj["answer"]=="AB"[ch],"E36 scores")
            select=("horizontal","vertical")if task=="axis"else ("negative","positive")if task=="sign"else (
                    (("left","right"),("up","down"))[axis] if task in ("direction","rephrase_dir")else
                    ("start","end")if task=="rename"else ("first frame","last frame"))
            expected_word=format(d,"+.3f")if task=="lookup"else select[positive]
            require(choices[truth]==expected_word,"E36 asked for wrong field or endpoint")
            complete[k][pair]=(ch==truth,int(b>=a)==truth)
            correct[series]+=int(ch==truth);ties[series]+=int(a==b);words[series+(choices[ch],)]+=1
            text=arm.startswith("text_")
            require(obj["prompt"].count("<|image_pad|>")==(0 if text else 15),"E36 frame budget")
            kinds[text]+=1
    require(kinds==Counter({False:74240,True:20480})and len(complete)==23680 and
            all(len(v)==4 for v in complete.values()),"E36 crossed design")
    success={k:int(all(v[0] for v in group.values())) for k,group in complete.items()}
    counts=Counter();tie_B=Counter()
    for k,group in complete.items():
        s=k[1:];totals[s]+=1
        counts[s]+=success[k];tie_B[s]+=int(all(v[1]for v in group.values()))
    summary=rows(36,"results.csv")
    require(len(summary)==len(unique(summary,"axis task arm"))==len(counts)==148,"E36 conditions")
    for r in summary:
        s=r["axis"],r["task"],r["arm"]
        require(totals[s]==160 and [counts[s],tie_B[s],correct[s],ties[s]]==
                [int(r[k])for k in ("strict","strict_B","correct","ties")],"E36 totals "+str(s))
    for title,columns,fields in [
        ("Both axes","axis alone / axis with pair / lookup xy / lookup yx / sign xy / sign single",
            "axis.image axis.xy lookup.xy lookup.yx sign.xy sign.single"),
        ("Horizontal direction","images / xy / yx / one / polarity / word / positions",
            "direction.image direction.xy direction.yx direction.single direction.polarity direction.word direction.positions"),
        ("Vertical direction","images / xy / yx / one / polarity / word / positions",
            "direction.image direction.xy direction.yx direction.single direction.polarity direction.word direction.positions"),
        ("Vertical sign","xy / yx / one / no legend / text only one",
            "sign.xy sign.yx sign.single sign.bare sign.text_single"),
        ("Horizontal endpoint","xy / one / word / opposite / renamed / positions",
            "endpoint.xy endpoint.single endpoint.word opposite.word rename.word endpoint.positions"),
        ("Vertical endpoint","xy / one / word / opposite / renamed / positions",
            "endpoint.xy endpoint.single endpoint.word opposite.word rename.word endpoint.positions"),
    ]:
        res=[]
        for field in fields.split():
            t,u=field.split(".")
            if title=="Both axes":
                res.append(sum(success[i,"x",t,u]*success[i,"y",t,u]for i in labels))
            else:
                res.append(counts["x" if title.startswith("Horizontal")else"y",t,u])
        add(36,title,columns,160,res,expected[title],"both_axes.csv"if title=="Both axes"else"results.csv")
    selected=[("y","direction","xy","down"),("x","endpoint","xy","last frame"),("y","endpoint","xy","last frame")]
    add(36,"Exact pair choices","down / last on x / last on y",640,[words[k]for k in selected],expected["words"],"answer_words.csv")
    pairs=json.loads(source(36,"primary.json").read_bytes())
    abcd=[("sign.xy","sign.single"),("direction.single","direction.polarity"),
          ("direction.single","sign.single"),("endpoint.word","direction.word")]
    pvalues=[];gains=[];losses=[]
    for c,(a,b),p in zip("ABCD",abcd,pairs,strict=True):
        require((p["axis"],p["contrast"],p["base"],p["alternative"])==("y",c,a,b),"E36 contrast "+c)
        diff=[success[(i,"y",*b.split("."))]-success[(i,"y",*a.split("."))] for i in labels]
        h=diff.count(1);l=diff.count(-1);n=h+l;gains.append(h);losses.append(l)
        prob=sum(math.comb(n,j) for j in range(n+1)if abs(n-2*j)>=abs(h-l))/(2**n)
        pvalues.append(prob)
        require(p["n"]==160 and p["fixed"]==h and p["lost"]==l and p["delta_pp"]==100*(h-l)/160 and
                math.isclose(p["p"],prob,rel_tol=1e-10),"E36 paired counts "+c)
    last=0
    for j,i in enumerate(sorted(range(4),key=lambda k:pvalues[k])):
        last=max(last,min(1,pvalues[i]*(4-j)));p=pairs[i]
        require(math.isclose(p["holm_p"],last,rel_tol=1e-10)and
                bool(p["clear"])==(abs(p["delta_pp"])>=5 and last<.05 and p["low_pp"]*p["high_pp"]>0),
                "E36 multiple comparisons")
    add(36,"Primary gains","A / B / C / D",160,gains,expected["gains"],"primary.json")
    add(36,"Primary losses","A / B / C / D",160,losses,expected["losses"],"primary.json")
    package=json.loads(source(36,"manifest.json").read_bytes())
    for filename,h in package.items():
        f=(ROOT/filename).resolve()
        require(any(f.is_relative_to(OUT/name) for name in ("Axes","Motion","Tracks")) and
                edition.original_digest(f)==h,"E36 package mismatch "+filename)
    require(sum(str(p).endswith(".jpg")for p in package)==160,"E36 release frames")


def operators_study(expected):
    """Independently recount E38's literal prompts, archival files and paired tests."""
    base=OUT/FOLDERS[38]
    manifest=json.loads(source(38,"manifest.json").read_bytes())
    for key,h in manifest.items():
        p=(ROOT/key).resolve()
        require((p.is_relative_to(base) or p==BASE/"operators_check.py") and
                p.relative_to(ROOT).as_posix()==key and edition.original_digest(p)==h,"E38 release changed "+key)
    require(sum(k.endswith(".jpg")for k in manifest)==256 and sum("/raw/block"in k for k in manifest)==16,"E38 media count")
    x=operators_check.recount(base)
    v=json.loads(source(38,"verification.json").read_bytes())
    require(v["verified"] and v["bootstrap_intervals"]==24 and v["first_record_unchanged"] and v["recombined_program_pairs"]==65536 and
            all(x[k]==v[k]for k in x),"E38 replay or timing resumption")
    require(x["intervals"]==1087 and x["prompts"]==184320 and x["recordings"]==256 and x["contrasts"]==24,
            "E38 coverage")
    prior=rows(38,"prior.csv")
    require(len(prior)==532 and {r["source"]for r in prior}==set.union(*(PANELS[i] for i in [*range(25,33),37])),
            "E38 exclusions")
    lock=json.loads(source(38,"preflight.json").read_bytes())
    require(len(lock["cells"])==8 and set(lock["cells"].values())=={32} and
            len(lock["conflicts"])==12 and set(lock["conflicts"].values())=={128},"E38 balance")
    source(38,"predictions.jsonl")
    for file in ["runtime.json","reader_fixed.py","retry.py","resume.json","receipt.json","source_check.json",
                 "sensitivity.csv","case_notes.csv","run_record.json","tie_check.csv","strict.csv","tokens_summary.csv",
                 "word_paths.csv","word_steps.csv","word_traces.csv","transitions.csv","decision.csv","start_splits.csv"]:
        source(38,file)
    for i,(r,measured)in enumerate(zip(rows(38,"primary.csv"),x["primary"],strict=True)):
        design={"letters":"letters","quantity_first":"quantity first","comparison_first":"comparison first"}[r["interface"]]
        what="exact program"if r["endpoint"]=="exact"else"executed answer"
        add(38,f"{design}, {r['scope']}, {what}","separate / joint / fixes / losses",int(r["pairs"]),
            measured,expected["primary"][i],"primary.csv")
    for scope,field,methods,endpoint,n,label,name in [
        ("main","start","plain q_first o_first q_tree o_tree","exact",1024,"Start, exact words","start_words"),
        ("main","start","plain q_first o_first q_tree o_tree direct","answers",1024,"Start, final IDs","start_answers"),
        ("main","all","joint marginal separate","exact",8192,"Full letter menu","letter_programs"),
        ("copy","all","separate joint marginal","exact",4096,"Operation supplied, exact","copy_exact"),
        ("copy","all","separate joint marginal","answers",4096,"Operation supplied, answers","copy_answers"),
        ("text","all","separate joint plain","exact",2048,"Short log only, exact","text_exact")]:
        counts=[x["totals"]["/".join([scope,field,m])]for m in methods.split()]
        require(all(r["n"]==n for r in counts),"E38 denominator "+label)
        add(38,label," / ".join(methods.split()),n,[r[endpoint]for r in counts],expected[name],"results.csv")
    words=rows(38,"word_paths.csv")
    change=choose(words,tie="first",order="o_first",scope="main",field="start",path="second_only")
    require(len(change)==1 and int(change[0]["pairs"])==1024,"E38 descriptive words")
    add(38,"Exploratory, independent operator then conditioned quantity","exact / answers",1024,
        [int(change[0][c]) for c in ("exact","answers")],expected["mixed"],"word_paths.csv")
    rest=rows(38,"letter_subsets.csv")
    sub=choose(rest,scope="main",field="start",subset="agrees_no_ties",endpoint="answer_ok")
    require(len(sub)==1 and int(sub[0]["n"])==1556,"E38 top-token subset")
    add(38,"Start, allowed top letters without ties","separate / joint",1556,
        [int(sub[0][c]) for c in ("separate","joint")],expected["letter_top"],"letter_subsets.csv")
    plain=choose(rows(38,"polarity.csv"),scope="short",method="plain",target="start",request="max")
    require(len(plain)==1 and int(plain[0]["n"])==512,"E38 later start")
    add(38,"Short, later start","start / end / length / count / correct ID",512,
        [int(plain[0][k]) for k in ("selected_start","selected_end","selected_length","selected_count","right")],
        expected["later"],"polarity.csv")


def relations_study(expected):
    """Reconstruct the primary experiment directly from the Qwen scores and original timestamps."""
    base=OUT/FOLDERS[37]
    manifest=json.loads(source(37,"manifest.json").read_bytes())
    for key,h in manifest.items():
        path=(ROOT/key).resolve()
        require((path.is_relative_to(base)or path==BASE/"relations_check.py")and
                path.relative_to(ROOT).as_posix()==key and edition.original_digest(path)==h,
                "E37 package mismatch "+key)
    require(sum(k.endswith(".jpg")for k in manifest)==144 and sum("/raw/block"in k for k in manifest)==12,
            "E37 evidence release")
    lock=json.loads(source(37,"preflight.json").read_bytes())
    report=json.loads(source(37,"verification.json").read_bytes())
    run=json.loads(source(37,"runtime.json").read_bytes())
    receipt=json.loads(source(37,"receipt.json").read_bytes())
    inventory=json.loads(source(37,"source_check.json").read_bytes())
    require(inventory["recordings"]==144 and inventory["overlaps"]==0 and inventory["all_verified"],"E37 recording checks")
    prior=rows(37,"prior.csv")
    require(len(prior)==388 and {r["source"]for r in prior}==set.union(*(PANELS[i] for i in range(25,33))),"E37 exclusion bank")
    require(lock["passed"] and report["verified"] and lock["intervals"]==668 and
            lock["prompt_sha256"]==report["all_prompt_hash"]and lock["sampled_views"]==2160 and
            len(lock["cells"])==4 and set(lock["cells"].values())=={36},"E37 locked inputs")
    require(run["complete"]and run["decisions"]==94464 and run["frozen"]and not run["training"]and
            run["revision"]=="89644892e4d85e24eaac8bacfd4f463576704203"and
            receipt["sha256"]==digest(source(37,"predictions.jsonl")),"E37 frozen reader")
    for filename,h in {**lock["hashes"],**report["hashes"],**run["hashes"]}.items():
        require(manifest["outputs/Relations/"+filename]==h,"E37 manifest "+filename)
    test=relations_check.check(base,rawpath=source(37,"predictions.jsonl"))
    require(test["recordings"]==144 and test["meters"]["tied"]==report["ties"] and
            test["checks"]==2*4*3*len(relations_check.NAMES),"E37 independent recount")
    for metric in ("all","start","length","count"):
        totals=test["primary"][metric]
        names="id row letter given_id given_row given_letter recipe program".split()
        add(37,"Opposite pairs, "+metric,"ID / row / letter / named ID / named row / named letter / operation given / executed",
            1728 if metric=="all"else 576,[totals[k]for k in names],expected[metric],"results.csv")
    totals=test["primary"]["all"]
    names="field operator args ordered exact all_forms all_given".split()
    add(37,"Opposite pairs, components","field / operator / inputs / ordered inputs / exact program / three formats / three named",
        1728,[totals[k]for k in names],expected["steps"],"results.csv")
    for label in ("fixed","lost"):
        add(37,"Primary pairs "+label,"A / B / C / D / E",1728,
            [test["contrasts"][k][label]for k in "ABCDE"],expected[label],"primary.json")
    controls=rows(37,"pairs.csv")
    for title,modes,methods,n in [
        ("Original IDs",{"forward","reverse"},"id text_id visual_id given_id follow_wrong",864),
        ("Equal count",{"tie","tie_reverse"},"id row letter given_id recipe program",288)]:
        group=[r for r in controls if r["mode"]in modes]
        require(n==len(group)==len(unique(group,"id mode field")),"E37 control pairs")
        add(37,title," / ".join(methods.replace("_","-").split()),n,
            [sum(int(row["ok_"+method])for row in group)for method in methods.split()],expected[title],"pairs.csv")
    # The distinct-ID addendum is outside the five primary comparisons.
    # Recount exact program and final winner independently on the reserved block.
    book={r["id"]:r for r in json.loads(source(37,"inputs.json").read_bytes())}
    hold=defaultdict(dict)
    agreement=Counter()
    for r in rows(37,"binding_choices.csv"):
        if r["tie"]!="first" or r["id"]<="R024":continue
        k,v,m,o=(r[t]for t in ("id","mode","field","request"))
        require(o not in hold[k,v,m]and v in relations_check.MAIN,"E37 duplicate reserve decision")
        event=book[k]["events"]
        indices=book[k]["pair"]
        assigned=[a["id"]for a in event]
        if v.endswith("renamed"):
            i,j=indices
            assigned[i],assigned[j]=assigned[j],assigned[i]
        want=[assigned[t]for t in indices]
        require(want==[r["first"],r["second"]],"E37 reserve requested pair")
        fields={}
        for code,item in zip(assigned,event):
            spans=item["spans"]
            fields[code]=dict(start=book[k]["frames"]-1-spans[-1][1]if "reverse"in v else spans[0][0],
                    length=sum(y-x+1 for x,y in spans),count=len(spans))
        gold=relations_check.evaluate(fields,want,m,o)
        use=[r["chosen_a"],r["chosen_b"]]
        got=relations_check.evaluate(fields,use,r["chosen_field"],r["chosen_operator"])
        require(len(set(use))==2 and got==r["result"] and gold==r["target"],"E37 reserve execution")
        exact=int(m==r["chosen_field"] and o==r["chosen_operator"] and set(want)==set(use))
        require(int(r["ok_joint_exact"])==exact and int(r["ok_joint_program"])==int(got==gold),"E37 reserve program")
        hold[k,v,m][o]=(int(r["ok_id"]),int(r["ok_program"]),int(gold==got),exact)
        if o=="max" and m=="start":agreement[k,v]=int(gold==relations_check.evaluate(fields,want,"length",o))
    require(len(hold)==1440 and len(agreement)==480 and sum(agreement.values())==240,"E37 reserve coverage")
    for relation,values in expected["reserve"].items():
        part=[t for k,t in hold.items()if k[-1]==relation]
        require(len(part)==480 and all(set(t)=={"min","max"}for t in part),"E37 reserve polarities")
        add(37,"Exploratory subset, "+relation,"direct ID / original program / distinct IDs / exact with distinct IDs",
            480,[sum(t["min"][j]*t["max"][j]for t in part) for j in range(4)],values,"binding_choices.csv")
    add(37,"Exploratory start order","duration agrees / duration conflicts",240,
        [sum(hold[k,v,"start"]["min"][2]*hold[k,v,"start"]["max"][2]for (k,v),flag in agreement.items()if flag==case)
         for case in (1,0)],expected["alignment"],"binding_breakdown.csv")


def fluency_study(expected):
    """Rebuild E39 from local compressed generations and the source annotations."""
    base=OUT/FOLDERS[39]
    manifest=json.loads(source(39,"manifest.json").read_bytes())
    for key,h in manifest.items():
        path=(ROOT/key).resolve()
        require((path.is_relative_to(base) or path==BASE/"fluency_check.py") and
                path.relative_to(ROOT).as_posix()==key and edition.original_digest(path)==h,"E39 release changed "+key)
    require(sum(k.endswith(".jpg")for k in manifest)==176 and
            sum(k.endswith(".zip")and "/raw/"in k for k in manifest)==88 and
            sum("/cases/"in k and k.endswith(".js")for k in manifest)==161,"E39 release coverage")
    prior=rows(39,"prior.csv")
    require(len(prior)==788 and {r["source"]for r in prior}==set.union(*(PANELS[i]for i in [*range(25,33),37,38])),
            "E39 prior ID coverage")
    footage=rows(39,"sources.csv")
    require([r["id"]for r in footage]==[f"D{i:03}"for i in range(1,17)]+[f"F{i:03}" for i in range(1,161)],
            "E39 development/test separation")
    require("video_10156"not in PANELS[39]and "video_5752"in PANELS[28],"E39 excluded duplicate")
    frozen=json.loads(source(39,"preflight.json").read_bytes())
    require(frozen["test_generations"]==404480 and frozen["intervals"]==709 and
            set(frozen["conflicts"].values())=={80} and len(frozen["conflicts"])==12,"E39 selection")
    for name in ("registration.json","development.json","robust/development.json","robust/preflight.json",
                 "robust/measure.py","robust/protocol.md","robust/test_receipt.json","robust/selection.json",
                 "robust/scores.csv","robust/comparisons.csv","robust/missing.csv","robust/test_copy.csv",
                 "selection.json","test_receipt.json","runtime.csv","input_checks.json","scores.csv","formats.csv",
                 "splits.csv","decision.csv","missing.csv","secondary.csv","sensitivity.csv","comparison.py",
                 "score.py","inference.py","examples.csv","diagnostics.py","singles.csv","polarity.csv",
                 "reversal.csv","reading.md","verify.py","Appendix.md","README.md","patterns.py",
                 "prefix_choices.csv","component_pairs.csv","common_replies.csv","batch_checks.csv",
                 "stability.py","stability.csv","stability_examples.csv","robust/splits.csv"):
        source(39,name)
    x=fluency_check.recount(base)
    v=json.loads(source(39,"verification.json").read_bytes())
    require(x==v["recount"] and v["verified"],"E39 independent recount")
    require(len(rows(39,"stability.csv"))==v["viewer"]["stability_rows"]==360,
            "E39 checks of rule changes across images, wordings and response formats")
    checks=rows(39,"batch_checks.csv")
    require(sum(c["same_top"]=="0" for c in checks if c["split"]=="test")==3 and
            all(c["media"]=="text" and c["part"]=="direct" for c in checks if c["split"]=="test" and
                c["run"]=="primary" and c["same_top"]=="0"),"E39 sampled numerical differences")
    require(x["test_generations"]+x["supplement"]["test_generations"]==506880 and
            x["dev_generations"]+x["supplement"]["dev_generations"]==7680,"E39 generation counts")
    for t,reference in zip(x["primary"],expected["primary"],strict=True):
        label="start rules" if t["endpoint"]=="exact"else"start IDs"
        add(39,t["reader"]+", "+label,"separate / prefix / fixes / losses",960,
            [t[k]for k in ("before","after","fixed","lost")],reference,"primary.csv")
    scores=rows(39,"scores.csv")
    for reader in ("qwen","smol"):
        def get(name,media="matched",family="natural",qty="start"):
            records=choose(scores,reader=reader,media=media,parser="main",method=name,family=family,field=qty)
            require(len(records)==1,"E39 group "+str((reader,name,media,family,qty)))
            return records[0]
        ref=expected[reader]
        methods=["independent","conditional","joint","followup","direct"]
        for key,label,n,qty,measure in [
            ("strict","Every start ID",160,"start","strict_answer_ok"),
            ("overall","All four, ID pairs",3840,"all","answer_ok")]:
            add(39,reader+", "+label,"separate / prefix / joint / reminder / direct",n,
                [int(get(m,qty=qty)[measure])for m in methods],ref[key],"scores.csv")
        add(39,reader+", start ID pairs, direct","names / unrelated / matching / matching with log",960,
            [int(get("direct",media)["answer_ok"])for media in ("names","wrong","bare","matched")],ref["visual"],"scores.csv")
        plus=choose(rows(39,"robust/scores.csv"),reader=reader,field="start",family="natural")
        require(len(plus)==3 and all(z["n"]=="960"for z in plus),"E39 format sensitivity")
        add(39,reader+", question last, start pairs","separate rules / prefix rules / separate IDs / prefix IDs",960,
            [int(choose(plus,method=m)[0][e])for e in ("exact","answer_ok")for m in methods[:2]],ref["extra"],"robust/scores.csv")
        if reader=="qwen":
            add(39,"Qwen, identical E38 prompts, start IDs","restricted separate / restricted prefix / full separate / full prefix",640,
                [int(get(rule+"_"+m,family="legacy")["answer_ok"])for rule in ("first","free")for m in methods[:2]],
                ref["replay"],"scores.csv")


def check_revisions():
    sizes = []
    for name in ("resolve-576.csv", "resolve-640.csv", "resolve-768.csv"):
        b=(ROOT/"evidence"/"revisions"/name).read_bytes()
        row=next(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
        sizes.append(int(row["total"]))
        if len(sizes)>1:
            path=OUT / ("Resolve" if len(sizes)==2 else FOLDERS[28]) / "accuracy.csv"
            require(b==path.read_bytes(), f"{name} table no longer matches the extracted study")
    require(sizes==[576,640,768],f"Check retrieval snapshots {sizes}")


def panel_check():
    """The secondary comparison uses uniform sampling in all four experiments."""
    common=set.intersection(*[{k[0] for k in panel} for panel in MATCHED.values()])
    require(len(common)==10,"Common reader count")
    table=[]
    names=["Interactive coverage","Interactive uncertainty","Physical alternatives","Temporal adapter"]
    expected={27:(34,29),28:(49,51),29:(57,60),30:(65,69)}
    for name,(i,panel) in zip(names,sorted(MATCHED.items())):
        models={k[0] for k in panel}
        for cohort in ([models,common] if models!=common else [models]):
            sample={k:v for k,v in panel.items() if k[0] in cohort}
            clips=Counter()
            for (_,s,_),(b,t) in sample.items():
                clips[s]+=t-b
            require(len(sample)==len(cohort)*len(clips)*2, "Two questions per clip and reader")
            require(set(Counter((m,s) for m,s,q in sample).values())=={2}, "Unbalanced questions")
            pairs=Counter(sample.values())
            fixes,losses=pairs[0,1],pairs[1,0]
            if cohort==models:
                require((fixes,losses)==expected[i],f"E{i} paired outcomes changed")
            b=losses+pairs[1,1]
            t=fixes+pairs[1,1]
            gain=sum(x>0 for x in clips.values())
            loss=sum(x<0 for x in clips.values())
            count=len(sample)
            n=len(cohort)
            table.append(f"| E{i} {name} | {n} | {len(clips)} | {b}/{count} | {t}/{count} | "
                         f"{fixes} / {losses} | {100*(t-b)/count:+.3f} | {gain} / {loss} / {len(clips)-gain-loss} |")
    return "\n".join(table)


def ref(path):
    p=path.resolve().relative_to(ROOT).as_posix()
    return p[9:] if p.startswith("research/") else "../"+p


def entries():
    prose = re.sub(r"\x60{3}.*?\x60{3}", "", read(LOG), flags=re.S)
    parts = re.split(r"^### E(\d+) ([\w-]+)[ \t]*$", prose,flags=re.M)
    data={}
    for num,title,body in zip(parts[1::3],parts[2::3],parts[3::3]):
        i=int(num)
        require(i not in data, f"Duplicate E{i}")
        data[i]=(title,body.split("\n## ")[0].strip())
    return data


def validate():
    data=entries()
    require(set(data)==set(FOLDERS),"Update the study list to match the log")
    actual={p.name for p in OUT.iterdir() if p.is_dir()}
    known={f.split("/")[0] for f in FOLDERS.values()}|OTHER
    require(not actual-known,f"Review new output folders {sorted(actual-known)}")
    for i,(title,body) in data.items():
        require(title==FOLDERS[i].split("/")[-1],f"Entry name mismatch E{i}")
        for name in re.findall(r"\]\((outputs/[^)\n]+)\)",body):
            p=ROOT/name
            if p.is_file():
                SOURCES[i].add(p)
    earlier_studies()
    middle_studies()
    later_studies()
    motion_study({
        "main":[2,131,157,160,0,86,129,137,163],
        "main x direction":[1,131,157,160,0,86,129,131,160],
        "main y direction":[1,0,0,0,0,0,0,6,3],
        "main x endpoint":[0]*9,"main y endpoint":[0]*9,
        "opposite":[0,65,99,102,0,44,81,69,102],"changes":[29,0],
        "main responses":[1277,1487,1589,1600,961,1439,1537,1522,1659],
        "main sign":[247,264,311,319,317,60,209],"main tracking":[35,49,26,47,88],
        "opposite sign":[82,81,123,128,128,28,59],"opposite tracking":[44,46,29,36,78],
        "opposed":[23,59,64,0],"pairs direction":[0,19,48,51,0,6,33,20,51],"pairs endpoint":[0]*9,
        "margin":[160,157,160,11],"ranking":[160,151,155,49],
    })
    axes_panel()
    axes_study({
        "Both axes":[159,158,160,160,154,160],
        "Horizontal direction":[0,160,133,160,4,160,0],
        "Vertical direction":[0,0,0,0,0,59,0],
        "Vertical sign":[154,156,160,160,160],
        "Horizontal endpoint":[0,0,0,125,0,0],
        "Vertical endpoint":[0,0,0,3,0,0],
        "words":[640,640,638],"gains":[6,0,160,59],"losses":[0,0,0,0],
    })
    relations_study({
        "all":[401,156,161,869,669,260,496,183],
        "start":[248,98,83,327,153,98,239,7],
        "length":[82,33,44,229,224,71,130,68],
        "count":[71,25,34,313,292,91,127,108],
        "steps":[1035,1678,193,172,161,21,90],
        "fixed":[67,114,484,183,148],
        "lost":[312,354,16,88,366],
        "Original IDs":[217,117,145,449,356],
        "Equal count":[0,13,0,0,0,58],
        "reserve":{"start":[207,7,208,4],"length":[69,56,399,336],"count":[59,92,434,427]},
        "alignment":[178,30],
    })
    operators_study({
        "primary":[[2529,1868,1072,1733],[3421,2981,1402,1842],[526,254,163,435],[836,560,241,517],
                   [669,543,189,315],[1622,754,268,1136],[148,0,0,148],[500,57,18,461],
                   [669,865,520,324],[1622,1452,756,926],[148,72,72,148],[500,292,142,350]],
        "start_words":[148,0,72,0,70],"start_answers":[500,57,292,47,290,252],
        "letter_programs":[1868,2083,2529],"copy_exact":[1628,429,745],"copy_answers":[2546,1191,1521],
        "text_exact":[374,119,1459],"mixed":[379,628],"letter_top":[615,402],"later":[0,512,0,0,256],
    })
    fluency_study({
        "primary":[[0,0,0,0],[171,193,126,104],[0,0,0,0],[92,0,0,92]],
        "qwen":{"strict":[0,0,0,0,11],"overall":[1403,1103,512,1419,1121],
                "visual":[13,111,133,307],"extra":[5,4,108,81],"replay":[310,354,287,0]},
        "smol":{"strict":[0,0,0,0,0],"overall":[411,0,0,554,474],
                "visual":[18,83,73,170],"extra":[0,0,60,129]},
    })
    check_revisions()
    require(set(i for i,*_ in RESULTS)==set(data)-{20},"Missing numeric study")
    report=read(REPORT)
    require(panel_check() in report, "Shared-reader changes do not match")
    edition.compare(RESULTS)
    print(f"OK. {len(data)} entries, {len(RESULTS)} result checks and "
          f"{sum(map(len,PANELS.values()))} distinct Perception Test IDs.")


ALIASES={
        "tracking":"tracker tracks track identity identities reappearance",
        "arcsort":"arc-sort", "fusion":"fuse mosaic reconstruction",
        "editing":"edit editable replay", "finetuning":"fine-tune lora tuned projection",
        "counterfactual":"paired competing reversal opposite",
        "uncertainty":"hypotheses timing competing", "evolution":"evolving evolved harness²",
        "dense":"burst adaptive spacing", "ssl":"self-supervision self-supervised",
        "code":"coding python opencv", "retrieval":"retrieve selector search",
        "sampler":"sampling selection frames","agent":"tools policy",
        "simulator":"simulation simulations mujoco", "timeline":"log timestamps intervals",
}


def find(words):
    def terms(s):
        s=re.sub(r"\b(self|fine|arc)\s+(?=supervi|tun|evol|sort)","\\1",s.lower())
        return set(re.findall(r"[a-z0-9]+(?:\.\d+)?",s.replace("-","").replace("²","2")))
    keys=terms(" ".join(words))-set("a an is for in do did we with and the on to of vs".split())
    require(keys,"Enter a method or experiment ID")
    study=next(iter(keys)) if len(keys)==1 and re.fullmatch(r"e\d{2}",next(iter(keys))) else None
    groups=[{q}|terms(next((v+" "+k for k,v in ALIASES.items() if q in terms(k+" "+v)),"")) for q in keys]
    hits=[]
    for i,(title,body) in entries().items():
        if study and f"e{i:02}"!=study:
            continue
        profile,summary=body.split("\n\n")[:2]
        text=terms(f"E{i:02} {title} {profile} {summary} {keywords(i)}")
        score=sum(bool(g&text) for g in groups)+2*len(keys&text)
        if score:
            hits.append((-score,i,title,summary.split("**")[1] if "**" in summary else summary[:95]))
    if not hits:
        print("No matching terms. Check the method index and related wording.")
    for _,i,title,line in sorted(hits):
        print(f"E{i:02} {title}  {line}")


if __name__=="__main__":
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["find","check"])
    parser.add_argument("words",nargs="*")
    args=parser.parse_args()
    try:
        if args.command=="find":
            find(args.words)
        else:
            validate()
    except (ValueError,OSError,KeyError) as e:
        sys.exit(f"Review needed. {e}")
