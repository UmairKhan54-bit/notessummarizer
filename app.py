import io, os, re, sqlite3, hashlib, hmac, secrets
from datetime import datetime
from collections import Counter
import streamlit as st
from pypdf import PdfReader
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

st.set_page_config(page_title="NoteWise | AI Notes Summarizer", page_icon="📚", layout="wide")
DB_PATH=os.environ.get("NOTES_DB_PATH","notewise.db")
def db():
    c=sqlite3.connect(DB_PATH,check_same_thread=False); c.row_factory=sqlite3.Row; return c
def init_db():
    with db() as c:
        c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE,email TEXT UNIQUE,salt TEXT,pwh TEXT,created TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS docs(id INTEGER PRIMARY KEY,user_id INTEGER,title TEXT,kind TEXT,source TEXT,summary TEXT,points TEXT,keywords TEXT,style TEXT,created TEXT)")
def pw_hash(p,s): return hashlib.pbkdf2_hmac("sha256",p.encode(),s.encode(),240000).hex()
def signup(u,e,p):
    salt=secrets.token_hex(16)
    try:
        with db() as c: c.execute("INSERT INTO users(username,email,salt,pwh,created) VALUES(?,?,?,?,?)",(u.strip(),e.strip().lower(),salt,pw_hash(p,salt),datetime.utcnow().isoformat()))
        return True,"Account created. Please sign in."
    except sqlite3.IntegrityError: return False,"Username or email is already registered."
def login(u,p):
    with db() as c: row=c.execute("SELECT * FROM users WHERE username=? OR email=?",(u.strip(),u.strip().lower())).fetchone()
    if row and hmac.compare_digest(pw_hash(p,row["salt"]),row["pwh"]): return dict(row)
    return None
def extract(upload):
    data=upload.getvalue()
    if len(data)>20*1024*1024: raise ValueError("Maximum upload size is 20 MB.")
    n=upload.name.lower()
    if n.endswith(".pdf"):
        r=PdfReader(io.BytesIO(data))
        if r.is_encrypted: raise ValueError("Password-protected PDFs are not supported.")
        text="\n\n".join(p.extract_text() or "" for p in r.pages); kind="PDF"
    elif n.endswith(".docx"):
        d=Document(io.BytesIO(data)); text="\n".join(p.text for p in d.paragraphs); kind="DOCX"
        for t in d.tables:
            for row in t.rows: text+="\n"+" | ".join(cell.text for cell in row.cells)
    elif n.endswith(".txt"): text=data.decode("utf-8-sig",errors="replace"); kind="TXT"
    else: raise ValueError("Upload a PDF, DOCX or TXT file.")
    text=re.sub(r"[ \t]+"," ",text); text=re.sub(r"\n{3,}","\n\n",text).strip()
    if len(text)<40: raise ValueError("Not enough readable text. Scanned PDFs need OCR, which is not included.")
    return text,kind
def keywords(text,n=12):
    words=re.findall(r"\b[a-zA-Z][a-zA-Z'-]{2,}\b",text.lower())
    return [w for w,c in Counter(w for w in words if w not in ENGLISH_STOP_WORDS).most_common(n)]
