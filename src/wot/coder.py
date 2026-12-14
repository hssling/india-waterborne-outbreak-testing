"""Rule-based coder for one outbreak note (developed on 2017-2021 notes only)."""
import re

from wot.fields import INDICATORS
from wot.numbers import NUM_RE, to_int

I = re.I
CLIN = re.compile(r"(?:stools?|blood|serum|sera|urine|vomitus)\s*(?:&\s*\w+\s+)?(?:samples?|specimens?|culture)|swabs?\b|igm|elisa|widal|typhi|\bhav\b|\bhev\b", I)
ORG = re.compile(r"hepatitis|\bhav\b|\bhev\b|cholera|vibrio|shigell|salmonell|typh|e\.? ?coli|rota|noro|"
                 r"citrobacter|enteropathogen", I)
FOOD = re.compile(r"food samples?", I)
WATER_SAMPLE = re.compile(r"water\s*samples?|water sampling|samples? of (?:drinking )?water|water (?:was|were) (?:tested|collected|sent)"
                          r"|" + NUM_RE + r"\s*(?:drinking\s+|tap\s+|well\s+)?water\b(?!\s*-?\s*borne)|\bOT test|\bH2S"
                          r"|wells? for bacteriological|samples? (?:were )?(?:sent|collected) for chemical", I)
NOT_DONE = re.compile(r"no (?:water |lab |laboratory )?samples? (?:was |were |has been |have been )?(?:collected|taken|sent)"
                      r"|(?:water |lab |laboratory )?samples? (?:was |were |has |have )?(?:not been|not|could not be|couldn't be|"
                      r"cannot be) (?:yet )?(?:collected|taken|sent|done|tested)"
                      r"|water sampling (?:was |could |has )?(?:not|n't)(?: been| be)? ?(?:done|possible|carried)"
                      r"|water (?:was |were |could )?not (?:be )?(?:tested|sampled)", I)
NEG_CONTAM = re.compile(r"free (?:from|of) (?:any )?contamination|not (?:been )?(?:found )?(?:to be )?contaminated"
                        r"|no (?:\w+ )?contamination|absence of", I)
UNSAT = re.compile(r"unsatisfactory|non[-\s]*por?table|not por?table|unfit|not fit|not suitable|unsuitable|not safe|unsafe"
                   r"|(?:found|were|was|are|bacteriologically)\s+(?:\w+\s+)?contaminated|positive for|presence of|isolated|contamination", I)
SAT = re.compile(r"satisfactory|potable|\bfit\b|safe for|no pathogens?|negative|no growth|no (?:significant )?organism"
                 r"|showed no|normal|(?:coliform|MPN|E\.? ?coli)[^.;]{0,40}\bnil\b", I)
PENDING = re.compile(r"awaited|await|pending|\bR/A\b|under process|yet to be (?:received|reported)", I)
TESTWORD = re.compile(r"sample|test|lab|analys|mpn|h2s|potable|\bfit\b|unfit|satisfactory|coliform|e\.? ?coli|"
                      r"klebsiella|consumption|drinking purpose", I)
NEG = re.compile(r"negative|no (?:enteric |significant |pathogenic )?(?:pathogens?|organisms?|growth|bacilli)|not show|"
                 r"commensal|dry swab|no pathogen", I)
POS = re.compile(r"positive|confirmed|growth of|presence of|isolated|detected|reactive|in culture|reported (?:\w+ )?(?:cholera|vibrio|klebsiella|kleibsella|e\.? ?coli|shigella|salmonella)|found (?:to be )?(?:HEV|HAV|hepatitis)", I)
CARRY = re.compile(r"^\s*(?:of these|out of these|of which|out of which|among these|result|all|both|the (?:water )?samples?)\b", I)

