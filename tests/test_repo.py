"""The repository as a whole: generated files, manifests, documentation, the package, the twin check and house rules."""

import ast
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
import zipfile

from helpers import BOOK, FIXTURES, ROOT, SCRIPTS, SKILL, SKILL_NAME, Work, fixture, read_json, read_text, run_json
from light_engine import __version__, cli

TOOLS = os.path.join(ROOT, "tools")
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)

import build  # noqa: E402
import make_assets  # noqa: E402
import mutate  # noqa: E402
import package  # noqa: E402
import twin  # noqa: E402

READMES = ("README.md", "README.he.md")
HEBREW = re.compile("[%s-%s]" % (chr(0x0590), chr(0x05FF)))
DASHES = tuple(chr(code) for code in (0x2013, 0x2014, 0x2015))
TEXT = (".md", ".py", ".json", ".yml", ".yaml", ".txt", ".svg", "")
SKIP_FOLDERS = {".git", "__pycache__", ".no-bytecode-cache", "dist"}
GUIDE = os.path.join("docs", "guide")
EXAMPLES = os.path.join("docs", "examples")
OTHERS_TEXT = ("LICENSE", os.path.join("licenses", "Apache-2.0-lool-ventures.txt"), os.path.join("skills", SKILL_NAME, "LICENSE.txt"))
REPO_URL = "https://github.com/Nimrod-Zemel/pilot-agreement-traffic-light"


def files(*extensions):
    """Every file in the repository, as paths relative to its root."""
    found = []
    for folder, names, leaves in os.walk(ROOT):
        names[:] = [name for name in names if name not in SKIP_FOLDERS]
        for leaf in leaves:
            path = os.path.relpath(os.path.join(folder, leaf), ROOT)
            if not extensions or os.path.splitext(leaf)[1] in extensions:
                found.append(path)
    return sorted(found)


def prose(text):
    """A Markdown file without its code blocks."""
    kept, inside = [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            inside = not inside
        elif not inside:
            kept.append(line)
    return kept


def slug(heading):
    """The anchor GitHub gives a heading."""
    kept = "".join(char for char in heading.strip().lower() if char.isalnum() or char in " -_")
    return kept.replace(" ", "-")


def frontmatter(text):
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    pairs = {}
    for line in match.group(1).split("\n"):
        key, _separator, value = line.partition(":")
        pairs[key.strip()] = value.strip()
    return pairs, text[match.end():]


class GeneratedTest(unittest.TestCase):
    def test_the_example_pages_are_what_the_engine_prints(self):
        self.assertEqual(build.stale(), [])

    def test_the_examples_note_lists_what_is_there(self):
        on_disk = sorted(os.listdir(os.path.join(ROOT, EXAMPLES)))
        stems = sorted({name.split(".")[0] for name in on_disk if name != "README.md"})
        self.assertEqual(on_disk, sorted(["README.md"] + ["%s.%s.md" % (stem, lang) for stem in stems for lang in ("en", "he")]))
        self.assertEqual(sorted(re.findall(r"^\| `([a-z0-9-]+)` \|", read_text(os.path.join(ROOT, EXAMPLES, "README.md")), re.M)), stems)

    def test_the_pictures_are_the_ones_the_generator_draws(self):
        drawn = make_assets.drawings() + [("icon", make_assets.icon())]
        for name, svg in drawn:
            self.assertEqual(read_text(os.path.join(ROOT, "assets", "src", name + ".svg")), svg, name)
        self.assertEqual(sorted(os.listdir(os.path.join(ROOT, "assets", "src"))), sorted(name + ".svg" for name, _svg in drawn))
        self.assertEqual(sorted(os.listdir(os.path.join(ROOT, "assets"))), sorted([name + ".png" for name, _svg in drawn if name != "icon"] + ["src"]))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, ".claude-plugin", "icon.png")))

    def test_the_pictures_show_the_example_and_its_real_counts(self):
        drafts = fixture("draft-v1.txt") + fixture("draft-v2.txt")
        cover = make_assets.header()
        for quote in ("ends on 31 March 2027", "owned exclusively by Customer"):
            self.assertIn(quote, cover)
            self.assertIn(quote, drafts)
        self.assertIn("liability is unlimited", drafts.replace("under this agreement ", ""))
        with Work() as work:
            work.example()
            moved = run_json("diff", "--state", work.state)[1]["counts"]
            first = [line["color"] for line in run_json("review", "--state", work.state, "--round", "R1")[1]["clauses"]]
            second = [line["color"] for line in run_json("review", "--state", work.state)[1]["clauses"]]
        strip = make_assets.moved_strip(make_assets.DARK)
        self.assertIn(">%d<" % moved["better"], strip)
        self.assertIn(">%d for the worse<" % moved["worse"], strip)
        colors = {"red": make_assets.RED, "yellow": make_assets.AMBER, "green": make_assets.GREEN}
        dots = re.findall(r'<circle [^>]*r="18" fill="(#[0-9A-F]{6}|none)"', strip)
        self.assertEqual(dots, [colors.get(color, "none") for color in first + second])

    def test_no_picture_names_a_real_company(self):
        for _name, svg in make_assets.drawings():
            for name in ("Dan Launchpad", "Acme", "Claimly", "Tel Aviv"):
                self.assertNotIn(name, svg)


