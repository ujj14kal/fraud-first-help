"""Chat demo: first-response help for online fraud in India, in Hinglish, Hindi and English.

On the Space: loads the base gpt-oss 20B and merges the LoRA adapter trained with Adaption AutoScientist.
LLM_URL   Optional OpenAI-compatible server (e.g. llama-server with the adapter) used instead, for testing.
"""
import json, os, urllib.request
from pathlib import Path
from helpers import CRISIS_LEADS, LANGS, SEP, TEXT, build_messages, final_answer, needs_crisis_help, plain
from complaint import UI, first_user_message, kind_choices, make_complaint, method_choices, whatsapp_link
from extras import X, check_prefill, complaint_file
from guides import NAV, page_md

import spaces
import gradio as gr

BASE_ID = os.environ.get("BASE_ID", "unsloth/gpt-oss-20b-BF16")  # same weights as the bf16 base Adaption trained on
ADAPTER = os.environ.get("ADAPTER", str(Path(__file__).parent / "gptoss_3lang"))
MODEL_ID = os.environ.get("MODEL_ID", "")  # name sent to LLM_URL, if any
LLM_URL = os.environ.get("LLM_URL", "")
TURNS = 8  # earlier messages kept as context
MAX_TOKENS = 800

if not LLM_URL:
    from threading import Thread
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer
    tok = AutoTokenizer.from_pretrained(ADAPTER)
    base = AutoModelForCausalLM.from_pretrained(BASE_ID, dtype=torch.bfloat16)
    model = PeftModel.from_pretrained(base, ADAPTER, torch_device="cpu").merge_and_unload().eval().to("cuda")


@spaces.GPU(duration=45)
def from_model(messages):
    inputs = tok.apply_chat_template(messages, add_generation_prompt=True, enable_thinking=False, reasoning_effort="low",
                                     return_tensors="pt", return_dict=True).to(model.device)
    stream = TextIteratorStreamer(tok, skip_prompt=True, skip_special_tokens=False, timeout=40)
    Thread(target=model.generate, kwargs=dict(**inputs, streamer=stream, max_new_tokens=MAX_TOKENS, do_sample=False)).start()
    text = ""
    for piece in stream:
        text += piece
        yield text


def from_server(messages):
    body = {"model": MODEL_ID, "messages": messages, "temperature": 0, "max_tokens": MAX_TOKENS, "stream": True,
            "chat_template_kwargs": {"reasoning_effort": "low"}}
    req = urllib.request.Request(LLM_URL.rstrip("/") + "/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    text = ""
    with urllib.request.urlopen(req, timeout=300) as r:
        for line in r:
            line = line.decode().strip()
            if line.startswith("data: ") and line != "data: [DONE]":
                choices = json.loads(line[6:]).get("choices") or [{}]
                text += choices[0].get("delta", {}).get("content") or ""
                yield text


def reply(message, history, lang="en"):
    """Stream the answer text. The page language only picks our own fixed text; the model sees no instructions."""
    messages = build_messages(message, history, TURNS)
    lead = CRISIS_LEADS[lang] if needs_crisis_help(message) else ""
    yield lead + TEXT[lang]["wait"]  # shown until the first words arrive (the GPU may be waking up)
    answer = ""
    try:
        for text in (from_server if LLM_URL else from_model)(messages):
            new = final_answer(text)
            if new and new != answer:
                answer = new
                yield lead + answer
    except Exception as e:
        print("generation failed:", repr(e))
        if not answer and "quota" in repr(e).lower():  # ZeroGPU gives each visitor a daily limit
            yield lead + TEXT[lang]["quota"]
            return
    if not answer:
        yield lead + TEXT[lang]["fallback"]


# ---------- page ----------
# Chat-first layout: slim top bar, a centred welcome with suggestions, then the conversation and one composer.
# No vh units: on Spaces the page sits in an iframe that grows with its content, so vh would keep growing too.

SHIELD = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" '
          'stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v5c0 4.5-3 8.5-7 10-4-1.5-7-5.5-7-10V6l7-3z"/>'
          '<path d="M9 12l2 2 4-4"/></svg>')
PHONE = ('<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" '
         'stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 '
         '19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 '
         '9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>')


WA = ('<svg viewBox="0 0 24 24" width="15" height="15" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.7 14.9L2 22l5.2-1.3A10 '
      '10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3.1.8.8-3-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1'
      '-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0'
      '-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1'
      '-.3-.2-.5-.3z"/></svg>')


def share_html(history, lang):
    last = next((m for m in reversed(history or []) if m.get("role") == "assistant"), None)
    if not last:
        return ""
    return (f'<a id="wa" href="{whatsapp_link(plain(last["content"]), lang, SEP)}" target="_blank" rel="noopener">'
            f'{WA}<span>{UI[lang]["share"]}</span></a>')


BRAND = f'<div id="brand"><span class="mark">{SHIELD}</span><span>Fraud First Help</span></div>'


def topbar(lang):
    """The two emergency numbers, shown at the bottom of the sidebar (top of the page on phones)."""
    t = TEXT[lang]
    return f"""<div id="bar"><p class="sect">{X[lang]['nav_help']}</p><div class="calls">
<a class="call money" href="tel:1930" title="{t['money_sub']}">{PHONE}<span class="lbl">{t['money']}</span><b>1930</b></a>
<a class="call danger" href="tel:112" title="{t['danger_sub']}">{PHONE}<span class="lbl">{t['danger']}</span><b>112</b></a></div></div>"""


def sect(lang, key):
    return f'<p class="sect">{NAV[lang][key]}</p>'


def welcome(lang):
    t = TEXT[lang]
    head, _, rest = t["empty"].partition("\n\n")
    return f'<div id="hello"><h1>{head.strip("*")}</h1><p>{t["tagline"]}</p></div>'


def note(lang):
    return f'<p id="note">{TEXT[lang]["note"]}</p>'


