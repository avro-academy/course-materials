"""Write starter/front-desk-colab.ipynb: run the course programs on a free Google Colab computer."""
import nbformat as nbf

md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
    md("# AI Agents for Beginners: Front Desk in Google Colab\n\n"
       "For the free Avro Academy course **AI Agents for Beginners** (avro.academy). Use this if your own computer "
       "is too slow for the models, or you can't install software.\n\n"
       "1. Click **Runtime > Change runtime type** and pick a **T4 GPU** if one is offered (it's free and much faster; CPU works too, slowly).\n"
       "2. Run the three setup cells below, in order. The first takes a few minutes.\n"
       "3. Then run any program from the course with `!python ...`, like the examples at the bottom.\n\n"
       "Colab computers are wiped when you close the notebook, so the setup runs again each time."),
    md("## 1. Install Ollama"),
    code("!apt-get -qq install -y zstd > /dev/null\n!curl -fsSL https://ollama.com/install.sh | sh"),
    md("## 2. Start Ollama and download the model (about 2.5 GB)"),
    code("import subprocess, time\nsubprocess.Popen(['ollama', 'serve'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
         "time.sleep(5)\n!ollama pull qwen3:4b-instruct"),
    md("## 3. Get the starter files"),
    code("!git clone -q --depth 1 --filter=blob:none --sparse https://github.com/avro-academy/course-materials.git\n"
         "!cd course-materials && git sparse-checkout set ai-agents/starter\n"
         "%cd course-materials/ai-agents/starter\n!pip -q install -r requirements.txt\n!ls"),
    md("## Run the course programs\n\nPut the question in quotes after the program name. Change it and run the cell again."),
    code('!python module-1/no_tools.py "Is there a free place in Year 8 maths on Wednesday afternoon?"'),
    code('!python module-2/first_agent.py "Is there a free place in Year 8 maths on Wednesday afternoon?"'),
    code('!python module-3/quote_agent.py "My twins are in Year 8 and want small-group maths. What would a term cost for both?"'),
    md("Front Desk asks a staff member before booking. In Colab, answer automatically with `APPROVE=yes` or `APPROVE=no`:"),
    code('!APPROVE=yes python module-7/frontdesk.py Tran "Please book Mia (Year 5) a free English trial in the first session with room."'),
    code("!python module-7/receipts.py"),
    code("!python module-8/evaluate.py"),
    md("To use the smaller model, run `!ollama pull llama3.2` once, then put `MODEL=llama3.2` before `python`, "
       "like `!MODEL=llama3.2 python module-8/evaluate.py`.\n\n"
       "Adapted from Microsoft's AI Agents for Beginners (MIT licence). Avro Academy is not affiliated with or endorsed by Microsoft."),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"colab": {"provenance": []},
                                                "kernelspec": {"name": "python3", "display_name": "Python 3"}})
nbf.write(nb, "starter/front-desk-colab.ipynb")
print("ok")