LABS = [
    ("dphl", re.compile(r"\bDPHL\b|district public health lab", I)),
    ("medical_college", re.compile(r"medical college|\bG?MCH\b|\bGMC\b|\bGMCH\b|\bAMCH\b|\bMMCRI\b|\bBMCRI\b|\bJMCH\b|"
                                   r"GMERS|niloufer|\bSSGH\b|college|microbiology dep|\bMCH\b|AIIMS|\bBSMCH\b", I)),
    ("phed_jal_shakti", re.compile(r"\bPHED\b|\bPHE\b|jal\s*(?:board|nigam|sansthan|shakti|bhavan)|jalbhavan|I&PH|\bIPH\b|"
                                   r"public health engineering|\bRWS\b|WASMO|\bTWAD\b|water authority|\bKWA\b|"
                                   r"water treatment lab|public health department", I)),
    ("other", re.compile(r"\bSPHL\b|\bRPH\b|\bPHI\b|\bDSU\b|\bCCL\b|regional|state (?:public health )?lab|public health lab|"
                         r"(?:sent to|tested at|tested in|analysed at)\s+[A-Z]|\bNICED\b|\bICMR\b|\bNIV\b|water testing lab|"
                         r"\blab\b at|\bPHC\b", 0)),
]

SRC = {
    "src_pipeline": re.compile(r"pipe|tap water|municipal water|overhead tank|supply line", I),
    "src_well_handpump": re.compile(r"(?<!as )\bwells?\b|hand ?pumps?|tube ?wells?|bore ?wells?", I),
    "src_open": re.compile(r"\bponds?\b|\brivers?\b|\bstreams?\b|\bcanals?\b|\bsprings?\b|\bnala\b|\blakes?\b|\bkhud\b", I),
    "src_tanker": re.compile(r"tanker", I),
}
CONTAM_SRC = re.compile(r"contaminated (?:drinking )?water|drinking water (?:got )?contaminat|water contamination|"
                        r"contamination of (?:drinking )?water|contaminated source", I)
ACT = {
    "act_chlorination": re.compile(r"chlorin|halogen|halozone|bleaching|disinfect|medichlor", I),
    "act_pipeline_repair": re.compile(r"repair|rectified|plugged|new pipe ?line", I),
    "act_source_closure": re.compile(r"(?:supply|source)s? (?:was |were )?(?:stopped|closed|sealed|discontinued|disconnected)"
                                     r"|stopped (?:the )?water supply", I),
    "act_other": re.compile(r"alternat|parapet|clean(?:ed|ing)? (?:of )?(?:the )?(?:area of )?(?:hand ?pump|tube ?well|well|tank)"
                            r"|premises were cleaned|desilt|flushing", I),
}
# DEV-2 (after validation): clinical negatives, clinical organisms, unspecified sources and other water actions
CLIN_NEG = re.compile(r"negative|no (?:\w+[- ]?){0,2}(?:pathogens?|pathogenic|organisms?|microorganisms?|bacteria|growth|bacilli)"
                      r"|not show|commensal|dry swab|no pathogen|\bnormal\b|sterile|none of the samples", I)
CLIN2 = re.compile(r"(?:stools?|blood|serum|sera|urine|vomitus|rectal)\s*(?:(?:&|and)\s*\w+\s+)?(?:samples?|specimens?|culture)"
                   r"|swabs?\b|igm|elisa|widal|typhi|\bhav\b|\bhev\b|serolog", I)
CLIN_ORG = re.compile(r"hepatitis|\bhav\b|\bhev\b|cholera|vibrio|shigell|salmonell|typh|rota|noro|klebsiell|aeromonas", I)
CONTAM_SRC2 = re.compile(r"contaminated (?:food\s*(?:and|&)\s*)?(?:drinking )?water|water consumed from", I)
ACT_OTHER2 = re.compile(r"(?:tanks?|sources?|wells?|hand ?pumps?)\s+(?:\w+\s+){0,2}(?:were |was |has been |have been |had been )?"
                        r"clean|clean(?:ed|ing)? (?:of )?(?:the )?(?:\w+ ){0,2}(?:tanks?|wells?|sources?|hand ?pumps?)"
                        r"|(?:water )?supply (?:\w+ ){0,4}(?:was |were )?(?:given|provided|arranged|ensured)"
                        r"|provision of (?:\w+ )?(?:tankers?|water)|tankers? (?:were |was )?(?:provided|arranged|deployed)", I)