def panel_head(lang):
    u = UI[lang]
    return f'<div id="chead"><h2>{u["title"]}</h2><p>{u["intro"]}</p><p class="priv">{u["privacy"]}</p></div>'


def switch_language(lang, history, info_kind="contacts"):
    t, u, x, n = TEXT[lang], UI[lang], X[lang], NAV[lang]
    return (topbar(lang), welcome(lang), note(lang), gr.update(placeholder=t["placeholder"]),
            gr.update(value=t["new"]), *[gr.update(value=e) for e in t["examples"]],
            gr.update(value=u["speak"]), gr.update(value=u["file"]), share_html(history, lang), gr.update(value=n["file"]),
            panel_head(lang), gr.update(value=u["back"]), gr.update(value=u["make"]),
            gr.update(label=u["kind"], choices=kind_choices(lang)), gr.update(label=u["amount"], placeholder=u["amount_ph"]),
            gr.update(label=u["when"], placeholder=u["when_ph"]), gr.update(label=u["method"], choices=method_choices(lang)),
            gr.update(label=u["txn"], placeholder=u["txn_ph"]), gr.update(label=u["scammer"], placeholder=u["scammer_ph"]),
            gr.update(label=u["story"]), gr.update(label=u["out"]),
            gr.update(value=x["listen"]), gr.update(value=n["contacts"]), gr.update(value=x["contacts"]),
            gr.update(value=n["check"]), page_md(info_kind, lang), gr.update(value=x["close"]), gr.update(label=x["download"]),
            gr.update(value=n["scams"]), gr.update(value=n["big"]), sect(lang, "guides"), sect(lang, "directory"), sect(lang, "about_sect"),
            gr.update(value=n["firsthour"]), gr.update(value=n["protect"]), gr.update(value=n["about"]))


def add_user(message, history, lang="en"):
    message = (message or "").strip()
    if not message:
        return gr.update(), gr.update(), gr.update()
    return gr.update(value="", placeholder=TEXT[lang]["placeholder"]), gr.update(value=history + [{"role": "user", "content": message}], visible=True), gr.update(visible=False)


def answer(history, lang):
    if not history or history[-1]["role"] != "user":
        yield history
        return
    message = plain(history[-1]["content"])
    for text in reply(message, history[:-1], lang):
        yield history + [{"role": "assistant", "content": text}]


def after_answer(history, lang):
    return gr.update(visible=True), share_html(history, lang)


def new_chat():
    return (gr.update(value=[], visible=False), "", gr.update(visible=True), gr.update(visible=False),
            gr.update(visible=False), gr.update(visible=True), False)


def reset_on_switch(history, panel_open):
    """A new language starts a new chat: the model follows the language of earlier turns, not the page setting."""
    if not history:
        return gr.update(), gr.update(), gr.update()
    return gr.update(value=[], visible=False), gr.update(visible=False), gr.update(visible=not panel_open)


def open_complaint(history, story):
    """Show the complaint form in place of the chat; start 'what happened' from the person's first message."""
    return (gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), gr.update(visible=False),
            gr.update(visible=False), story or first_user_message(history), True)


def close_complaint(history):
    talked = bool(history)
    return (gr.update(visible=False), gr.update(visible=talked), gr.update(visible=talked), gr.update(visible=not talked),
            gr.update(visible=True), False)


def build_complaint(lang, kind, amount, when, method, txn, scammer, story):
    warning, text, steps = make_complaint(lang, kind, amount, when, method, txn, scammer, story)
    return (gr.update(value=warning, visible=bool(warning)), gr.update(value=text, visible=True), gr.update(value=steps, visible=True),
            gr.update(value=complaint_file(text, steps), visible=True))


def open_info(kind, lang):
    return (gr.update(visible=True), gr.update(visible=False), gr.update(visible=False), gr.update(visible=False), gr.update(visible=False),
            True, page_md(kind, lang), kind)


def close_contacts(history):
    talked = bool(history)
    return (gr.update(visible=False), gr.update(visible=talked), gr.update(visible=talked), gr.update(visible=not talked),
            gr.update(visible=True), False)


def start_check(current, lang):
    return gr.update(value=check_prefill(current, lang), placeholder=X[lang]["check_ph"])


# Voice typing uses the browser's own speech recognition (Chrome, Edge, Safari); nothing runs on our GPU.
MIC_JS = """async (cur, lang) => {
  const MSG = %s;
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  const btn = document.getElementById('mic'), ta = document.querySelector('#box textarea');
  if (!SR) { if (ta) ta.placeholder = MSG[lang].none; return cur; }
  if (window._ffhRec) { window._ffhRec.stop(); return cur; }
  const rec = new SR();
  rec.lang = lang === 'hi' ? 'hi-IN' : 'en-IN';
  rec.interimResults = false; rec.maxAlternatives = 1;
  window._ffhRec = rec; if (btn) btn.classList.add('listening');
  const said = await new Promise(resolve => {
    let text = '';
    rec.onresult = e => { text = Array.from(e.results).map(r => r[0].transcript).join(' '); };
    rec.onerror = e => { if (ta && (e.error === 'not-allowed' || e.error === 'service-not-allowed')) ta.placeholder = MSG[lang].denied; };
    rec.onend = () => resolve(text);
    try { rec.start(); } catch (err) { resolve(''); }
  });
  window._ffhRec = null; if (btn) btn.classList.remove('listening');
  return said ? ((cur && cur.trim() ? cur.trim() + ' ' : '') + said.trim()) : cur;
}""" % json.dumps({k: {"none": v["mic_none"], "denied": v["mic_denied"]} for k, v in UI.items()}, ensure_ascii=False)

