"""Build demo/colab_try_chat.ipynb: run the chat page in Colab with the trained gpt-oss, behind a temporary Gradio link."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "eval"))
from make_colab import CODE  # same setup and server start as the final test

setup_code = CODE[CODE.index("import glob"):CODE.index("def ask(")]
setup_code = "\"\"\"Chat page with the trained gpt-oss.\"\"\"\n" + "\n".join(l for l in setup_code.splitlines() if not l.startswith(("QUESTIONS =", "RULES =")))
files = {name: (ROOT / "demo" / name).read_text() for name in ("helpers.py", "app.py")}

MAIN = r'''

if __name__ == "__main__":
    import sys
    setup()
    sh('pip -q install "gradio>=6,<7" spaces')
    os.makedirs(f"{DIR}/demo", exist_ok=True)
    for name, text in FILES.items():
        open(f"{DIR}/demo/{name}", "w").write(text)
    server = start("gpt-oss-20b", trained=True)
    os.environ["LLM_URL"] = f"http://127.0.0.1:{PORT}/v1"
    sys.path.insert(0, f"{DIR}/demo")
    import app
    print("Open the link that ends in .gradio.live below. It works while this tab stays open (up to about 72 hours).", flush=True)
    app.demo.launch(css=app.CSS, share=True, debug=True)
'''
code = setup_code + "\nFILES = " + repr(files) + "\n" + MAIN
compile(code, "colab", "exec")
MD = ("Try the trained model in the chat page. Runtime > Change runtime type > T4 GPU, then Runtime > Run all. "
      "If asked, choose `adaption_gpt_oss_20b_fraud_first_response_3la_d9b3d19a.tgz` from the project's `models` folder. "
      "Then open the `.gradio.live` link it prints. Anyone with that link can use the page while this tab runs, so don't share it yet.")
cell = lambda kind, src: {"cell_type": kind, "metadata": {}, "source": src.splitlines(True), **({"outputs": [], "execution_count": None} if kind == "code" else {})}
nb = {"cells": [cell("markdown", MD), cell("code", code)], "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4"}, "kernelspec": {"name": "python3", "display_name": "Python 3"}}, "nbformat": 4, "nbformat_minor": 5}
(ROOT / "demo/colab_try_chat.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1))
print("wrote demo/colab_try_chat.ipynb", len(code), "chars")