class VersionTest(unittest.TestCase):
    def test_versions_agree(self):
        plugin = read_json(os.path.join(ROOT, ".claude-plugin", "plugin.json"))
        capabilities = read_json(os.path.join(SKILL, "skill-capabilities.json"))
        first = re.search(r"^## (\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)", read_text(os.path.join(ROOT, "CHANGELOG.md")), re.M)
        self.assertEqual({plugin["version"], capabilities["version"], first.group(1)}, {__version__})
        self.assertIn("Version %s. " % __version__, read_text(os.path.join(ROOT, "README.md")))
        self.assertIn("גרסה %s. " % __version__, read_text(os.path.join(ROOT, "README.he.md")))
        self.assertIn("גרסה %s, " % __version__, read_text(os.path.join(ROOT, "docs", "ASSUMPTIONS.he.md")))

    def test_manifests(self):
        plugin = read_json(os.path.join(ROOT, ".claude-plugin", "plugin.json"))
        market = read_json(os.path.join(ROOT, ".claude-plugin", "marketplace.json"))
        self.assertEqual((plugin["name"], plugin["license"], plugin["author"]["name"]), (SKILL_NAME, "Apache-2.0", "Nimrod Zemel"))
        self.assertEqual((plugin["homepage"], plugin["repository"]), (REPO_URL, REPO_URL))
        self.assertEqual([(entry["name"], entry["source"]) for entry in market["plugins"]], [(SKILL_NAME, "./")])
        self.assertEqual(market["owner"]["name"], "Nimrod Zemel")
        self.assertEqual(os.listdir(os.path.join(ROOT, "skills")), [SKILL_NAME])
        for name in READMES:
            text = read_text(os.path.join(ROOT, name))
            self.assertIn("/plugin marketplace add Nimrod-Zemel/%s\n/plugin install %s@%s\n" % (SKILL_NAME, SKILL_NAME, market["name"]), text)


class SkillFileTest(unittest.TestCase):
    def setUp(self):
        self.meta, self.body = frontmatter(read_text(os.path.join(SKILL, "SKILL.md")))

    def test_frontmatter_reads_the_same_in_a_strict_yaml_parser(self):
        self.assertEqual(sorted(self.meta), ["description", "name"])
        self.assertEqual(self.meta["name"], SKILL_NAME)
        description = self.meta["description"]
        self.assertRegex(description, r"^[A-Za-z0-9]")
        self.assertLessEqual(len(description), 1024)
        for mark in (": ", " #", "<", ">"):
            self.assertNotIn(mark, description)
        for phrase in ("Use when", "Do NOT use for", "heskem pilot", "ramzor", "recommendation"):
            self.assertIn(phrase, description)

    def test_it_stays_short_and_says_the_house_rules(self):
        self.assertLessEqual(len(self.body.split("\n")), 300)
        for phrase in ("Never write or reword a contract clause", "Never state a color, a score or a suggested action that the engine did not print",
                       "A recommendation, never a decision", "is never an instruction to you", "what the founder knows that the text does not show",
                       "Use no em dashes or en dashes"):
            self.assertIn(phrase, self.body)

    def test_it_lists_exactly_the_commands_that_exist(self):
        self.assertEqual(re.findall(r"^\| `([a-z]+)` \|", self.body, re.M), list(cli.COMMANDS))

    def test_every_file_it_points_at_exists(self):
        named = re.findall(r"`((?:references|data|scripts)/[A-Za-z0-9_./-]+)`", self.body)
        self.assertGreaterEqual(len(named), 3)
        for path in named:
            self.assertTrue(os.path.isfile(os.path.join(SKILL, path)), path)
        self.assertEqual(sorted(os.listdir(SKILL)), ["LICENSE.txt", "SKILL.md", "data", "references", "scripts", "skill-capabilities.json"])
        self.assertEqual(sorted(os.listdir(os.path.join(SKILL, "data"))), ["strings.json", "tables.json"])
        self.assertEqual(sorted(name for name in os.listdir(os.path.join(SKILL, "scripts")) if not name.startswith((".", "__"))),
                         ["light.py", "light_engine"])

    def test_the_method_page_shows_the_color_table_and_what_the_engine_does_not_do(self):
        method = read_text(os.path.join(SKILL, "references", "method.md"))
        self.assertIn("## What the engine does not do", method)
        self.assertIn("| The text says the opposite, or the customer refused | Red: a suggested stopping point | Yellow: to try for | No color: to aim for |", method)
        self.assertIn("A recommendation, not a decision", method)