# Read the latest answer aloud with the browser's own voices; press again to stop. Nothing runs on our GPU.
LISTEN_JS = """(lang) => {
  const MSG = %s;
  const ss = window.speechSynthesis, btn = document.getElementById('listen');
  if (!ss || !window.SpeechSynthesisUtterance) { if (btn) btn.title = MSG[lang]; return; }
  if (ss.speaking) { ss.cancel(); if (btn) btn.classList.remove('speaking'); return; }
  const bots = document.querySelectorAll('#chat .message.bot, #chat [data-testid="bot"]');
  if (!bots.length) return;
  const text = bots[bots.length - 1].innerText.replace(/https?:\\/\\/\\S+/g, '').trim();
  const code = lang === 'hi' ? 'hi-IN' : 'en-IN';
  const voices = ss.getVoices();
  const voice = voices.find(v => v.lang === code) || voices.find(v => v.lang && v.lang.startsWith(code.slice(0, 2)));
  // Long answers are read sentence by sentence: some browsers stop one long utterance after about 15 seconds.
  const parts = text.split(/(?<=[.!?\u0964])\\s+|\\n+/).filter(p => p.trim());
  if (btn) btn.classList.add('speaking');
  parts.forEach((p, i) => {
    const u = new SpeechSynthesisUtterance(p);
    u.lang = code; if (voice) u.voice = voice; u.rate = 0.95;
    if (i === parts.length - 1) u.onend = u.onerror = () => btn && btn.classList.remove('speaking');
    ss.speak(u);
  });
}""" % json.dumps({k: v["voice_none"] for k, v in X.items()}, ensure_ascii=False)
STOP_SPEECH_JS = "() => { if (window.speechSynthesis) window.speechSynthesis.cancel(); const b = document.getElementById('listen'); if (b) b.classList.remove('speaking'); }"
# Larger text for older eyes; remembered on this device.
BIG_JS = "() => { const on = document.body.classList.toggle('ffh-big'); try { localStorage.setItem('ffh-big', on ? '1' : ''); } catch (e) {} }"
LOAD_JS = """() => {
  try { if (localStorage.getItem('ffh-big')) document.body.classList.add('ffh-big'); } catch (e) {}
  document.addEventListener('click', (e) => {
    const b = e.target.closest('#side .navb, #closecontacts, #contacts2, #direct, #file, #back');
    if (!b || b.id === 'big') return;
    document.querySelectorAll('#side .navb.active').forEach((x) => x.classList.remove('active'));
    if (b.matches('#side .navb') && b.id !== 'new') b.classList.add('active');
    if (b.id === 'contacts2') document.getElementById('contactsbtn')?.classList.add('active');
    if (b.matches('#side .navb')) window.scrollTo({top: 0});
  });
}"""
FOCUS_JS = "() => { const ta = document.querySelector('#box textarea'); if (ta) { ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length); } }"

SCROLL_JS = "() => { const el = document.getElementById('c_out'); if (el) el.scrollIntoView({behavior: 'smooth', block: 'start'}); }"


ACCENT = "#2f6f68"
from urllib.parse import quote


def icon(inner):
    """CSS mask for a line icon (24px grid, stroke drawn in the text colour)."""
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.8' "
           f"stroke-linecap='round' stroke-linejoin='round'>{inner}</svg>")
    url = 'url("data:image/svg+xml,' + quote(svg, safe="=:/'' ") + '") center / contain no-repeat'
    return f"-webkit-mask: {url}; mask: {url}"


ICONS = {
    "new": "<path d='M12 5v14M5 12h14'/>",
    "checkbtn": "<circle cx='11' cy='11' r='7'/><path d='m20 20-3.5-3.5'/>",
    "direct": "<path d='M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z'/><path d='M14 3v6h6M8 13h8M8 17h6'/>",
    "contactsbtn": "<path d='M3 21h18M5 21V10M9.5 21V10M14.5 21V10M19 21V10M2 10l10-6 10 6z'/>",
    "contacts2": "<path d='M3 21h18M5 21V10M9.5 21V10M14.5 21V10M19 21V10M2 10l10-6 10 6z'/>",
    "scamsbtn": "<path d='M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2zM22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z'/>",
    "big": "<path d='M4 7V5h10v2M9 5v14M7 19h4M14 12v-1h7v1M17.5 11v8M16 19h3'/>",
    "listen": "<path d='M11 5 6 9H2v6h4l5 4z'/><path d='M15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14'/>",
    "firsthourbtn": "<circle cx='12' cy='13' r='8'/><path d='M12 9v4l2.5 2.5M10 2h4'/>",
    "protectbtn": "<path d='M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z'/><path d='m9 12 2 2 4-4'/>",
    "aboutbtn": "<circle cx='12' cy='12' r='9'/><path d='M12 11v5M12 8h.01'/>",
}
# Small icons on the four example cards: money lost, live threat, suspicious SMS, job offer.
EXAMPLE_ICONS = [
    "<rect x='2' y='6' width='20' height='13' rx='2'/><path d='M2 10h20M6 15h4'/>",
    "<path d='M15 10l5-3v10l-5-3z'/><rect x='2' y='6' width='13' height='12' rx='2'/>",
    "<path d='M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z'/>",
    "<rect x='3' y='7' width='18' height='13' rx='2'/><path d='M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2'/>",
]
ICON_CSS = "\n".join(f"#{k}::before {{content: ''; flex: 0 0 auto; width: 17px; height: 17px; background: currentColor; {icon(v)}}}"
                     for k, v in ICONS.items()) + "\n" + "\n".join(
    f"#examples button:nth-of-type({i})::before {{{icon(v)}}}" for i, v in enumerate(EXAMPLE_ICONS, 1))