def summarize(text,length,style):
    s=[x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9“\"'])",re.sub(r"\s+"," ",text)) if len(x.strip().split())>=5]
    if not s: raise ValueError("Could not identify complete sentences. Try cleaner text.")
    if len(s)>1:
        try:
            m=TfidfVectorizer(stop_words="english",max_features=5000).fit_transform(s)
            scores=cosine_similarity(m).sum(axis=1).A1
        except ValueError: scores=[1]*len(s)
    else: scores=[1]
    n=max(2,min(len(s),round(len(s)*{"Short":.15,"Medium":.25,"Long":.4}[length])))
    chosen=sorted(sorted(range(len(s)),key=lambda i:scores[i],reverse=True)[:n])
    selected=[s[i] for i in chosen]
    if style=="Paragraph": summary=" ".join(selected)
    elif style=="Bullet points": summary="\n".join("• "+x for x in selected)
    else:
        cut=max(1,len(selected)//2)
        summary="## Overview\n"+" ".join(selected[:cut])+"\n\n## Key details\n"+"\n".join("• "+x for x in selected[cut:])
    return summary,selected[:8],keywords(text)
def save(uid,r):
    with db() as c: c.execute("INSERT INTO docs(user_id,title,kind,source,summary,points,keywords,style,created) VALUES(?,?,?,?,?,?,?,?,?)",(uid,r["title"],r["kind"],r["source"],r["summary"],"\n".join(r["points"]),", ".join(r["keywords"]),r["style"],datetime.utcnow().isoformat()))
def pdf_bytes(title,summary,terms):
    b=io.BytesIO(); d=SimpleDocTemplate(b,pagesize=A4,rightMargin=.65*inch,leftMargin=.65*inch)
    stys=getSampleStyleSheet(); story=[Paragraph("NoteWise — Study Summary",stys["Title"]),Spacer(1,12),Paragraph(title.replace("&","&amp;"),stys["Heading2"])]
    for line in summary.splitlines():
        if line.strip():
            x=line.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
            story += [Paragraph(x,stys["Heading3"] if line.startswith("#") else stys["BodyText"]),Spacer(1,6)]
    story.append(Paragraph("Keywords: "+", ".join(terms),stys["Italic"])); d.build(story); return b.getvalue()
init_db()
st.markdown("""<style>.block-container{max-width:1400px;padding-top:1.5rem}.hero{padding:1.5rem 1.8rem;border-radius:18px;background:linear-gradient(120deg,#101827,#294574);color:white;margin-bottom:1rem}.hero h1{color:white;margin:0}.hero p{color:#dbeafe;margin:.4rem 0 0}.metric{background:#f3f6fb;border:1px solid #e2e8f0;padding:1rem;border-radius:13px}</style>""",unsafe_allow_html=True)
def hero(title,sub): st.markdown(f'<div class="hero"><h1>{title}</h1><p>{sub}</p></div>',unsafe_allow_html=True)
if "user" not in st.session_state:
    hero("📚 NoteWise","Turn lengthy documents into clear, structured study notes.")
    a,b=st.columns([1.1,1],gap="large")
    with a:
        st.subheader("Study smarter, not longer.")
        st.write("Upload lecture notes, research articles or study documents. Extract readable text, create concise study notes, identify key terms and save your work.")
        st.markdown("- PDF, DOCX and TXT upload\n- Short, medium and long summaries\n- Structured notes, bullets and paragraphs\n- Key information and keyword extraction\n- PDF, DOCX and TXT export")
        st.info("This academic release uses an explainable extractive NLP baseline. It selects sentences from the source and does not invent new facts.")
    with b:
        t1,t2=st.tabs(["Sign in","Create account"])
        with t1:
            with st.form("login"):
                name=st.text_input("Username or email"); password=st.text_input("Password",type="password")
                go=st.form_submit_button("Sign in",type="primary",use_container_width=True)
            if go:
                u=login(name,password)
                if u: st.session_state.user={"id":u["id"],"username":u["username"]}; st.rerun()
                else: st.error("Incorrect username/email or password.")
        with t2:
            with st.form("signup"):
                un=st.text_input("Username"); em=st.text_input("Email"); p1=st.text_input("Password",type="password"); p2=st.text_input("Confirm password",type="password")
                go=st.form_submit_button("Create account",type="primary",use_container_width=True)
            if go:
                if len(p1)<8 or not un.strip() or not em.strip(): st.error("Complete all fields. Password must be at least 8 characters.")
                elif p1!=p2: st.error("Passwords do not match.")
                else:
                    ok,msg=signup(un,em,p1); (st.success if ok else st.error)(msg)
    st.stop()
user=st.session_state.user
with st.sidebar:
    st.markdown("## 📚 NoteWise"); st.caption("AI Notes Summarizer"); st.divider()
    st.write("Signed in as **"+user["username"]+"**")
    page=st.radio("Workspace",["New summary","My library","About & evaluation"])
    if st.button("Sign out",use_container_width=True): del st.session_state.user; st.rerun()
if page=="New summary":
    hero("Document workspace","Bring your notes in. Get a focused study guide out.")
    x,y,z=st.columns(3)
    x.markdown('<div class="metric"><b>01 · Add source</b><br>Upload or paste text</div>',unsafe_allow_html=True)
    y.markdown('<div class="metric"><b>02 · Summarize</b><br>Choose length and format</div>',unsafe_allow_html=True)
    z.markdown('<div class="metric"><b>03 · Keep & export</b><br>Save your study notes</div>',unsafe_allow_html=True)
    up_tab,paste_tab=st.tabs(["📄 Upload document","✍️ Paste text"])
    source=""; kind="Pasted text"; title="Study notes"
    with up_tab:
        up=st.file_uploader("Choose a document (20 MB maximum)",type=["pdf","docx","txt"])
        if up:
            try:
                source,kind=extract(up); title=os.path.splitext(up.name)[0]
                st.success(f"Extracted {len(source):,} characters from {up.name}.")
                with st.expander("Preview extracted source text",expanded=True): st.text_area("Source preview",source[:12000],height=210,disabled=True)
            except Exception as e: st.error(str(e))
    with paste_tab:
        pasted=st.text_area("Paste lecture notes, article text or study material",height=230)
        if pasted.strip(): source=pasted.strip(); kind="Pasted text"
    title=st.text_input("Document title",value=title)
    c1,c2=st.columns(2)
    length=c1.select_slider("Summary length",["Short","Medium","Long"],value="Medium")
    style=c2.selectbox("Summary format",["Structured notes","Bullet points","Paragraph"])
    if st.button("✨ Generate study summary",type="primary",use_container_width=True,disabled=len(source)<40):
        with st.spinner("Ranking important sentences..."):
            try:
                sm,pts,terms=summarize(source,length,style)
                st.session_state.latest={"title":title,"source":source,"kind":kind,"summary":sm,"points":pts,"keywords":terms,"style":style}
            except Exception as e: st.error(str(e))
    if "latest" in st.session_state:
        r=st.session_state.latest; st.divider(); st.subheader("Your study summary")
        m1,m2,m3=st.columns(3)
        m1.metric("Source words",f"{len(r['source'].split()):,}"); m2.metric("Summary words",f"{len(r['summary'].split()):,}")
        m3.metric("Reduction",f"{max(0,100-int(100*len(r['summary'].split())/max(1,len(r['source'].split()))))}%")
        st.markdown(r["summary"]); st.markdown("### Key terms"); st.write(" · ".join(r["keywords"]))
        with st.expander("Key information extracted"):
            for p in r["points"]: st.write("• "+p)
        with st.expander("Original source"): st.text_area("Source",r["source"],height=180,disabled=True)
        if st.button("💾 Save to my library",type="primary"): save(user["id"],r); st.success("Saved to your account library.")
        st.download_button("⬇️ Download PDF",pdf_bytes(r["title"],r["summary"],r["keywords"]),"notewise_summary.pdf","application/pdf")
        txt=(r["title"]+"\n\n"+r["summary"]+"\n\nKey terms: "+", ".join(r["keywords"]))
        st.download_button("⬇️ Download TXT",txt,"notewise_summary.txt","text/plain")
        d=Document(); d.add_heading(r["title"],0)
        for line in r["summary"].splitlines():
            if line.startswith("#"): d.add_heading(line.lstrip("# "),1)
            elif line.strip(): d.add_paragraph(line.lstrip("• "))
        d.add_heading("Key terms",1); d.add_paragraph(", ".join(r["keywords"]))
        b=io.BytesIO(); d.save(b)
        st.download_button("⬇️ Download DOCX",b.getvalue(),"notewise_summary.docx","application/vnd.openxmlformats-officedocument.wordprocessingml.document")
elif page=="My library":
    hero("My study library","Your saved summaries, organized in one account.")
    with db() as c: docs=c.execute("SELECT * FROM docs WHERE user_id=? ORDER BY id DESC",(user["id"],)).fetchall()
    if not docs: st.info("Your library is empty. Generate a summary and save it here.")
    else:
        st.caption(f"{len(docs)} saved document(s)")
        for d in docs:
            with st.expander(f"📘 {d['title']} · {d['kind']} · {d['created'][:10]}"):
                st.markdown(d["summary"]); st.caption("Keywords: "+d["keywords"])
                st.download_button("Download TXT",(d["title"]+"\n\n"+d["summary"]+"\n\n"+d["points"]).encode(),f"summary_{d['id']}.txt",key=f"dl{d['id']}")
                if st.button("Delete",key=f"del{d['id']}"):
                    with db() as c: c.execute("DELETE FROM docs WHERE id=? AND user_id=?",(d["id"],user["id"]))
                    st.rerun()
else:
    hero("About & evaluation","Project methodology, dataset selection and quality review.")
    st.subheader("Real-world problem")
    st.write("Students have long lecture notes, research articles and study documents and need concise, structured study notes. NoteWise accepts documents, extracts text, summarizes it, highlights key terms and supports saving or exporting.")
    st.subheader("Dataset and document sources")
    st.write("The app processes user-provided permitted lecture documents. For benchmark evaluation, use a documented manageable subset of Hugging Face SciTLDR, a scientific-document summarization dataset. Alternative: arXiv summarization. Record the dataset version, license, sample count and split; do not treat AI-generated summaries as ground truth.")
    st.markdown("[SciTLDR dataset](https://huggingface.co/datasets/allenai/scitldr) · [arXiv summarization](https://huggingface.co/datasets/ccdv/arxiv-summarization)")
    st.subheader("NLP method")
    st.write("This implementation is an extractive baseline: it splits text into sentences, creates TF-IDF vectors, ranks sentences by aggregate cosine similarity, selects a proportion according to the chosen length and restores original order. Frequent non-stopword terms are extracted as keywords.")
    st.info("This version is not a generative Transformer model. It runs without a paid API or large model download and avoids claiming paraphrasing or unsupported fact generation.")
    st.subheader("Human evaluation checklist")
    for q in ["Factual consistency: every point is supported by the source.","Coverage: main ideas and important sections are represented.","Readability: notes are clear and understandable.","Conciseness: repeated or low-value details are reduced.","No unsupported facts are introduced."]: st.checkbox(q,key=q)
    st.subheader("Testing scenarios")
    st.write("Test short and long inputs, each file format, empty/malformed files, encrypted PDFs, oversized uploads, duplicate signup, incorrect login and per-user library isolation.")
    st.subheader("Limitations")
    st.write("Scanned PDFs require OCR (not included); complex tables and equations may not extract perfectly; extractive summaries may miss context. SQLite on Community Cloud is local/ephemeral and is not a durable production database.")
    st.subheader("Technology stack")
    st.write("Python · Streamlit · scikit-learn · PyPDF · python-docx · ReportLab · SQLite")
    st.caption("Academic prototype. Verify study notes against the original source.")