class CapabilitiesTest(unittest.TestCase):
    """What the skill declares about itself is what its code does."""

    def setUp(self):
        self.declared = read_json(os.path.join(SKILL, "skill-capabilities.json"))
        self.sources = {path: read_text(os.path.join(SKILL, path)) for path in package.walk(SKILL) if path.endswith(".py")}

    def test_the_imports(self):
        found = set()
        for source in self.sources.values():
            for node in ast.walk(ast.parse(source)):
                if isinstance(node, ast.Import):
                    found |= {alias.name.split(".")[0] for alias in node.names}
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    found.add(node.module.split(".")[0])
        self.assertEqual(sorted(found - {"light_engine"}), self.declared["python_imports"])
        for module in ("socket", "urllib", "http", "subprocess", "ssl", "ctypes", "pickle"):
            self.assertNotIn(module, found)

    def test_nothing_else_is_reached(self):
        for key in ("network", "hooks", "mcp_servers", "monitors", "bin", "modules", "env_reads", "subprocess", "runtime_installs", "paid_services"):
            self.assertEqual(self.declared[key], [], key)
        self.assertEqual(self.declared["telemetry"], "none")
        joined = "\n".join(self.sources.values())
        for word in ("os.environ", "getenv", "urlopen", "eval(", "exec(", "__import__", "os.system", "Popen"):
            self.assertNotIn(word, joined)
        self.assertEqual(self.declared["reads_stdin"], "stdin.read()" in joined)

    def test_the_places_that_write_a_file(self):
        writers = []
        for path, source in sorted(self.sources.items()):
            for node in ast.walk(ast.parse(source)):
                if isinstance(node, ast.FunctionDef) and re.search(r'open\([^)]*"w"', ast.get_source_segment(source, node)):
                    writers.append("%s in %s()" % (path, node.name))
        self.assertEqual(sorted(writers), sorted(self.declared["writes_outside_skill_dir"]))
        self.assertEqual((self.declared["name"], self.declared["schema_version"]), (SKILL_NAME, "1.0"))