CSS = f"""
footer {{display: none !important}}
.gradio-container {{max-width: none !important; margin: 0 !important; padding: 0 !important}}
main, .main, .wrap.main {{gap: 0 !important}}
#barbox {{padding: 12px 0 10px;
  border-bottom: 1px solid var(--border-color-primary)}}
#barrow {{align-items: center; gap: 10px; flex-wrap: nowrap}}
#barbox > div, #barrow > div {{min-width: 0}}
#barrow > div:first-child {{flex: 1 1 auto !important}}
#barrow .html-container, #barrow .prose, #barrow .prose > div {{width: 100% !important; max-width: none !important}}
#bar {{display: flex; align-items: center; justify-content: space-between; gap: 10px}}
#bar .brand {{display: flex; align-items: center; gap: 9px; font-weight: 650; font-size: 1.02rem; letter-spacing: -.01em; white-space: nowrap}}
#bar .mark {{display: grid; place-items: center; width: 30px; height: 30px; border-radius: 9px; color: #fff; background: {ACCENT}}}
#bar .calls {{display: flex; gap: 6px}}
#bar .call {{display: inline-flex; align-items: center; gap: 6px; padding: 5px 11px; border-radius: 999px; font-size: .84rem;
  text-decoration: none !important; color: var(--body-text-color) !important; border: 1px solid var(--border-color-primary);
  transition: background .15s, border-color .15s; white-space: nowrap}}
#bar .call b {{font-variant-numeric: tabular-nums; letter-spacing: .02em}}
#bar .money svg, #bar .money b {{color: #b0493f}} #bar .danger svg, #bar .danger b {{color: #3f5f86}}
.dark #bar .money svg, .dark #bar .money b {{color: #e8928a}} .dark #bar .danger svg, .dark #bar .danger b {{color: #93b3dc}}
#bar .money:hover {{background: color-mix(in srgb, #b0493f 8%, transparent); border-color: color-mix(in srgb, #b0493f 40%, transparent)}}
#bar .danger:hover {{background: color-mix(in srgb, #3f5f86 8%, transparent); border-color: color-mix(in srgb, #3f5f86 40%, transparent)}}
#lang {{flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; padding: 0 !important; border: 0 !important;
  background: transparent !important; box-shadow: none !important; overflow: visible !important}}
#lang .wrap {{display: inline-flex !important; flex-wrap: nowrap; gap: 0 !important; padding: 3px; border-radius: 999px;
  background: var(--background-fill-secondary); border: 1px solid var(--border-color-primary)}}
#lang label {{border: 0 !important; background: transparent !important; box-shadow: none !important; border-radius: 999px !important;
  padding: 4px 11px !important; margin: 0 !important; font-size: .82rem; cursor: pointer; white-space: nowrap;
  color: color-mix(in srgb, var(--body-text-color) 62%, transparent) !important}}
#lang label input {{display: none}}
#lang label.selected {{background: var(--background-fill-primary) !important; color: var(--body-text-color) !important; font-weight: 600;
  box-shadow: 0 1px 2px rgba(0,0,0,.12) !important}}
#welcome {{padding: 96px 0 28px}}
#hello {{text-align: center}}
#hello h1 {{font-size: clamp(1.7rem, 4vw, 2.2rem); font-weight: 600; letter-spacing: -.02em; margin: 0 0 10px}}
#hello p {{max-width: 520px; margin: 0 auto; color: color-mix(in srgb, var(--body-text-color) 68%, transparent); font-size: 1rem; line-height: 1.55}}
#examples {{display: grid !important; grid-template-columns: 1fr 1fr; gap: 12px; margin-top: 40px}}
#examples button {{display: flex !important; flex-direction: column; align-items: flex-start !important; gap: 10px}}
#examples button::before {{content: ''; width: 18px; height: 18px; background: {ACCENT}}}
.dark #examples button::before {{background: #7cbcb3}}
#examples button {{background: transparent !important; border: 1px solid var(--border-color-primary) !important; box-shadow: none !important;
  color: var(--body-text-color) !important; justify-content: flex-start; text-align: left; white-space: normal; font-weight: 400;
  line-height: 1.5; padding: 16px 18px; border-radius: 16px; min-height: 104px; font-size: .92rem; transition: background .15s, border-color .15s}}
#examples button:hover {{background: color-mix(in srgb, var(--body-text-color) 5%, transparent) !important}}
#chat {{border: 0 !important; background: transparent !important; box-shadow: none !important; padding-top: 8px}}
#chat .message-row {{padding: 0 !important}}
#chat .bot, #chat .message.bot {{background: transparent !important; border: 0 !important; box-shadow: none !important; padding-left: 0 !important}}
#chat .bubble-wrap {{background: transparent !important}}
#chat .message.user {{background: color-mix(in srgb, var(--body-text-color) 8%, transparent) !important; border: 0 !important;
  border-radius: 18px !important; padding: 10px 16px !important}}
#chat .bot, #chat .user {{font-size: 1rem; line-height: 1.6}}
#composerbox {{padding: 28px 0 36px}}
#composer {{align-items: flex-end; gap: 6px; padding: 6px 6px 6px 14px; border-radius: 26px; flex-wrap: nowrap;
  border: 1px solid var(--border-color-primary); background: var(--background-fill-primary); box-shadow: 0 2px 10px rgba(0,0,0,.06)}}
#composer:focus-within {{border-color: color-mix(in srgb, {ACCENT} 55%, var(--border-color-primary))}}
#box, #box textarea {{border: 0 !important; box-shadow: none !important; background: transparent !important}}
#box textarea {{font-size: 1rem; padding: 9px 0 !important; resize: none}}
#send {{flex: 0 0 auto !important; width: 40px !important; min-width: 40px !important; height: 40px; padding: 0 !important; border-radius: 50% !important;
  font-size: 1.15rem; font-weight: 700; background: {ACCENT} !important; color: #fff !important; border: 0 !important}}
#foot {{align-items: center; justify-content: center; gap: 10px; flex-wrap: nowrap; margin-top: 16px}}
#tools {{justify-content: flex-start; flex-wrap: wrap; gap: 8px; margin-top: 12px; padding-left: 4px}}
#tools > button {{flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; display: inline-flex !important; align-items: center; gap: 7px;
  padding: 7px 14px !important; border-radius: 999px !important; font-size: .86rem !important; font-weight: 500;
  background: transparent !important; border: 1px solid var(--border-color-primary) !important; box-shadow: none !important;
  color: color-mix(in srgb, var(--body-text-color) 85%, transparent) !important; transition: background .15s}}
#tools > button:hover {{background: color-mix(in srgb, var(--body-text-color) 6%, transparent) !important}}
#foot > div {{min-width: 0}}
#note {{font-size: .76rem; line-height: 1.45; color: color-mix(in srgb, var(--body-text-color) 62%, transparent); margin: 0; text-align: center}}
#new {{flex: 0 0 auto !important; min-width: 0 !important; border-radius: 999px !important; font-size: .8rem; white-space: nowrap;
  background: transparent !important; border: 1px solid var(--border-color-primary) !important; box-shadow: none !important}}
#mic {{flex: 0 0 auto !important; width: 40px !important; min-width: 40px !important; height: 40px; padding: 0 !important;
  border-radius: 50% !important; font-size: 0 !important; background: transparent !important; border: 0 !important; box-shadow: none !important;
  color: color-mix(in srgb, var(--body-text-color) 60%, transparent) !important}}
#mic::before {{content: ""; width: 20px; height: 20px; background: currentColor;
  -webkit-mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='9' y='2' width='6' height='12' rx='3'/%3E%3Cpath d='M5 10a7 7 0 0 0 14 0M12 17v4M8 21h8'/%3E%3C/svg%3E") center / contain no-repeat; mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='9' y='2' width='6' height='12' rx='3'/%3E%3Cpath d='M5 10a7 7 0 0 0 14 0M12 17v4M8 21h8'/%3E%3C/svg%3E") center / contain no-repeat}}
#mic:hover {{background: color-mix(in srgb, var(--body-text-color) 6%, transparent) !important}}
#mic.listening {{color: #b0493f !important; background: color-mix(in srgb, #b0493f 12%, transparent) !important; animation: ffhpulse 1.2s infinite}}
@keyframes ffhpulse {{0%, 100% {{box-shadow: 0 0 0 0 rgba(176,73,63,.35)}} 50% {{box-shadow: 0 0 0 7px rgba(176,73,63,0)}}}}
#actions {{gap: 8px; flex-wrap: wrap; padding: 2px 0 4px; align-items: center}}
#actions > div {{flex: 0 0 auto !important; width: auto !important; min-width: 0 !important}}
#file, #wa {{display: inline-flex; align-items: center; gap: 6px; padding: 6px 13px !important; border-radius: 999px !important;
  font-size: .85rem !important; font-weight: 500; line-height: 1.3; text-decoration: none !important; white-space: nowrap;
  border: 1px solid var(--border-color-primary) !important; box-shadow: none !important; transition: background .15s}}
#file {{flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; color: #fff !important; background: {ACCENT} !important;
  border-color: {ACCENT} !important}}
#file:hover {{filter: brightness(1.08)}}
#wa {{color: var(--body-text-color) !important; background: transparent}}
#wa svg {{color: #1f8f4e}}
#wa:hover {{background: color-mix(in srgb, #1f8f4e 8%, transparent)}}
#listen, #contacts2 {{flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; padding: 6px 13px !important;
  border-radius: 999px !important; font-size: .85rem !important; font-weight: 500; background: transparent !important;
  border: 1px solid var(--border-color-primary) !important; box-shadow: none !important; color: var(--body-text-color) !important}}
#listen.speaking {{color: {ACCENT} !important; border-color: {ACCENT} !important; background: color-mix(in srgb, {ACCENT} 8%, transparent) !important}}
#listen:hover, #contacts2:hover {{background: color-mix(in srgb, var(--body-text-color) 5%, transparent) !important}}
#contactspanel {{padding: 40px 0 48px; gap: 18px}}
#closecontacts {{align-self: flex-start; flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; border-radius: 999px !important;
  font-size: .8rem; background: transparent !important; border: 1px solid var(--border-color-primary) !important; box-shadow: none !important}}
#contacts {{font-size: .95rem; line-height: 1.65}}
#contacts h1 {{font-size: 1.9rem; font-weight: 650; letter-spacing: -.02em; margin: 0 0 8px; line-height: 1.25}}
#contacts h1 + p {{font-size: 1.02rem; color: color-mix(in srgb, var(--body-text-color) 70%, transparent); margin: 0 0 22px; max-width: 680px}}
#contacts h2 {{font-size: 1.12rem; font-weight: 650; margin: 30px 0 10px; letter-spacing: -.01em}}
#contacts blockquote {{margin: 0 0 18px; padding: 12px 16px; border: 1px solid color-mix(in srgb, #b0493f 35%, transparent) !important;
  border-left: 3px solid #b0493f !important; border-radius: 10px; background: color-mix(in srgb, #b0493f 7%, transparent); font-style: normal}}
#contacts blockquote p {{margin: 0}}
#contacts blockquote + blockquote {{border-color: var(--border-color-primary) !important; border-left-color: {ACCENT} !important;
  background: color-mix(in srgb, {ACCENT} 6%, transparent)}}
#contacts table {{width: 100%; border-collapse: separate !important; border-spacing: 0; margin: 6px 0 8px; font-size: .9rem; padding: 0 !important;
  border: 1px solid var(--border-color-primary) !important; border-radius: 12px; overflow: hidden}}
#contacts th {{text-align: left; font-weight: 600; font-size: .78rem; letter-spacing: .04em; text-transform: uppercase; padding: 10px 14px !important;
  background: var(--background-fill-secondary) !important; color: color-mix(in srgb, var(--body-text-color) 65%, transparent);
  border: 0 !important; border-bottom: 1px solid var(--border-color-primary) !important}}
#contacts td {{padding: 12px 14px !important; vertical-align: top; border: 0 !important; border-bottom: 1px solid var(--border-color-primary) !important;
  background: transparent !important; line-height: 1.55}}
#contacts tr:last-child td {{border-bottom: 0 !important}}
#contacts tbody tr:hover td {{background: color-mix(in srgb, var(--body-text-color) 3%, transparent) !important}}
#contacts td:first-child {{width: 28%}}
#contacts a {{color: {ACCENT}; text-decoration: none; font-weight: 500}}
.dark #contacts a {{color: #7cbcb3}}
#contacts a:hover {{text-decoration: underline}}
#contacts ul {{padding-left: 18px}} #contacts li {{margin: 4px 0}}
#download {{align-self: flex-start; width: auto !important; border-radius: 12px !important}}
.ffh-big #chat .bot, .ffh-big #chat .user {{font-size: 1.28rem !important; line-height: 1.65 !important}}
.ffh-big #box textarea {{font-size: 1.22rem !important}}
.ffh-big #contacts, .ffh-big #c_steps, .ffh-big #hello p, .ffh-big #examples button {{font-size: 1.15rem !important}}
.ffh-big #cform input, .ffh-big #cform textarea, .ffh-big #c_out textarea {{font-size: 1.12rem !important}}
.ffh-big #actions button, .ffh-big #wa, .ffh-big #tools button {{font-size: 1rem !important}}
.ffh-big #contacts table {{font-size: 1.08rem}}

#cpanel {{padding: 18px 0 8px; gap: 12px}}
#ctop {{align-items: flex-start; justify-content: space-between; gap: 10px; flex-wrap: nowrap}}
#ctop > div {{min-width: 0}}
#ctop > div:first-child {{flex: 1 1 auto !important}}
#ctop .html-container, #ctop .prose, #ctop .prose > div {{width: 100% !important; max-width: none !important}}
#chead h2 {{font-size: 1.35rem; font-weight: 600; letter-spacing: -.01em; margin: 0 0 6px}}
#chead p {{margin: 0 0 4px; font-size: .92rem; line-height: 1.5; color: color-mix(in srgb, var(--body-text-color) 72%, transparent)}}
#chead .priv {{font-size: .8rem; font-weight: 600; color: #b0493f}}
.dark #chead .priv {{color: #e8928a}}
#back {{flex: 0 0 auto !important; min-width: 0 !important; border-radius: 999px !important; font-size: .8rem; white-space: nowrap;
  background: transparent !important; border: 1px solid var(--border-color-primary) !important; box-shadow: none !important}}
#cform {{gap: 10px}}
#make {{background: {ACCENT} !important; color: #fff !important; border: 0 !important; border-radius: 12px !important; font-weight: 600}}
#c_warn p {{margin: 0; padding: 10px 12px; border-radius: 10px; font-size: .9rem; background: color-mix(in srgb, #b0493f 10%, transparent)}}
#c_steps {{font-size: .95rem; line-height: 1.6}}
#c_steps blockquote {{margin: 6px 0 14px; padding: 10px 14px; border-left: 3px solid {ACCENT};
  background: color-mix(in srgb, {ACCENT} 7%, transparent); border-radius: 0 10px 10px 0}}
/* ---------- app shell: sidebar + main, full width ---------- */
.gradio-container .main.app, .gradio-container .main.fillable {{padding: 0 !important; max-width: none !important; margin: 0 !important}}
#shell {{gap: 0 !important; flex-wrap: nowrap; align-items: stretch; min-height: 900px}}
#side #bar {{display: block}}
#side {{flex: 0 0 256px !important; width: 256px !important; max-width: 256px !important; padding: 14px 10px 16px !important; gap: 4px !important;
  background: var(--background-fill-secondary); border-right: 1px solid var(--border-color-primary); justify-content: space-between}}
#side > div {{min-width: 0}}
#brand {{display: flex; align-items: center; gap: 9px; font-weight: 650; font-size: 1rem; letter-spacing: -.01em; padding: 4px 8px 14px}}
#brand .mark {{display: grid; place-items: center; width: 28px; height: 28px; border-radius: 8px; color: #fff; background: {ACCENT}}}
#nav {{gap: 1px !important}}
#side .navb {{display: flex !important; align-items: center; justify-content: flex-start !important; gap: 11px; width: 100% !important;
  min-width: 0 !important; margin: 0 !important; padding: 8px 10px !important; border-radius: 8px !important; border: 0 !important;
  box-shadow: none !important; background: transparent !important; color: var(--body-text-color) !important; font-size: .93rem !important;
  font-weight: 450 !important; text-align: left; text-decoration: none !important; white-space: nowrap}}
#side .navb:hover {{background: color-mix(in srgb, var(--body-text-color) 7%, transparent) !important}}
#side .navb.active {{background: color-mix(in srgb, var(--body-text-color) 10%, transparent) !important; font-weight: 550 !important}}
.ffh-big #side #big {{background: color-mix(in srgb, {ACCENT} 14%, transparent) !important; color: var(--body-text-color) !important}}
.sect {{margin: 14px 10px 4px !important; font-size: .72rem !important; font-weight: 600; letter-spacing: .06em; text-transform: uppercase;
  color: color-mix(in srgb, var(--body-text-color) 50%, transparent)}}
#sidefoot {{gap: 8px !important; padding-top: 18px}}
#side #lang {{width: 100% !important}}
#side #lang .wrap {{display: flex !important; width: 100%}}
#side #lang label {{flex: 1 1 0; justify-content: center; padding: 5px 4px !important}}
#side #bar .sect {{margin: 4px 2px 6px !important}}
#side #bar .calls {{display: flex; flex-direction: column; gap: 6px}}
#side #bar .call {{justify-content: flex-start; border-radius: 8px; padding: 7px 10px; background: var(--background-fill-primary)}}
#side #bar .call b {{margin-left: auto}}
#mainc {{padding: 0 28px !important; min-width: 0 !important}}
#mainc > * {{max-width: 860px; width: 100%; margin-left: auto !important; margin-right: auto !important}}
#listen, #contacts2 {{display: inline-flex !important; align-items: center; gap: 7px}}
@media (max-width: 820px) {{
  #shell {{flex-direction: column !important}}
  #side {{flex: 0 0 auto !important; width: 100% !important; max-width: none !important; border-right: 0; border-bottom: 1px solid var(--border-color-primary);
    padding: 10px 12px !important}}
  #brand {{padding: 2px 4px 8px}}
  #nav {{flex-direction: row !important; flex-wrap: nowrap; overflow-x: auto; gap: 6px !important; padding-bottom: 2px; scrollbar-width: none}}
  #nav .sect, #nav > div:has(.sect) {{display: none !important}}
  #side .navb {{width: auto !important; flex: 0 0 auto !important; padding: 7px 11px !important; border: 1px solid var(--border-color-primary) !important;
    border-radius: 999px !important; background: var(--background-fill-primary) !important; font-size: .85rem !important}}
  #sidefoot {{flex-direction: row !important; flex-wrap: wrap; align-items: center; padding-top: 8px; gap: 8px !important}}
  #side #lang {{width: auto !important; flex: 1 1 auto}}
  #side #bar .sect {{display: none}}
  #side #bar .calls {{flex-direction: row}}
  #side #bar .call {{border-radius: 999px}}
  #mainc {{padding: 0 12px !important}}
}}
@media (max-width: 640px) {{
  #shell {{min-height: 0}} #contactspanel {{padding-top: 20px}} #contacts h1 {{font-size: 1.5rem}}
  #contacts table, #contacts tbody, #contacts tr, #contacts td {{display: block; width: auto !important}}
  #contacts thead {{display: none}}
  #contacts tr {{padding: 12px 14px; border-bottom: 1px solid var(--border-color-primary)}} #contacts tr:last-child {{border-bottom: 0}}
  #contacts td {{padding: 2px 0 !important; border: 0 !important}} #contacts td:first-child {{font-weight: 600; margin-bottom: 4px}}
  #contacts td:empty {{display: none}}
  #contacts table:has(th:nth-child(4)) {{display: block; overflow-x: auto}}
  #contacts table:has(th:nth-child(4)) thead {{display: table-header-group}} #contacts table:has(th:nth-child(4)) tbody {{display: table-row-group}}
  #contacts table:has(th:nth-child(4)) tr {{display: table-row}}
  #contacts table:has(th:nth-child(4)) td {{display: table-cell; padding: 10px !important; min-width: 84px;
    border-bottom: 1px solid var(--border-color-primary) !important}}
  #contacts table:has(th:nth-child(4)) th {{padding: 10px !important}}
  #composerbox {{padding: 18px 0 24px}}
  .gradio-container {{padding: 0 12px !important; min-width: 0 !important; width: 100% !important}}
  .gradio-container .main, .gradio-container .wrap, .gradio-container main {{padding-left: 0 !important; padding-right: 0 !important; min-width: 0 !important}}
  #barrow {{flex-wrap: wrap}} #bar {{flex-wrap: wrap; row-gap: 8px}} #bar .lbl {{display: none}}
  #examples {{grid-template-columns: 1fr}} #examples button {{min-height: 0}} #welcome {{padding-top: 28px}}
  #hello h1 {{font-size: 1.6rem}} #hello p {{font-size: .95rem}} #foot {{flex-wrap: wrap}}
  #ctop {{flex-direction: column-reverse; align-items: stretch !important}} #ctop > div {{width: 100% !important}} #back {{align-self: flex-start}} #cform > .row, #cform .row {{flex-wrap: wrap}}
}}
"""