ACT_NEG = re.compile(r"\bnot\b|irregular|education|regarding|informed", I)


ABBR = re.compile(r"(?:\b(?:No|Dr|Govt|Lab|St|Mr|Smt|Vill|Dist|viz|Ltd|Hosp|Dept|Nos)|\b[A-Z])$")
NEXT_ORG = re.compile(r"^(?:coli|cholerae?|typhi|histolytica|pylori|aureus)\b", I)


CULTURE = r"isolated|klebsiella|e\.? ?coli|culture"          # frozen rule (v0.1.0)
CULTURE_STRICT = r"isolat|cultur|growth"                     # DEV-4: the author's reading


def _sentences(note):
    out, start = [], 0
    for m in re.finditer(r"\.\s+(?=[A-Z0-9])", note):
        before, after = note[start:m.start()], note[m.end():]
        if ABBR.search(before) and (not re.search(r"\b[A-Z]$", before) or NEXT_ORG.search(after)):
            continue
        out.append(note[start:m.start() + 1])
        start = m.end()
    out.append(note[start:])
    return [p.strip() for p in out if p.strip()]


def _clauses(sentence):
    return [c.strip() for c in re.split(r";|,| and | & ", sentence) if c.strip()]


def _water_context(note):
    """Sentences about water samples, plus a following 'Of these ...' sentence without clinical words."""
    out, prev = [], False
    for s in _sentences(note):
        if WATER_SAMPLE.search(s):
            out.append(s)
            prev = True
        elif prev and CARRY.search(s) and not CLIN.search(s):
            out.append(s)
        else:
            prev = False
    return out


def _water_clauses(sentence):
    has_clin = bool(CLIN.search(sentence))
    res = []
    for c in _clauses(sentence):
        if re.search(r"water", c, I):
            res.append(c)
        elif not has_clin and not CLIN.search(c):
            res.append(c)
    return res


def _attributed(note):
    """(clause, subject) pairs; subject is water, clin, food or other. A clause naming neither inherits the subject of
    the clause before it in the sentence, or of the previous sentence's last clause."""
    out, prev = [], None
    for sent in _sentences(note):
        s_water = bool(WATER_SAMPLE.search(sent))
        s_clin = bool(CLIN.search(sent))
        last = None
        for c in _clauses(sent):
            if FOOD.search(c):
                subj = "food"
            elif re.search(r"water", c, I) and (WATER_SAMPLE.search(c) or TESTWORD.search(c)):
                subj = "water"
            elif CLIN.search(c):
                subj = "clin"
            elif s_water and s_clin and PENDING.search(c) and not (UNSAT.search(c) or SAT.search(c)
                                                                    or POS.search(c) or NEG.search(c)):
                subj = "both"
            elif last and last != "both":
                subj = last
            elif s_water and not s_clin:
                subj = "water"
            elif s_clin and not s_water:
                subj = "clin"
            elif not s_water and not s_clin and prev in ("water", "clin") and (UNSAT.search(c) or SAT.search(c)
                                                                                 or POS.search(c) or NEG.search(c)):
                subj = prev
            else:
                subj = "other"
            out.append((c, subj))
            last = subj
        prev = last if (s_water or s_clin or last in ("water", "clin")) else None
    return out


def _nums_before(text):
    return [to_int(m.group(0)) for m in re.finditer(r"(?<![\w/])" + NUM_RE + r"(?![\w/])", text, I)]