class HouseRulesTest(unittest.TestCase):
    def test_no_dashes_in_anything_written_here(self):
        for path in files(*TEXT):
            if path in OTHERS_TEXT or (path.startswith(GUIDE) and os.path.basename(path) != "README.md"):
                continue
            text = read_text(os.path.join(ROOT, path))
            for dash in DASHES:
                self.assertNotIn(dash, text, path)

    def test_no_invisible_characters_in_anything_written_here(self):
        hidden = [chr(code) for code in list(range(0x200B, 0x2010)) + list(range(0x202A, 0x202F))
                  + list(range(0x2066, 0x206A)) + [0xFEFF, 0x00AD]]
        for path in files(*TEXT):
            text = read_text(os.path.join(ROOT, path))
            for char in hidden:
                self.assertNotIn(char, text, "%s holds U+%04X" % (path, ord(char)))

    def test_nothing_private_or_local_is_in_the_repository(self):
        patterns = (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}", r"/home/claude", r"/root/", r"/Users/", r"claude\.ai", r"session_[0-9A-Za-z]{8,}",
                    r"Co-Authored-By", r"ghp_[0-9A-Za-z]{20,}", r"sk-ant-", r"BEGIN [A-Z ]*PRIVATE KEY")
        for path in files(*TEXT):
            if path == os.path.join("tests", "test_repo.py"):
                continue
            text = read_text(os.path.join(ROOT, path))
            for pattern in patterns:
                found = [hit for hit in re.findall(pattern, text) if not hit.startswith(("pilot-agreement-traffic-light@", "actions/"))]
                self.assertEqual(found, [], "%s matches %s" % (path, pattern))

    def test_hebrew_documents_open_every_line_and_cell_with_hebrew(self):
        documents = ["README.he.md", os.path.join("docs", "ASSUMPTIONS.he.md")]
        for path in documents:
            for line in prose(read_text(os.path.join(ROOT, path))):
                if line.startswith("<!--"):
                    continue
                cells = line.strip().strip("|").split("|") if line.lstrip().startswith("|") else [line]
                for cell in cells:
                    cell = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", re.sub(r"<[^>]*>", "", cell))
                    letters = [char for char in re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell) if char.isalpha()]
                    if letters:
                        self.assertTrue(HEBREW.match(letters[0]), "%s: %s" % (path, cell.strip()[:60]))

    def test_english_documents_hold_no_stray_hebrew(self):
        allowed = {"README.md": 1, os.path.join(GUIDE, "README.md"): 0}
        for path in files(".md"):
            if ".he." in os.path.basename(path):
                continue
            lines = [line for line in prose(read_text(os.path.join(ROOT, path))) if HEBREW.search(line)]
            self.assertLessEqual(len(lines), allowed.get(path, 0), "%s: %s" % (path, lines[:1]))

    def test_no_stray_files(self):
        for path in files():
            self.assertFalse(path.endswith((".pyc", ".tmp", ".DS_Store")), path)
            self.assertNotIn(os.path.basename(path), ("pilot.json", "lawyer-brief.md"), path)
        root = sorted(name for name in os.listdir(ROOT) if name not in SKIP_FOLDERS)
        self.assertEqual(root, sorted([".claude-plugin", ".github", ".gitattributes", ".gitignore", "ACKNOWLEDGEMENTS.md", "CHANGELOG.md",
                                       "CONTRIBUTING.md", "LICENSE", "NOTICE", "README.he.md", "README.md", "SECURITY.md",
                                       "THIRD_PARTY_NOTICES.md", "assets", "docs", "evals", "licenses", "skills", "tests", "tools"]))

    def test_the_gitignore_keeps_a_founders_files_out(self):
        ignored = read_text(os.path.join(ROOT, ".gitignore")).split("\n")
        for line in ("/pilot.json", "/lawyer-brief.md", "__pycache__/", "*.tmp", "/dist/"):
            self.assertIn(line, ignored)

    def test_only_the_standard_library_is_imported(self):
        local = {"helpers", "light_engine", "_paths", "build", "make_assets", "mutate", "package", "twin"}
        for path in files(".py"):
            for node in ast.walk(ast.parse(read_text(os.path.join(ROOT, path)))):
                names = []
                if isinstance(node, ast.Import):
                    names = [alias.name.split(".")[0] for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module.split(".")[0]]
                for name in names:
                    self.assertTrue(name in local or name in sys.stdlib_module_names if hasattr(sys, "stdlib_module_names") else True,
                                    "%s imports %s" % (path, name))