CSS += ICON_CSS + "\n"

THEME = gr.themes.Base(primary_hue=gr.themes.Color(*["#eef6f5", "#d5ebe8", "#acd6d0", "#7cbcb3", "#4f9d93", "#3a857b",
                                                   "#2f6f68", "#285a55", "#234a46", "#1e3e3b", "#12302d"]),
                       neutral_hue="zinc", radius_size="lg",
                       font=[gr.themes.GoogleFont("Inter"), gr.themes.GoogleFont("Noto Sans Devanagari"), "sans-serif"])

with gr.Blocks(title="Fraud First Help", analytics_enabled=False) as demo:
    panel_open = gr.State(False)
    info_kind = gr.State("contacts")
    with gr.Row(elem_id="shell", equal_height=False):
        with gr.Column(elem_id="side", scale=0, min_width=250):
            gr.HTML(BRAND)
            with gr.Column(elem_id="nav"):
                new = gr.Button(TEXT["en"]["new"], size="sm", elem_id="new", elem_classes="navb")
                guides_h = gr.HTML(sect("en", "guides"))
                scams_btn = gr.Button(NAV["en"]["scams"], size="sm", elem_id="scamsbtn", elem_classes="navb")
                firsthour_btn = gr.Button(NAV["en"]["firsthour"], size="sm", elem_id="firsthourbtn", elem_classes="navb")
                protect_btn = gr.Button(NAV["en"]["protect"], size="sm", elem_id="protectbtn", elem_classes="navb")
                dir_h = gr.HTML(sect("en", "directory"))
                contacts_btn = gr.Button(NAV["en"]["contacts"], size="sm", elem_id="contactsbtn", elem_classes="navb")
                about_h = gr.HTML(sect("en", "about_sect"))
                about_btn = gr.Button(NAV["en"]["about"], size="sm", elem_id="aboutbtn", elem_classes="navb")
                big = gr.Button(NAV["en"]["big"], size="sm", elem_id="big", elem_classes="navb")
            with gr.Column(elem_id="sidefoot"):
                lang = gr.Radio(LANGS, value="en", show_label=False, container=False, elem_id="lang")
                bar = gr.HTML(topbar("en"))
        with gr.Column(elem_id="mainc", scale=1):
            with gr.Column(elem_id="welcome") as hello:
                hello_html = gr.HTML(welcome("en"))
                with gr.Row(elem_id="examples"):
                    example_buttons = [gr.Button(e, size="sm", variant="secondary") for e in TEXT["en"]["examples"]]
            chat = gr.Chatbot(elem_id="chat", show_label=False, buttons=["copy"], visible=False, height=540, max_height=540,
                              container=False, layout="bubble")
            with gr.Row(elem_id="actions", visible=False) as actions:
                file_btn = gr.Button(UI["en"]["file"], size="sm", elem_id="file", scale=0)
                listen = gr.Button(X["en"]["listen"], size="sm", elem_id="listen", scale=0)
                contacts_btn2 = gr.Button(X["en"]["contacts"], size="sm", elem_id="contacts2", scale=0)
                share = gr.HTML("")
            with gr.Column(elem_id="contactspanel", visible=False) as contactspanel:
                close_contacts_btn = gr.Button(X["en"]["close"], size="sm", elem_id="closecontacts", scale=0)
                contacts = gr.Markdown(page_md("contacts", "en"), elem_id="contacts")
            with gr.Column(elem_id="cpanel", visible=False) as cpanel:
                with gr.Row(elem_id="ctop"):
                    chead = gr.HTML(panel_head("en"))
                    back = gr.Button(UI["en"]["back"], size="sm", elem_id="back", scale=0)
                with gr.Column(elem_id="cform"):
                    with gr.Row():
                        kind = gr.Dropdown(kind_choices("en"), value="upi", label=UI["en"]["kind"])
                        method = gr.Dropdown(method_choices("en"), value="upi", label=UI["en"]["method"])
                    with gr.Row():
                        amount = gr.Textbox(label=UI["en"]["amount"], placeholder=UI["en"]["amount_ph"], max_length=40)
                        when = gr.Textbox(label=UI["en"]["when"], placeholder=UI["en"]["when_ph"], max_length=80)
                    with gr.Row():
                        txn = gr.Textbox(label=UI["en"]["txn"], placeholder=UI["en"]["txn_ph"], max_length=80)
                        scammer = gr.Textbox(label=UI["en"]["scammer"], placeholder=UI["en"]["scammer_ph"], max_length=200)
                    story = gr.Textbox(label=UI["en"]["story"], lines=3, max_lines=8, max_length=1500)
                    make = gr.Button(UI["en"]["make"], elem_id="make")
                c_warn = gr.Markdown(visible=False, elem_id="c_warn")
                c_out = gr.Textbox(label=UI["en"]["out"], lines=10, max_lines=24, interactive=True, buttons=["copy"],
                                   visible=False, elem_id="c_out")
                download = gr.DownloadButton(X["en"]["download"], visible=False, elem_id="download")
                c_steps = gr.Markdown(visible=False, elem_id="c_steps")
            with gr.Column(elem_id="composerbox") as composer:
                with gr.Row(elem_id="composer"):
                    box = gr.Textbox(placeholder=TEXT["en"]["placeholder"], show_label=False, container=False, max_length=2000,
                                     lines=1, max_lines=6, scale=1, autofocus=True, elem_id="box")
                    mic = gr.Button(UI["en"]["speak"], elem_id="mic", scale=0)
                    send = gr.Button("↑", elem_id="send", scale=0)
                with gr.Row(elem_id="tools"):
                    check_btn = gr.Button(NAV["en"]["check"], size="sm", elem_id="checkbtn", scale=0)
                    direct = gr.Button(NAV["en"]["file"], size="sm", elem_id="direct", scale=0)
                with gr.Row(elem_id="foot"):
                    note_html = gr.HTML(note("en"))

    lang.change(switch_language, [lang, chat, info_kind], [bar, hello_html, note_html, box, new, *example_buttons, mic, file_btn, share,
                                               direct, chead, back, make, kind, amount, when, method, txn, scammer, story,
                                               c_out, listen, contacts_btn, contacts_btn2, check_btn, contacts,
                                               close_contacts_btn, download, scams_btn, big, guides_h, dir_h, about_h,
                                               firsthour_btn, protect_btn, about_btn], queue=False).then(None, None, None, js=STOP_SPEECH_JS).then(
        reset_on_switch, [chat, panel_open], [chat, actions, hello], queue=False)
    for trigger in (box.submit, send.click):
        trigger(add_user, [box, chat, lang], [box, chat, hello], queue=False).then(answer, [chat, lang], chat).then(
            after_answer, [chat, lang], [actions, share], queue=False)
    for b in example_buttons:
        b.click(add_user, [b, chat, lang], [box, chat, hello], queue=False).then(answer, [chat, lang], chat).then(
            after_answer, [chat, lang], [actions, share], queue=False)
    new.click(new_chat, None, [chat, box, hello, actions, cpanel, composer, panel_open], queue=False).then(
        lambda: gr.update(visible=False), None, contactspanel, queue=False).then(None, None, None, js=STOP_SPEECH_JS)
    listen.click(None, lang, None, js=LISTEN_JS)
    info_out = [contactspanel, chat, actions, hello, composer, panel_open, contacts, info_kind]
    for b in (contacts_btn, contacts_btn2):
        b.click(lambda l: open_info("contacts", l), lang, info_out, queue=False)
    for b, kind_name in ((scams_btn, "scams"), (firsthour_btn, "firsthour"), (protect_btn, "protect"), (about_btn, "about")):
        b.click(lambda l, k=kind_name: open_info(k, l), lang, info_out, queue=False)
    big.click(None, None, None, js=BIG_JS)
    demo.load(None, None, None, js=LOAD_JS)
    close_contacts_btn.click(close_contacts, chat, [contactspanel, chat, actions, hello, composer, panel_open], queue=False)
    check_btn.click(start_check, [box, lang], box, queue=False).then(None, None, None, js=FOCUS_JS)
    mic.click(None, [box, lang], box, js=MIC_JS)
    for b in (file_btn, direct):
        b.click(open_complaint, [chat, story], [cpanel, chat, actions, hello, composer, story, panel_open], queue=False)
    back.click(close_complaint, chat, [cpanel, chat, actions, hello, composer, panel_open], queue=False)
    make.click(build_complaint, [lang, kind, amount, when, method, txn, scammer, story], [c_warn, c_out, c_steps, download],
               queue=False).then(None, None, None, js=SCROLL_JS)

if __name__ == "__main__":
    demo.launch(theme=THEME, css=CSS, footer_links=["gradio"])
