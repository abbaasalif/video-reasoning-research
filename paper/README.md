# Editing *What happened first?*

[Read the PDF](main.pdf) · [Open the live Overleaf project](https://www.overleaf.com/project/6b35fb0c286293f5d50af5af) · [Download the original source ZIP](What-happened-first.zip) · [Back to the research guide](../README.md)

The first three pages explain the question, main result and a worked answer. Pages 4–24 tell the research story. The methods and training sections give the additional detail needed to question a comparison. Use the links in the page footer to go to the study index, tables or sources. The PDF works on its own. The links to underlying files require access to the private repository.

## Edit the shared source

The [live project](https://www.overleaf.com/project/6b35fb0c286293f5d50af5af) is called **What happened first - Video reasoning experiments**. Overleaf access is separate from GitHub access. The project link does not grant permission to edit or read it. Open `main.tex` to see the reading order. In Overleaf, **Recompile** builds the complete paper.

For local editing, use [olcli](https://github.com/aloth/olcli). The initial upload used version 1.4.0 with Node 24.24.0. If you have access, sign in through the separate browser window. Run the following commands from a folder outside this repository. Choose a new, empty destination for the first pull.

```text
olcli auth --browser
olcli pull 6b35fb0c286293f5d50af5af report-edit
cd report-edit
olcli diff --name-only
olcli compile
```

The CLI saves a session in its user configuration in plain text. Keep that configuration private. Once you edit the source, check `olcli diff` and `olcli push --dry-run`. If someone has edited the same files online, pull into another empty folder and reconcile the edits first. Use `olcli push` for the changes you approve. To download a fresh reading copy, use `olcli pdf -o ../report-preview.pdf`.

GitHub holds the release and its supporting evidence. The two services are updated separately. Apply any agreed changes to the relevant files here before preparing the next release. Keep the CLI working folder separate so that experiment data and build files stay out of the paper.

## Make an independent Overleaf copy

Use **New Project → Upload Project** and select `What-happened-first.zip`. The editor should identify [main.tex](main.tex) as the main document. Use **XeLaTeX** for the closest match to the local build. If the project opens with a different compiler, check the page breaks before distributing the PDF. There are no external data fetches, shell commands, bibliography passes or Python steps inside Overleaf.

The upload contains fifteen TeX files and twelve synthetic illustrations. It contains no source footage, API credentials, saved predictions or private notebooks. If you give someone the PDF, they can read the results but will need separate repository access to open the linked evidence. Publishing an Overleaf project does not publish that repository.

## Where to make an edit

| Part of the paper | Source |
|---|---|
| Title, first reading and worked example | [front.tex](front.tex) |
| Early puzzles, tools, tracking and simulations | [research-story.tex](research-story.tex) |
| Retrieval, training, interpretation and future tests | [research-decisions.tex](research-decisions.tex) |
| Datasets, question construction, readers, budgets and uncertainty | [research-design.tex](research-design.tex) |
| How each learned component was trained | [research-training.tex](research-training.tex) |
| Reader breakdown, response rules, reproduction and storage | [research-reproduction.tex](research-reproduction.tex) and [research-replies.tex](research-replies.tex) |
| Explanations of saved labels and contrasts | [research-countkey.tex](research-countkey.tex) |
| Original authors and dataset sources | [research-sources.tex](research-sources.tex) |
| Typography and links | [style.tex](style.tex) and [main.tex](main.tex) |

The [eight research chapters](../records/README.md) are the editable source for the 39 individual study pages. `tools/build_paper.py` writes `studies.tex` and `study-index.tex` from those chapters, and `counts.tex` from the stored [validation report](../research/VALIDATION.md). `tools/reader_tables.py` computes `reader-changes.tex` from original decision rows. If you make a change inside a generated file in Overleaf, transfer it back to the relevant source before rebuilding. Otherwise the next generation will overwrite that change.

## Build from the repository root

The committed TeX and figures are sufficient. For the same local workflow, use Tectonic with its standard TeX bundle. A first build may require package downloads.

```text
cd paper
tectonic --untrusted main.tex
```

An alternative is `latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex`. Text, links and counts matter more than the binary PDF hash. A different TeX distribution may wrap a line or assign a different PDF timestamp.

## Check a release before sharing

From the **repository root**, run the offline checks in the [main README](../README.md). If an intentional edit changed generated content, run the appropriate generator without `--check` and inspect the differences. After recompiling the PDF, rebuild and verify the upload.

```text
python -B tools/package.py
python -B tools/package.py --check
```

The packager walks the actual TeX includes and writes only the approved sources and figures at the expected paths. It checks the ZIP contents against the source bytes. Uploading the whole research folder would expose material the paper does not need. Before circulating a revised version, inspect the opening example, links, numerical appendix and commands copied as plain text.