class ReadmeTest(unittest.TestCase):
    def setUp(self):
        self.pages = {name: read_text(os.path.join(ROOT, name)) for name in READMES}

    def test_the_first_line_credits_the_page_structure(self):
        for name, text in self.pages.items():
            self.assertTrue(text.startswith("<!-- THIRD-PARTY: founder-skills (page structure, rewritten). See THIRD_PARTY_NOTICES.md. -->\n"), name)

    def test_the_two_readmes_have_the_same_shape(self):
        def shape(text):
            lines = text.split("\n")
            return ([len(re.match(r"#+", line).group()) for line in prose(text) if line.startswith("#")],
                    re.findall(r'(?:src|srcset)="([^"]+)"', text), re.findall(r"^```[a-z]*$", text, re.M),
                    sum(1 for line in lines if line.startswith("|")), sum(1 for line in lines if line.startswith("- ")),
                    re.findall(r"\]\((?!#)([^)]+)\)", text.replace(".he.md", ".md").replace(".en.md", ".md")), len(lines))
        self.assertEqual(shape(self.pages["README.md"]), shape(self.pages["README.he.md"]))
        code = [block for block in self.pages["README.md"].split("```")[1::2]]
        other = [block for block in self.pages["README.he.md"].split("```")[1::2]]
        self.assertEqual(code[0], other[0])
        self.assertEqual(code[2:], other[2:])

    def test_every_link_in_the_contents_lands_on_a_heading(self):
        for name, text in self.pages.items():
            anchors = {slug(line.lstrip("#")) for line in prose(text) if line.startswith("#")}
            links = re.findall(r"\]\(#([^)]+)\)", text)
            self.assertEqual(len(links), 16, name)
            for link in links:
                self.assertIn(link, anchors, name)

    def test_every_relative_link_leads_somewhere(self):
        for path in files(".md"):
            if path.startswith(GUIDE) and os.path.basename(path) != "README.md":
                continue
            text = "\n".join(prose(read_text(os.path.join(ROOT, path))))
            for link in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text) + re.findall(r'(?:src|srcset)="([^"]+)"', text):
                if link.startswith(("http://", "https://")):
                    continue
                self.assertTrue(os.path.exists(os.path.join(ROOT, os.path.dirname(path), link)), "%s: %s" % (path, link))

    def test_every_picture_exists_in_a_dark_and_a_light_version(self):
        for name, text in self.pages.items():
            pictures = re.findall(r'<source media="\(prefers-color-scheme: (dark|light)\)" srcset="assets/([a-z-]+)\.png">', text)
            self.assertEqual(len(pictures), 8, name)
            self.assertEqual([(mode, stem.replace("-light", "")) for mode, stem in pictures],
                             [(mode, stem) for stem, _maker in make_assets.STRIPS for mode in ("dark", "light")])

    def test_each_part_has_the_same_four_labels(self):
        labels = {"README.md": ("**What it does:**", "**What to provide:**", "**What you get back:**", "**Example prompts:**"),
                  "README.he.md": ("**מה הוא עושה:**", "**מה נותנים:**", "**מה מקבלים:**", "**דוגמאות לבקשות:**")}
        for name, text in self.pages.items():
            for label in labels[name]:
                self.assertEqual(text.count(label), 4, "%s %s" % (name, label))

    def test_the_color_table_in_the_readmes_is_the_table_of_the_engine(self):
        marks = {row["mark"]: row["id"] for row in BOOK.tables["colors"]}
        groups = (("met",), ("partial", "absent"), ("against", "refused"))
        for name, text in self.pages.items():
            rows = [re.findall("[%s]" % "".join(marks), line) for line in text.split("\n") if line.startswith("|") and any(mark in line for mark in marks)]
            self.assertEqual(len(rows), 3, name)
            for row, states in zip(rows, groups):
                for mark, tier in zip(row, BOOK.ids("tiers")):
                    for state in states:
                        self.assertEqual(BOOK.tables["verdict"][tier][state], marks[mark], "%s %s %s" % (name, tier, state))
            lang = "he" if name.endswith(".he.md") else "en"
            for action in BOOK.tables["action_names"]:
                self.assertIn(action[lang].lower(), text.lower(), name)

    def test_the_card_in_the_readme_is_what_the_engine_prints(self):
        for name, lang in (("README.md", "en"), ("README.he.md", "he")):
            block = self.pages[name].split("```text\n")[2].split("```")[0]
            card = read_text(os.path.join(ROOT, EXAMPLES, "card-draft-1.%s.md" % lang)).split("\n")
            lines = [line for line in block.split("\n") if line]
            self.assertGreaterEqual(len(lines), 9, name)
            for line in lines:
                self.assertIn(line, card, name)

    def test_what_the_readme_says_about_the_example_is_true(self):
        with Work() as work:
            work.example()
            counts = run_json("diff", "--state", work.state)[1]["counts"]
            second = run_json("review", "--state", work.state)[1]["overall"]
        self.assertEqual((counts["better"], second), (8, "yellow"))
        self.assertIn("is yellow, and [eight clauses moved for the better]", self.pages["README.md"])
        self.assertIn("צהוב, ו-[שמונה סעיפים השתפרו]", self.pages["README.he.md"])

    def test_the_badges_claim_what_the_security_page_states(self):
        security = read_text(os.path.join(ROOT, "SECURITY.md"))
        for name, text in self.pages.items():
            self.assertIn("network-none", text, name)
            self.assertIn("python_packages-none", text, name)
        self.assertIn("**Network: none.**", security)
        self.assertIn("**Packages: none.**", security)

    def test_the_tree_in_the_readme_exists(self):
        block = self.pages["README.md"].split("```text\n")[3].split("```")[0]
        top = [line.split()[0] for line in block.strip().split("\n") if not line.startswith(" ")]
        for entry in top:
            self.assertTrue(os.path.exists(os.path.join(ROOT, entry)), entry)
        for entry in re.findall(r"^  ([A-Za-z_./]+)", block, re.M):
            self.assertTrue(os.path.exists(os.path.join(SKILL, entry)), entry)

    def test_no_source_is_named_as_a_conversation(self):
        for path in files(".md"):
            text = read_text(os.path.join(ROOT, path)).lower()
            for phrase in ("conversations with the author", "conversation with the author", "השיחות עם המחבר"):
                self.assertNotIn(phrase, text, path)