def _n_water(ctx):
    vals = []
    for s in ctx:
        for m in re.finditer(r"(?<![\w/])(" + NUM_RE + r")\s*(?:drinking\s+|tap\s+|well\s+)?water\b", s, I):
            vals.append(to_int(m.group(1)))
        for m in re.finditer(r"water samples?\s+(?:were\s+)?(?:collected|taken)\s*[-:]\s*(" + NUM_RE + ")", s, I):
            vals.append(to_int(m.group(1)))
        for m in re.finditer(r"collected from (" + NUM_RE + r") (?:wells|sources|points)", s, I):
            vals.append(to_int(m.group(1)))
        for m in re.finditer(NUM_RE + r"\s+(?:out\s+)?of\s+(?:the\s+)?(" + NUM_RE + r")\s+(?:water\s+)?samples", s, I):
            vals.append(to_int(m.group(1)))
    vals = [v for v in vals if v is not None and 0 < v < 1000]
    return max(vals) if vals else None


def code_note(note: str, strict_culture: bool = False) -> dict:
    """Code one note. strict_culture (DEV-4 sensitivity only): culture only when culture, isolation or growth is named."""
    note = re.sub(r"\s+", " ", note or "").strip()
    r = {f: 0 for f in INDICATORS}
    ctx = _water_context(note)
    clean = NOT_DONE.sub(" ", note)
    sampled = bool(WATER_SAMPLE.search(clean))
    if sampled:
        r["water_sampled"] = "yes"
    elif NOT_DONE.search(note):
        r["water_sampled"] = "stated_not_done"
    else:
        r["water_sampled"] = "no_mention"

    if r["water_sampled"] != "yes":
        r.update(n_water_samples=None, n_unsatisfactory=None, water_result="not_applicable",
                 test_method="not_applicable", water_lab_type="not_applicable")
    else:
        n = _n_water(ctx)
        unsat_n, any_unsat, any_sat, any_pend = None, False, False, False
        att = _attributed(note)
        clauses = [c for c, subj in att if subj in ("water", "both")]
        for c in clauses:
            if FOOD.search(c):
                continue
            if NEG_CONTAM.search(c):
                any_sat = True
                continue
            mu = UNSAT.search(c)
            if mu and TESTWORD.search(" ".join(clauses)):
                if re.search(r"no |not ", c[:mu.start()][-12:], I) and not re.search(r"not (?:fit|potable|safe|suitable)",
                                                                                     c[mu.start() - 4:mu.end()], I):
                    any_sat = True
                    continue
                any_unsat = True
                pre = re.sub(r"\d+\s*(?:ml|%|hours?|days?|years?)", " ", c[:mu.start()], flags=I)
                nums = [v for v in _nums_before(pre) if v is not None]
                xy = re.search(r"(" + NUM_RE + r")\s+(?:out\s+)?of\s+(?:the\s+)?(" + NUM_RE + r")\b[^0-9]*$", pre, I)
                if xy:
                    unsat_n = to_int(xy.group(1)) if unsat_n is None else max(unsat_n, to_int(xy.group(1)))
                elif nums:
                    unsat_n = nums[-1] if unsat_n is None else max(unsat_n, nums[-1])
                elif n is not None and unsat_n is None and not re.search(r"\bsome\b|few|many|several", c, I):
                    unsat_n = n
                else:
                    after = re.search(r"in (?:all )?(" + NUM_RE + r") water", c[mu.start():], I)
                    if after:
                        unsat_n = to_int(after.group(1))
            elif SAT.search(c) and TESTWORD.search(" ".join(clauses)):
                any_sat = True
            if PENDING.search(c):
                any_pend = True
        if any_unsat:
            res = "any_unsatisfactory"
        elif any_sat:
            res = "all_satisfactory"
        elif any_pend:
            res = "pending"
        else:
            res = "no_result_stated"
        if res == "all_satisfactory":
            unsat_n = 0
        if unsat_n is not None and n is not None and unsat_n > n:
            unsat_n = n
        r.update(n_water_samples=n, n_unsatisfactory=unsat_n, water_result=res)
        text = " ".join(ctx)
        if re.search(r"\bMPN\b|multiple tube|most probable", text, I):
            r["test_method"] = "mpn"
        elif re.search(r"H\s?2\s?S", text):
            r["test_method"] = "h2s"
        elif re.search(CULTURE_STRICT if strict_culture else CULTURE, " ".join(clauses), I):
            r["test_method"] = "culture"
        elif re.search(r"chemical|ammonia|\bOT\b|ortho|\bBT\b", text, I):
            r["test_method"] = "other"
        else:
            r["test_method"] = "not_stated"
        lab = "not_stated"
        for pool in (" ".join(clauses), text):
            for name, rx in LABS:
                if rx.search(pool):
                    lab = name
                    break
            if lab != "not_stated":
                break
        r["water_lab_type"] = lab

    # clinical confirmation
    states = set()
    sents = _sentences(note)
    pairs = _attributed(note)
    k = 0
    for si, sent in enumerate(sents):
        both_here = bool(WATER_SAMPLE.search(sent) and CLIN2.search(sent))
        both_prev = si > 0 and bool(WATER_SAMPLE.search(sents[si - 1]) and CLIN2.search(sents[si - 1]))
        sent_sent = re.search(r"awaited|pending|collected|sent|taken", sent, I)
        for _ in _clauses(sent):
            c, subj = pairs[k]
            k += 1
            no_water = not re.search(r"water", c, I)
            consider = (subj in ("clin", "both")
                        or (subj == "other" and ORG.search(c) and POS.search(c) and re.search(r"sample|tested|found", c, I))
                        or (CLIN2.search(c) and WATER_SAMPLE.search(c))
                        or (no_water and CLIN2.search(c))
                        or (no_water and (both_here or both_prev) and CLIN_NEG.search(c))
                        or (no_water and CLIN_ORG.search(c) and POS.search(c) and re.search(r"sample|tested|found|showed", c, I)))
            if not consider:
                continue
            if CLIN_NEG.search(c):
                states.add("tested_negative")
            elif POS.search(c) and (no_water or CLIN_ORG.search(c)):
                states.add("positive")
            elif re.search(r"awaited|pending|collected|sent|taken", c, I) or (CLIN2.search(c) and sent_sent):
                states.add("pending")
    for st in ("positive", "tested_negative", "pending"):
        if st in states:
            r["clinical_confirmed"] = st
            break
    else:
        r["clinical_confirmed"] = "not_stated"

    for f, rx in SRC.items():
        r[f] = int(bool(rx.search(note)))
    if not any(r[f] for f in SRC) and (CONTAM_SRC.search(note) or CONTAM_SRC2.search(note)):
        r["src_other"] = 1
    for f, rx in ACT.items():
        hit = 0
        for sent in _sentences(note):
            for c in _clauses(sent):
                if (rx.search(c) or (f == "act_other" and ACT_OTHER2.search(c))) and not ACT_NEG.search(c):
                    hit = 1
        r[f] = hit
    return r


def combine(rows: list) -> dict:
    """Combine appearances of one outbreak: 'yes' and indicators if any says so; counts from the largest sample count."""
    rows = [r for r in rows if r]
    out = dict(rows[0])
    yes = [r for r in rows if r["water_sampled"] == "yes"]
    if yes:
        best = max(yes, key=lambda r: (r["n_water_samples"] or -1))
        out.update({k: best[k] for k in ("n_water_samples", "n_unsatisfactory", "test_method", "water_lab_type")})
        out["water_sampled"] = "yes"
        for res in ("any_unsatisfactory", "all_satisfactory", "pending", "no_result_stated"):
            if any(r["water_result"] == res for r in yes):
                out["water_result"] = res
                break
    elif any(r["water_sampled"] == "stated_not_done" for r in rows):
        out["water_sampled"] = "stated_not_done"
    for st in ("positive", "tested_negative", "pending", "not_stated"):
        if any(r["clinical_confirmed"] == st for r in rows):
            out["clinical_confirmed"] = st
            break
    for f in INDICATORS:
        out[f] = max(int(r[f]) for r in rows)
    return out
