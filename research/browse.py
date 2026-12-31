"""Generate a static, private search view of the project's Markdown files."""
from html import escape
from pathlib import Path
import re
import json

HERE=Path(__file__).resolve().parent


def inline(text):
    """Render only the inline formatting used by the ledger, escaping all other text."""
    pattern=r"(\[[^\]\n]+\]\([^\)\n]+\)|\*\*.+?\*\*|\x60[^\x60]+\x60|(?<!\*)\*[^*\n]+\*)"
    def part(s):
        link=re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)",s)
        if link:
            label,url=link.groups()
            if re.match(r"^\w+:",url) and not url.startswith("https://"):
                return escape(label)
            if url.startswith("outputs/"):
                url="../"+url
            if url.startswith("research/"):
                url=url[9:]
            key=url.split("#")[-1]
            if re.match(r"e\d+-",key):
                url="#"+key.split("-")[0]
            elif url=="NOTES.md":
                url="#notes"
            elif url=="VALIDATION.md":
                url="#validation"
            target="" if url.startswith("#") else ' target="_blank" rel="noopener noreferrer"'
            return f'<a href="{escape(url)}"{target}>{escape(label)}</a>'
        if s.startswith("**") and s.endswith("**") and len(s)>4:
            return "<strong>"+escape(s[2:-2])+"</strong>"
        if s.startswith("*") and s.endswith("*") and len(s)>2:
            return "<em>"+escape(s[1:-1])+"</em>"
        if s.startswith(chr(96)) and s.endswith(chr(96)) and len(s)>2:
            return "<code>"+escape(s[1:-1])+"</code>"
        return escape(s)
    return "".join(part(s) for s in re.split(pattern,text))


def article(md):
    parts=[]
    for block in md.strip().split("\n\n"):
        lines=block.splitlines()
        if not lines:
            continue
        if block.startswith("|"):
            parts.append('<div class="scroll"><table>')
            for i,row in enumerate(lines):
                if i==1:
                    continue
                cell="th" if i==0 else "td"
                parts.append("<tr>"+"".join(f"<{cell}>{inline(x.strip())}</{cell}>"
                    for x in row.strip().strip("|").split("|"))+"</tr>")
            parts.append("</table></div>")
        elif block.startswith("- "):
            parts.append("<ul>"+"".join(f"<li>{inline(x[2:])}</li>" for x in lines)+"</ul>")
        elif block.startswith("#"):
            level=min(4,len(block)-len(block.lstrip("#"))+1)
            parts.append(f"<h{level}>{inline(block.lstrip('# '))}</h{level}>")
        else:
            parts.append("<p>"+"<br>".join(inline(x) for x in lines)+"</p>")
    return "".join(parts)


def build(log,entries,notes,validation,aliases,keywords):
    groups={}
    group=""
    for line in log.split("## Keeping this log current")[0].splitlines():
        if line.startswith("## "):
            group=line[3:]
        if re.match(r"### E\d+ ",line):
            groups[int(line.split()[1][1:])]=group
    sections=list(dict.fromkeys(groups.values()))
    counts=[sum(k==section for k in groups.values()) for section in sections]
    rows=[]
    for i,(title,body) in entries.items():
        scope,front,*extra,links=body.split("\n\n")
        followups="".join("<p>"+inline(part.strip())+"</p>"for part in extra if part.strip())
        _before,question,p=front.split("**",2)
        g=sections.index(groups[i])
        rows.append(f"""<details class="row" id="e{i:02}" data-set="{g}" data-terms="{escape(keywords(i))}">
<summary><span class="id">E{i:02}</span><span class="topic">{escape(title)}</span>
<span class="question">{escape(question)}</span><span class="arrow" aria-hidden="true"></span></summary>
<div class="detail"><div class="eyebrow">{escape(scope.strip('*'))}</div>
<p>{inline(p.strip())}</p>{followups}<div class="links">{inline(links.strip())}</div></div></details>""")
    nav="".join(f'<button data-set="{i}"><span>{escape(s)}</span><b>{counts[i]}</b></button>'
                for i,s in enumerate(sections))
    review=log.split("**Last reviewed ")[1].split(" ·")[0]
    intro=log.split("**Are we going in circles?** ")[1].split("\n\n")[0]
    substitutions={"REVIEW":escape(review),"TOTAL":str(len(entries)),"NAV":nav,"ITEMS":"\n".join(rows),
                   "NOTES":article(notes),"VALIDATION":article(validation),"SUMMARY":inline(intro),
                   "ALIASES":json.dumps(aliases,ensure_ascii=False).replace("<",r"\u003c")}
    page=(HERE/"browse.template.html").read_text(encoding="utf-8-sig")
    return re.sub(r"@@([A-Z]+)@@",lambda m:substitutions[m.group(1)],page)