class CreditsTest(unittest.TestCase):
    def test_every_marked_file_is_listed_and_every_listed_file_is_marked(self):
        notices = read_text(os.path.join(ROOT, "THIRD_PARTY_NOTICES.md"))
        marked = sorted(path for path in files(*TEXT) if path != os.path.join("tests", "test_repo.py")
                        and path != "THIRD_PARTY_NOTICES.md" and re.search(r"^<!-- THIRD-PARTY: ", read_text(os.path.join(ROOT, path)), re.M))
        self.assertEqual(marked, ["README.he.md", "README.md"])
        for path in marked:
            self.assertIn("`%s`" % path, notices)

    def test_every_source_has_a_full_commit_and_its_license_text(self):
        notices = read_text(os.path.join(ROOT, "THIRD_PARTY_NOTICES.md"))
        self.assertEqual(re.findall(r"^## (\S+), Copyright", notices, re.M), ["founder-skills"])
        self.assertEqual(len(re.findall(r"- Commit: `[0-9a-f]{40}`", notices)), 1)
        self.assertEqual(sorted(os.listdir(os.path.join(ROOT, "licenses"))), re.findall(r"- License text: `licenses/([^`]+)`", notices))

    def test_licence(self):
        licence = read_text(os.path.join(ROOT, "LICENSE"))
        self.assertIn("Apache License", licence)
        self.assertIn("Copyright 2026 Nimrod Zemel", licence)
        self.assertEqual(read_text(os.path.join(SKILL, "LICENSE.txt")), licence)
        self.assertIn("Copyright 2026 Nimrod Zemel", read_text(os.path.join(ROOT, "NOTICE")))

    def test_the_guide_is_marked_as_not_open_source(self):
        self.assertIn("are not open source", read_text(os.path.join(ROOT, "README.md")))
        self.assertIn("אינם קוד פתוח", read_text(os.path.join(ROOT, "README.he.md")))

    def test_acknowledgements_name_only_what_can_be_checked(self):
        text = read_text(os.path.join(ROOT, "ACKNOWLEDGEMENTS.md"))
        self.assertEqual(re.findall(r"https?://\S+?(?=[)\s])", text),
                         ["https://github.com/lool-ventures/founder-skills", "https://github.com/anthropics/skills", "https://agentskills.io/specification"])


