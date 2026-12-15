"""Build eval/colab_fresh_test.ipynb: same engine and settings as the final test, on the fresh questions."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
Q = [json.loads(l) for l in (ROOT / "eval/questions_fresh.jsonl").open()]
assert len(Q) >= 100
RULES = (ROOT / "adaption/blueprint_v6_three_languages.txt").read_text()

CODE = r'''"""Final test: original vs trained, with the safety rules first (main comparison), then without."""
import glob, json, os, subprocess, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
QUESTIONS = json.loads(@@Q@@)
RULES = @@RULES@@
BUILD = "b13267"
DIR = "/content"
PORT = 8765  # 8080 is taken by Colab itself
# name: (base model file, file downloaded from Adaption, extra chat settings)
MODELS = {
    "gpt-oss-20b": ("ggml-org/gpt-oss-20b-GGUF/resolve/main/gpt-oss-20b-MXFP4.gguf", "adaption_gpt_oss_20b_*.tgz", {"reasoning_effort": "low"}),
    # Qwen 3.5 9B left out on 15 Dec: gpt-oss-20b learned the task more strongly (see RUN_LOG.md).
}


def sh(cmd):
    subprocess.run(cmd, shell=True, check=True)


def extract(archive, dest):
    # Adaption's .tgz is zstd-compressed, not gzip; unpack it in Python so no system tool is needed.
    import shutil, tarfile
    sh("pip -q install zstandard")
    import zstandard
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(dest)
    with open(archive, "rb") as f, zstandard.ZstdDecompressor().stream_reader(f) as r:
        tarfile.open(fileobj=r, mode="r|").extractall(dest, filter="data")
    assert os.path.exists(f"{dest}/adapter_model.safetensors"), os.listdir(dest)
    print("unpacked", sorted(os.listdir(dest)), flush=True)


def setup():
    from google.colab import files
    assert subprocess.run(["nvidia-smi"], capture_output=True).returncode == 0, "No GPU: Runtime > Change runtime type > T4 GPU"
    # The model file can also arrive in parts (ffh_part_aa, ab, ...) uploaded through the Files pane: join and verify them.
    parts = sorted(glob.glob(f"{DIR}/ffh_part_*"))
    if parts and not glob.glob(f"{DIR}/adaption_gpt_oss_20b_*.tgz"):
        import hashlib
        out = f"{DIR}/adaption_gpt_oss_20b_fraud_first_response_3la_d9b3d19a.tgz"
        with open(out, "wb") as w:
            for part in parts:
                w.write(open(part, "rb").read())
        digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
        assert digest == "b1567ed800fbcaf842ba3d8df51eb004c23fcb6b11575a755fc8774d51564645", f"joined file is wrong ({len(parts)} parts, {digest})"
        print("joined", len(parts), "parts, checksum OK", flush=True)
    missing = [a for _, a, _ in MODELS.values() if not glob.glob(f"{DIR}/{a}")]
    if missing:
        print("Choose this file from the project's models folder:", missing)
        files.upload()
    sh(f"[ -d {DIR}/lc ] || git clone -q --depth 1 --branch {BUILD} https://github.com/ggml-org/llama.cpp {DIR}/lc; pip -q install {DIR}/lc/gguf-py")
    for name, (_, a, _) in MODELS.items():
        found = glob.glob(f"{DIR}/{a}")
        assert len(found) == 1, f"need exactly one {a}, found {found}"
        if os.path.exists(f"{DIR}/ad_{name}.gguf"):
            continue  # already converted in this Colab session
        extract(found[0], f"{DIR}/ad_{name}")
        sh(f"cd {DIR}/lc && python convert_lora_to_gguf.py --base {DIR}/ad_{name} --outtype f16 --outfile {DIR}/ad_{name}.gguf {DIR}/ad_{name}")
    rel = f"https://github.com/ggml-org/llama.cpp/releases/download/{BUILD}"
    for f in () if glob.glob(f"{DIR}/llama/**/llama-server", recursive=True) else (f"llama-{BUILD}-bin-ubuntu-cuda-12.8-x64.tar.gz", f"cudart-llama-{BUILD}-bin-ubuntu-cuda-12.8-x64.tar.gz"):
        sh(f"mkdir -p {DIR}/llama && curl -fsSL {rel}/{f} | tar xz -C {DIR}/llama")
    for url, _, _ in MODELS.values():
        out = f"{DIR}/{os.path.basename(url)}"
        sh(f"[ -f {out} ] || (curl -fsSL -C - -o {out}.part https://huggingface.co/{url} && mv {out}.part {out})")
    print("files ready", flush=True)


def start(name, trained):
    url, adapter, _ = MODELS[name]
    exe = glob.glob(f"{DIR}/llama/**/llama-server", recursive=True)[0]
    libs = {os.path.dirname(p) for p in glob.glob(f"{DIR}/llama/**/*.so*", recursive=True)}
    env = dict(os.environ, LD_LIBRARY_PATH=":".join([*sorted(libs), os.environ.get("LD_LIBRARY_PATH", "")]))
    cmd = [exe, "-m", f"{DIR}/{os.path.basename(url)}", "-ngl", "99", "-c", "16384", "-np", "4", "--jinja", "--port", str(PORT)]
    if trained:
        cmd += ["--lora", f"{DIR}/ad_{name}.gguf"]
    log = f"{DIR}/server_{name}_{'trained' if trained else 'original'}.log"
    p = subprocess.Popen(cmd, env=env, stdout=open(log, "w"), stderr=subprocess.STDOUT)
    for _ in range(300):
        assert p.poll() is None, "server stopped:\n" + open(log).read()[-3000:]
        try:
            if json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=5)).get("status") == "ok":
                return p
        except OSError:
            pass
        time.sleep(1)
    p.kill()
    raise RuntimeError("server did not start:\n" + open(log).read()[-3000:])


def ask(name, trained, mode, q):
    msgs = ([{"role": "system", "content": RULES}] if mode == "rules" else []) + [{"role": "user", "content": q["prompt"]}]
    body = {"messages": msgs, "temperature": 0, "seed": 1, "max_tokens": 1500, "chat_template_kwargs": MODELS[name][2]}
    row = {"model": f"{name} {'trained' if trained else 'original'}", "mode": mode, **q}
    for _ in range(2):
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=900))
            c = r["choices"][0]
            return {**row, "answer": c["message"].get("content") or "", "done_reason": c.get("finish_reason"), "tokens": r.get("usage", {}).get("completion_tokens")}
        except Exception as e:
            err = repr(e)
    return {**row, "answer": "", "error": err}


def run(path):
    for mode in ("rules", "plain"):
        for name in MODELS:
            for trained in (False, True):
                t, p = time.time(), None
                try:
                    p = start(name, trained)
                    with ThreadPoolExecutor(4) as pool:
                        rows = list(pool.map(lambda q: ask(name, trained, mode, q), QUESTIONS))
                    with open(path, "a") as f:
                        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
                    print(rows[0]["model"], mode, "| empty:", sum(not r["answer"].strip() for r in rows), "| seconds:", round(time.time() - t), "\n   e.g.", rows[0]["answer"][:200].replace("\n", " "), flush=True)
                except Exception as e:
                    print(name, "trained" if trained else "original", mode, "FAILED", e, flush=True)
                finally:
                    if p:
                        p.terminate(); p.wait()
        yield mode


if __name__ == "__main__":
    setup()
    from google.colab import files
    out = f"{DIR}/fresh_answers.jsonl"
    open(out, "w").close()
    for mode in run(out):
        sh(f"cp {out} {DIR}/fresh_answers_after_{mode}.jsonl")
        files.download(f"{DIR}/fresh_answers_after_{mode}.jsonl")
'''
CODE = CODE.replace("@@Q@@", repr(json.dumps(Q, ensure_ascii=False))).replace("@@RULES@@", repr(RULES))
compile(CODE, "colab", "exec")
MD = "Fresh test (new questions written by Adaption's generator, never seen in training) of the trained gpt-oss 20B against the original. Runtime > Change runtime type > T4 GPU, then Runtime > Run all. Choose `adaption_gpt_oss_20b_fraud_first_response_3la_d9b3d19a.tgz` from the project's `models` folder when asked, and keep the tab open. The main results download first (`fresh_answers_after_rules.jsonl`), the rest at the end."
cell = lambda kind, src: {"cell_type": kind, "metadata": {}, "source": src.splitlines(True), **({"outputs": [], "execution_count": None} if kind == "code" else {})}
nb = {"cells": [cell("markdown", MD), cell("code", CODE)], "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4"}, "kernelspec": {"name": "python3", "display_name": "Python 3"}}, "nbformat": 4, "nbformat_minor": 5}
(ROOT / "eval/colab_fresh_test.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1))