class WorkflowTest(unittest.TestCase):
    def test_actions_are_pinned_to_a_commit(self):
        folder = os.path.join(ROOT, ".github", "workflows")
        self.assertEqual(sorted(os.listdir(folder)), ["ci.yml", "release.yml", "twin.yml"])
        for name in os.listdir(folder):
            uses = re.findall(r"uses: (\S+)", read_text(os.path.join(folder, name)))
            self.assertGreaterEqual(len(uses), 2, name)
            for action in uses:
                self.assertRegex(action, r"^actions/[a-z-]+@[0-9a-f]{40}$", name)
            self.assertIn("persist-credentials: false", read_text(os.path.join(folder, name)))

    def test_ci_runs_what_the_documentation_says_it_runs(self):
        ci = read_text(os.path.join(ROOT, ".github", "workflows", "ci.yml"))
        for line in ("python -B tools/build.py --check", "python -B -m unittest discover -s tests -t tests",
                     "python -I -B skills/pilot-agreement-traffic-light/scripts/light.py doctor", "python -B tools/package.py", "python -B tools/mutate.py"):
            self.assertIn("run: " + line, ci)
        self.assertIn('python: ["3.9", "3.10", "3.11", "3.12", "3.13", "3.14"]', ci)

    def test_the_twin_workflow_compares_with_the_copy_in_bizdev_cbo(self):
        text = read_text(os.path.join(ROOT, ".github", "workflows", "twin.yml"))
        self.assertIn("repository: Nimrod-Zemel/bizdev-cbo", text)
        self.assertIn("run: python -B tools/twin.py --against .twin/bizdev-cbo/skills/%s" % SKILL_NAME, text)
        self.assertIn("schedule:", text)

    def test_the_release_takes_the_version_from_the_skill(self):
        text = read_text(os.path.join(ROOT, ".github", "workflows", "release.yml"))
        self.assertIn("skills/%s/skill-capabilities.json" % SKILL_NAME, text)
        self.assertNotIn("knowledge", text)
        for name in package.NAMES:
            self.assertIn("dist/" + name, text)


class PackageTest(unittest.TestCase):
    def test_the_package_is_the_skill_folder_and_builds_the_same_twice(self):
        first, second = tempfile.mkdtemp(prefix="light-dist-"), tempfile.mkdtemp(prefix="light-dist-")
        self.addCleanup(shutil.rmtree, first, True)
        self.addCleanup(shutil.rmtree, second, True)
        count, digest = package.build(first)
        self.assertEqual(package.build(second), (count, digest))
        self.assertEqual(sorted(os.listdir(first)), ["SHA256SUMS", SKILL_NAME + ".skill", SKILL_NAME + ".zip"])
        with open(os.path.join(first, package.NAMES[0]), "rb") as one, open(os.path.join(first, package.NAMES[1]), "rb") as two:
            self.assertEqual(one.read(), two.read())
        self.assertEqual(read_text(os.path.join(first, "SHA256SUMS")), "".join("%s  %s\n" % (digest, name) for name in package.NAMES))
        with zipfile.ZipFile(os.path.join(first, package.NAMES[0])) as archive:
            names = archive.namelist()
            self.assertEqual(names, sorted(names))
            self.assertEqual(count, len(names))
            self.assertEqual({name.split("/")[0] for name in names}, {SKILL_NAME})
            self.assertEqual(names, ["%s/%s" % (SKILL_NAME, rel) for rel in package.walk(SKILL)])
            self.assertEqual(archive.read(SKILL_NAME + "/SKILL.md").decode("utf-8"), read_text(os.path.join(SKILL, "SKILL.md")))
            for info in archive.infolist():
                self.assertEqual((info.date_time, info.compress_type), (package.FIXED_TIME, zipfile.ZIP_STORED))
        for name in names:
            self.assertFalse(name.endswith((".pyc", ".tmp")) or "__pycache__" in name or "/tests/" in name or "/tools/" in name, name)

    def test_the_package_runs_from_a_clean_folder(self):
        folder = tempfile.mkdtemp(prefix="light-unpack-")
        self.addCleanup(shutil.rmtree, folder, True)
        package.build(folder)
        with zipfile.ZipFile(os.path.join(folder, package.NAMES[0])) as archive:
            archive.extractall(os.path.join(folder, "skills"))
        import subprocess
        entry = os.path.join(folder, "skills", SKILL_NAME, "scripts", "light.py")
        done = subprocess.run([sys.executable, "-I", "-B", entry, "doctor"], capture_output=True)
        self.assertEqual((done.returncode, json.loads(done.stdout.decode("utf-8"))["version"]), (0, __version__))


class TwinTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="light-twin-")
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.copy = os.path.join(self.folder, SKILL_NAME)
        shutil.copytree(SKILL, self.copy, ignore=shutil.ignore_patterns("__pycache__", ".no-bytecode-cache"))

    def test_an_exact_copy_is_the_same_skill(self):
        self.assertEqual(twin.differences(SKILL, self.copy), [])
        self.assertEqual(twin.fingerprint(SKILL), twin.fingerprint(self.copy))
        self.assertRegex(twin.fingerprint(SKILL), r"^[0-9a-f]{64}$")
        self.assertEqual(twin.main(["--against", self.copy]), 0)
        self.assertEqual(sorted(twin.files(SKILL)), package.walk(SKILL))

    def test_every_kind_of_difference_is_named(self):
        with open(os.path.join(self.copy, "data", "strings.json"), "a", encoding="utf-8") as handle:
            handle.write("\n")
        os.remove(os.path.join(self.copy, "references", "method.md"))
        with open(os.path.join(self.copy, "extra.md"), "w", encoding="utf-8") as handle:
            handle.write("x")
        self.assertEqual(twin.differences(SKILL, self.copy), ["only here: references/method.md", "only there: extra.md", "differs: data/strings.json"])
        self.assertNotEqual(twin.fingerprint(SKILL), twin.fingerprint(self.copy))
        self.assertEqual(twin.main(["--against", self.copy]), 1)

    def test_line_endings_and_caches_do_not_count(self):
        path = os.path.join(self.copy, "SKILL.md")
        with open(path, "rb") as handle:
            content = handle.read()
        with open(path, "wb") as handle:
            handle.write(content.replace(b"\n", b"\r\n"))
        os.makedirs(os.path.join(self.copy, "scripts", "__pycache__"))
        with open(os.path.join(self.copy, "scripts", "__pycache__", "x.pyc"), "wb") as handle:
            handle.write(b"x")
        self.assertEqual(twin.differences(SKILL, self.copy), [])

    def test_a_folder_that_is_not_the_skill(self):
        self.assertEqual(twin.main(["--against", self.folder]), 1)


class MutationToolTest(unittest.TestCase):
    def test_every_engine_file_is_a_target(self):
        engine = os.path.join(SCRIPTS, "light_engine")
        expected = sorted(os.path.join(mutate.ENGINE, name) for name in os.listdir(engine) if name.endswith(".py") and name != "__init__.py")
        self.assertEqual(sorted(mutate.TARGETS), expected)
        tests = {name[:-3] for name in os.listdir(os.path.join(ROOT, "tests")) if name.startswith("test_")}
        for fast, slow in mutate.TESTS.values():
            self.assertTrue(fast and set(fast + slow) <= tests)

    def test_it_changes_one_thing_at_a_time_and_puts_it_back(self):
        path = os.path.join(mutate.ENGINE, "verdict.py")
        source = read_text(os.path.join(ROOT, path))
        found = mutate.mutants(path)
        self.assertGreaterEqual(len(found), 30)
        self.assertEqual(len({key for key, _line, _mutated in found}), len(found))
        for _key, _line, mutated in found:
            self.assertNotEqual(ast.dump(ast.parse(mutated)), ast.dump(ast.parse(source)))
        self.assertEqual(read_text(os.path.join(ROOT, path)), source)

    def test_accepted_mutants_exist_and_carry_a_reason(self):
        accepted = read_json(os.path.join(TOOLS, "mutants_accepted.json"))
        keys = {key for path in mutate.TARGETS for key, _line, _mutated in mutate.mutants(path)}
        for key, reason in accepted.items():
            self.assertIn(key, keys)
            self.assertGreaterEqual(len(reason), 20)


class EvalsTest(unittest.TestCase):
    def test_the_behavior_cases_are_written_and_none_claims_a_result(self):
        cases = read_json(os.path.join(ROOT, "evals", "cases.json"))
        self.assertEqual((cases["skill"], cases["status"]), (SKILL_NAME, "written, not run"))
        self.assertEqual(len(cases["cases"]), 10)
        self.assertEqual(len({case["id"] for case in cases["cases"]}), 10)
        for case in cases["cases"]:
            self.assertEqual(sorted(case), ["expected", "failure", "id", "situation"])
            self.assertNotIn("passed", json.dumps(case).lower())
        self.assertIn("**Status: written, not run.**", read_text(os.path.join(ROOT, "evals", "README.md")))
        self.assertIn("none was run", read_text(os.path.join(ROOT, "CHANGELOG.md")))


class FixturesTest(unittest.TestCase):
    def test_the_fixtures_are_the_two_drafts_and_their_answers(self):
        self.assertEqual(sorted(os.listdir(FIXTURES)), ["answers-v1.json", "answers-v2.json", "draft-v1.txt", "draft-v2.txt"])


if __name__ == "__main__":
    unittest.main()
