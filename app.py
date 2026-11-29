"""
SRM Drug-Likeness Virtual Lab

Created by:
    Nakshatra Arun (RA2611030050041)
    D. Ragul (RA2611030050004)

Project files:
    app.py
    theme.py
    srm_logo.jpg
    requirements.txt

Run:
    streamlit run app.py

Educational application only.
Not a tool for diagnosis, prescribing, dosing, or confirming drug safety.
"""

from pathlib import Path
import datetime
import html
import math

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from rdkit import Chem
from rdkit.Chem import (
    AllChem,
    Crippen,
    Descriptors,
    Draw,
    Lipinski,
    rdMolDescriptors,
)

from theme import PALETTE, apply_drug_lab_theme, render_lab_hero

try:
    import py3Dmol
except ImportError:
    py3Dmol = None

try:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


# ============================================================
# CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="SRM | Drug-Likeness Virtual Lab",
    page_icon="🧪",
    layout="wide",
)

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "srm_logo.jpg"

TEAM_MEMBERS = [
    ("Nakshatra Arun", "RA2611030050041"),
    ("D. Ragul", "RA2611030050004"),
]

PAGES = [
    "🏠 Home",
    "📖 Theory",
    "🔬 Molecule Lab",
    "⚖️ Compare",
    "🎮 Challenge Room",
    "📓 Lab Notebook",
]

DISCLAIMER = (
    "Educational exploration only. Molecular descriptors and screening "
    "rules do not establish clinical efficacy, toxicity, dose, safety, "
    "or suitability for an individual patient."
)


# ============================================================
# COMPOUND LIBRARY
# ============================================================

COMPOUND_ROWS = [
    ("Paracetamol", "CC(=O)Nc1ccc(O)cc1", "C8H9NO2", "Analgesic", "Pain and fever", "💊"),
    ("Aspirin", "CC(=O)Oc1ccccc1C(=O)O", "C9H8O4", "NSAID", "Pain, inflammation and antiplatelet chemistry", "🩹"),
    ("Ibuprofen", "CC(C)Cc1ccc(cc1)C(C)C(=O)O", "C13H18O2", "NSAID", "Pain and inflammation", "🩹"),
    ("Caffeine", "Cn1cnc2c1c(=O)n(C)c(=O)n2C", "C8H10N4O2", "Stimulant", "Stimulant chemistry", "☕"),
    ("Diazepam", "CN1c2ccc(Cl)cc2C(=NCC1=O)c1ccccc1", "C16H13ClN2O", "Neurology", "Benzodiazepine chemistry", "🧠"),
    ("Fluoxetine", "CNCCC(Oc1ccc(cc1)C(F)(F)F)c1ccccc1", "C17H18F3NO", "Neurology", "Antidepressant chemistry", "🌤️"),
    ("Levodopa", "N[C@@H](Cc1ccc(O)c(O)c1)C(=O)O", "C9H11NO4", "Neurology", "Dopamine-precursor chemistry", "🧠"),
    ("Gabapentin", "NCC1(CCCCC1)CC(=O)O", "C9H17NO2", "Neurology", "Neuropathic-pain and anticonvulsant chemistry", "⚡"),
    ("Penicillin G", "CC1(C)S[C@@H]2[C@H](NC(=O)Cc3ccccc3)C(=O)N2[C@H]1C(=O)O", "C16H18N2O4S", "Antibiotic", "Beta-lactam antibiotic chemistry", "🦠"),
    ("Amoxicillin", "CC1(C)S[C@@H]2[C@H](NC(=O)[C@@H](N)c3ccc(O)cc3)C(=O)N2[C@H]1C(=O)O", "C16H19N3O5S", "Antibiotic", "Aminopenicillin chemistry", "🦠"),
    ("Ciprofloxacin", "O=C(O)c1cn(C2CC2)c2cc(N3CCNCC3)c(F)cc2c1=O", "C17H18FN3O3", "Antibiotic", "Fluoroquinolone chemistry", "🧬"),
    ("Sulfamethoxazole", "Cc1cc(NS(=O)(=O)c2ccc(N)cc2)no1", "C10H11N3O3S", "Antibiotic", "Sulfonamide antibiotic chemistry", "🧫"),
    ("Trimethoprim", "COc1cc(Cc2cnc(N)nc2N)cc(OC)c1OC", "C14H18N4O3", "Antibiotic", "Antifolate antibiotic chemistry", "🧫"),
    ("Metronidazole", "Cc1ncc([N+](=O)[O-])n1CCO", "C6H9N3O3", "Antimicrobial", "Nitroimidazole chemistry", "🧪"),
    ("Isoniazid", "NNC(=O)c1ccncc1", "C6H7N3O", "Anti-TB", "Tuberculosis-drug chemistry", "🫁"),
    ("Chloroquine", "CCN(CC)CCCC(C)Nc1ccnc2cc(Cl)ccc12", "C18H26ClN3", "Antimalarial", "Quinoline antimalarial chemistry", "🦟"),
    ("Acyclovir", "Nc1nc2c(ncn2COCCO)c(=O)[nH]1", "C8H11N5O3", "Antiviral", "Nucleoside-analogue chemistry", "🛡️"),
    ("Fluconazole", "OC(Cn1cncn1)(Cn1cncn1)c1ccc(F)cc1F", "C13H12F2N6O", "Antifungal", "Triazole antifungal chemistry", "🍄"),
    ("Metformin", "CN(C)C(=N)NC(=N)N", "C4H11N5", "Antidiabetic", "Biguanide chemistry", "🍬"),
    ("Warfarin", "CC(=O)CC(c1ccccc1)c1c(O)c2ccccc2oc1=O", "C19H16O4", "Cardiovascular", "Anticoagulant chemistry", "🩸"),
    ("Propranolol", "CC(C)NCC(O)COc1cccc2ccccc12", "C16H21NO2", "Cardiovascular", "Beta-blocker chemistry", "❤️"),
    ("Amlodipine", "CCOC(=O)C1=C(COCCN)NC(C)=C(C1c1ccccc1Cl)C(=O)OC", "C20H25ClN2O5", "Cardiovascular", "Calcium-channel-blocker chemistry", "❤️"),
    ("Losartan", "CCCCc1nc(Cl)c(CO)n1Cc2ccc(cc2)c3ccccc3c4n[nH]nn4", "C22H23ClN6O", "Cardiovascular", "Angiotensin-receptor-blocker chemistry", "❤️"),
    ("Captopril", "CC(CS)C(=O)N1CCCC1C(=O)O", "C9H15NO3S", "Cardiovascular", "ACE-inhibitor chemistry", "❤️"),
    ("Atorvastatin", "CC(C)c1c(C(=O)Nc2ccccc2)c(-c2ccccc2)c(-c2ccc(F)cc2)n1CCC(O)CC(O)CC(=O)O", "C33H35FN2O5", "Cardiovascular", "Statin chemistry", "🧈"),
    ("Omeprazole", "COc1ccc2[nH]c(S(=O)Cc3ncc(C)c(OC)c3C)nc2c1", "C17H19N3O3S", "Gastrointestinal", "Proton-pump-inhibitor chemistry", "🔥"),
    ("Salbutamol", "CC(C)(C)NCC(O)c1ccc(O)c(CO)c1", "C13H21NO3", "Respiratory", "Bronchodilator chemistry", "🌬️"),
    ("Methotrexate", "CN(Cc1cnc2nc(N)nc(N)c2n1)c1ccc(C(=O)NC(CCC(=O)O)C(=O)O)cc1", "C20H22N8O5", "Antifolate", "Oncology and immunomodulatory chemistry", "🎯"),
    ("Imatinib", "Cc1ccc(NC(=O)c2ccc(CN3CCN(C)CC3)cc2)cc1Nc1nccc(n1)c1cccnc1", "C29H31N7O", "Anticancer", "Tyrosine-kinase-inhibitor chemistry", "🎯"),
    ("Nicotine", "CN1CCC[C@H]1c1cccnc1", "C10H14N2", "Nicotinic ligand", "Nicotinic-receptor and replacement-product chemistry", "🧠"),
    ("Vanillin", "COc1cc(C=O)ccc1O", "C8H8O3", "Reference compound", "Non-drug flavour molecule for comparison", "🍦"),
]

LIBRARY = [
    {
        "name": name,
        "smiles": smiles,
        "formula": formula,
        "category": category,
        "context": context,
        "emoji": emoji,
    }
    for name, smiles, formula, category, context, emoji in COMPOUND_ROWS
]

DRUGS = {entry["name"]: entry for entry in LIBRARY}
NAMES = list(DRUGS)
CATEGORIES = sorted({entry["category"] for entry in LIBRARY})


# ============================================================
# SCREENING RULES, BADGES AND CHALLENGES
# ============================================================

RULE_LIMITS = {
    "Molecular weight (Da)": 500,
    "LogP": 5,
    "H-bond donors": 5,
    "H-bond acceptors": 10,
}

VEBER_LIMITS = {
    "TPSA (Å²)": 140,
    "Rotatable bonds": 10,
}

BADGES = {
    "first": ("🔬", "First Analysis"),
    "five": ("🧫", "Molecule Collector"),
    "ten": ("📚", "Library Explorer"),
    "classes": ("🧭", "Across the Cabinet"),
    "breaker": ("💥", "Rule Investigator"),
    "detective": ("🕵️", "Molecule Detective"),
    "designer": ("🛠️", "Property Designer"),
    "ace": ("🏅", "Quiz Ace"),
}

MISSIONS = [
    {
        "title": "Compact oral-screening profile",
        "brief": "Find a molecule inside all six practice windows.",
        "targets": {
            "Molecular weight (Da)": (150, 350),
            "LogP": (-1, 3),
            "TPSA (Å²)": (20, 100),
            "H-bond donors": (0, 3),
            "H-bond acceptors": (0, 6),
            "Rotatable bonds": (0, 6),
        },
    },
    {
        "title": "Lower-polarity profile",
        "brief": "Explore a smaller molecule with fewer polar groups.",
        "targets": {
            "Molecular weight (Da)": (150, 400),
            "LogP": (1, 4),
            "TPSA (Å²)": (0, 70),
            "H-bond donors": (0, 2),
            "H-bond acceptors": (0, 6),
            "Rotatable bonds": (0, 6),
        },
    },
    {
        "title": "Polar small-molecule profile",
        "brief": "Balance polarity, flexibility and molecular size.",
        "targets": {
            "Molecular weight (Da)": (250, 500),
            "LogP": (-2, 3),
            "TPSA (Å²)": (60, 140),
            "H-bond donors": (1, 5),
            "H-bond acceptors": (2, 10),
            "Rotatable bonds": (0, 10),
        },
    },
]

QUIZ = [
    (
        "What molecular-weight threshold appears in Lipinski screening?",
        ["200 Da", "500 Da", "1,000 Da", "No threshold"],
        1,
        "The molecular-weight threshold used here is 500 Da.",
    ),
    (
        "What is the hydrogen-bond donor threshold?",
        ["2", "5", "10", "15"],
        1,
        "The donor threshold used here is 5.",
    ),
    (
        "What is the hydrogen-bond acceptor threshold?",
        ["2", "5", "10", "20"],
        2,
        "The acceptor threshold used here is 10.",
    ),
    (
        "What does LogP describe?",
        ["Molecule colour", "Octanol/water partitioning", "Number of rings", "Melting point"],
        1,
        "LogP describes partitioning between octanol and water.",
    ),
    (
        "Passing all four rules proves that a compound is safe.",
        ["True", "False"],
        1,
        "Screening descriptors do not establish safety or effectiveness.",
    ),
    (
        "Which SMILES represents ethanol?",
        ["CCO", "O=O", "C1CCCCC1", "N#N"],
        0,
        "CCO represents a two-carbon chain ending in oxygen.",
    ),
    (
        "What TPSA threshold is used in the Veber screen here?",
        ["14 Å²", "70 Å²", "140 Å²", "500 Å²"],
        2,
        "The TPSA threshold used here is 140 Å².",
    ),
    (
        "A generated 3D conformer is:",
        [
            "Proof of the experimentally observed shape",
            "One computationally generated geometry",
            "A clinical prediction",
            "A dosing recommendation",
        ],
        1,
        "The viewer displays one generated geometry, not an experimental result.",
    ),
]


# ============================================================
# STYLING & HEADER
# ============================================================

def inject_css():
    apply_drug_lab_theme(PALETTE)


def show_college_header():
    """Display the SRM logo and project creators on every page."""
    if LOGO_PATH.is_file():
        _, centre, _ = st.columns([1, 5, 1])
        with centre:
            st.image(str(LOGO_PATH), use_container_width=True)
    else:
        st.caption(
            "Tip: Add `srm_logo.jpg` next to `app.py` to display the SRM banner."
        )

    member_lines = "".join(
        f"""
        <div class="student-name">{html.escape(name)}</div>
        <div class="student-roll">Roll Number: {html.escape(roll)}</div>
        """
        for name, roll in TEAM_MEMBERS
    )

    st.markdown(
        f"""
        <div class="student-header">
            <div class="project-heading">🧪 Drug-Likeness Virtual Lab</div>
            <div class="created-label">Created by</div>
            {member_lines}
            <div class="project-tagline">Explore · Visualise · Compare · Discover</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()


# ============================================================
# SESSION STATE
# ============================================================

def initialise_state():
    defaults = {
        "nav": "🏠 Home",
        "current_molecule": NAMES[0],
        "xp": 0,
        "badges": [],
        "notebook": [],
        "awards": [],
        "mystery_index": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def award_once(key, points):
    if key not in st.session_state["awards"]:
        st.session_state["awards"].append(key)
        st.session_state["xp"] += points


def unlock_badge(key):
    if key not in st.session_state["badges"]:
        st.session_state["badges"].append(key)
        emoji, title = BADGES[key]
        st.toast(f"{emoji} Badge unlocked: {title}")


def go_to(page, molecule=None):
    st.session_state["nav"] = page
    st.session_state["nav_radio"] = page
    if molecule is not None:
        st.session_state["current_molecule"] = molecule


def reset_session():
    for key in list(st.session_state.keys()):
        del st.session_state[key]


# ============================================================
# CHEMISTRY HELPERS
# ============================================================

@st.cache_data(show_spinner=False)
def analyse(smiles):
    smiles = (smiles or "").strip()

    if not smiles:
        return None, "Enter a SMILES string."

    if len(smiles) > 2500:
        return None, "Please use fewer than 2,500 characters."

    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None or mol.GetNumAtoms() == 0:
            return None, "The SMILES string could not be parsed."

        if mol.GetNumHeavyAtoms() > 150:
            return None, "This teaching app accepts up to 150 heavy atoms."

        props = {
            "Formula": rdMolDescriptors.CalcMolFormula(mol),
            "Molecular weight (Da)": float(Descriptors.MolWt(mol)),
            "LogP": float(Crippen.MolLogP(mol)),
            "H-bond donors": int(Lipinski.NumHDonors(mol)),
            "H-bond acceptors": int(Lipinski.NumHAcceptors(mol)),
            "TPSA (Å²)": float(rdMolDescriptors.CalcTPSA(mol)),
            "Rotatable bonds": int(
                rdMolDescriptors.CalcNumRotatableBonds(
                    mol,
                    rdMolDescriptors.NumRotatableBondsOptions.Strict,
                )
            ),
            "Rings": int(rdMolDescriptors.CalcNumRings(mol)),
            "Aromatic rings": int(rdMolDescriptors.CalcNumAromaticRings(mol)),
            "Fragments": len(Chem.GetMolFrags(mol)),
            "Canonical SMILES": Chem.MolToSmiles(mol),
        }
        return props, None

    except Exception as exc:
        return None, f"Could not analyse this structure: {exc}"


def display_value(value):
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


def property_table(props):
    return pd.DataFrame(
        {
            "Property": list(props),
            "Value": [display_value(value) for value in props.values()],
        }
    )


def lipinski_checks(props):
    return {key: props[key] <= limit for key, limit in RULE_LIMITS.items()}


def failed_count(props):
    return sum(not ok for ok in lipinski_checks(props).values())


def verdict(props):
    failed = failed_count(props)
    if failed == 0:
        return (
            "No Lipinski threshold violations. This is a screening "
            "result, not confirmation of absorption, safety or effectiveness."
        )
    if failed == 1:
        return (
            "One Lipinski threshold violation. A violation does not "
            "automatically exclude a useful medicine."
        )
    return (
        f"{failed} Lipinski threshold violations. This flags potential "
        "oral-development challenges, not certain clinical failure."
    )


def show_verdict(props):
    failed = failed_count(props)
    if failed == 0:
        st.success(verdict(props))
    elif failed == 1:
        st.info(verdict(props))
    else:
        st.warning(verdict(props))


def fragment_warning(props):
    if props["Fragments"] > 1:
        st.warning(
            "This SMILES has multiple disconnected fragments. "
            "Descriptors describe the supplied combined structure; "
            "salt and parent-compound comparisons can be misleading."
        )


@st.cache_data(show_spinner=False)
def draw_structure(smiles, size=(500, 340)):
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return None
        return Draw.MolToImage(mol, size=size)
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def generate_3d(smiles):
    props, error = analyse(smiles)
    if error:
        return None, error
    if props["Fragments"] > 1:
        return None, "Use a single connected molecule for the 3D viewer."

    try:
        mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
        params = AllChem.ETKDGv3()
        params.randomSeed = 42
        params.maxIterations = 300

        status = AllChem.EmbedMolecule(mol, params)
        if status != 0:
            return None, "A 3D conformer could not be generated."

        note = "One computational conformer; not an experimental structure."
        if AllChem.MMFFHasAllMoleculeParams(mol):
            status = AllChem.MMFFOptimizeMolecule(mol, maxIters=300)
            if status != 0:
                note += " MMFF optimisation did not fully converge."
        elif AllChem.UFFHasAllMoleculeParams(mol):
            status = AllChem.UFFOptimizeMolecule(mol, maxIters=300)
            if status != 0:
                note += " UFF optimisation did not fully converge."
        else:
            note += " No supported force-field optimisation was applied."

        return Chem.MolToMolBlock(mol), note

    except Exception as exc:
        return None, f"3D generation failed: {exc}"


def show_3d(smiles, style, spin, surface):
    if py3Dmol is None:
        st.info("Install py3Dmol to enable the interactive 3D viewer.")
        return

    block, note = generate_3d(smiles)
    if block is None:
        st.warning(note)
        return

    view = py3Dmol.view(width=460, height=380)
    view.addModel(block, "mol")

    if style == "Ball and stick":
        view.setStyle({"stick": {"radius": 0.15}, "sphere": {"scale": 0.28}})
    elif style == "Stick":
        view.setStyle({"stick": {}})
    elif style == "Wireframe":
        view.setStyle({"line": {}})
    else:
        view.setStyle({"sphere": {}})

    if surface:
        view.addSurface(py3Dmol.VDW, {"opacity": 0.35, "color": "lightblue"})

    if spin:
        view.spin("y")

    view.setBackgroundColor(PALETTE.viewer_bg)
    view.zoomTo()

    components.html(view._make_html(), height=400, scrolling=False)
    st.caption(note)
    st.caption(
        "The optional surface is a geometric van der Waals surface, "
        "not a calculated electron-density cloud."
    )


def record_analysis(name, smiles, props):
    canonical = props["Canonical SMILES"]
    notebook = st.session_state["notebook"]

    if any(row["Canonical SMILES"] == canonical for row in notebook):
        return

    notebook.append(
        {
            "Time": datetime.datetime.now().isoformat(timespec="seconds"),
            "Molecule": name,
            "SMILES": smiles,
            "Canonical SMILES": canonical,
            "Formula": props["Formula"],
            "MW": round(props["Molecular weight (Da)"], 2),
            "LogP": round(props["LogP"], 2),
            "TPSA": round(props["TPSA (Å²)"], 2),
            "Lipinski violations": failed_count(props),
        }
    )

    award_once(f"analysis:{canonical}", 10)
    unlock_badge("first")

    if len(notebook) >= 5:
        unlock_badge("five")
    if len(notebook) >= 10:
        unlock_badge("ten")
    if failed_count(props) >= 2:
        unlock_badge("breaker")

    categories = {
        DRUGS[row["Molecule"]]["category"]
        for row in notebook
        if row["Molecule"] in DRUGS
    }
    if len(categories) >= 4:
        unlock_badge("classes")


def render_rule_checks(props):
    for heading, limits in [
        ("Lipinski screen", RULE_LIMITS),
        ("Veber-style screen", VEBER_LIMITS),
    ]:
        st.subheader(heading)
        for key, limit in limits.items():
            value = props[key]
            passed = value <= limit
            st.write(
                f"{'✅' if passed else '⚠️'} "
                f"{key}: {display_value(value)} — threshold ≤ {limit}"
            )
            st.progress(max(0.0, min(float(value) / limit, 1.0)))


def radar_plot(series):
    if not HAS_MATPLOTLIB:
        st.info("Install matplotlib to enable the radar chart.")
        return

    keys = list(RULE_LIMITS) + list(VEBER_LIMITS)
    limits = list(RULE_LIMITS.values()) + list(VEBER_LIMITS.values())
    labels = ["Mass", "LogP", "Donors", "Acceptors", "TPSA", "Flexibility"]

    angles = [2 * math.pi * i / len(keys) for i in range(len(keys))]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(5, 4), subplot_kw={"polar": True})
    colours = list(PALETTE.radar_colours)
    maximum = 1.25

    for idx, (name, props) in enumerate(series):
        values = [max(0.0, props[k] / lim) for k, lim in zip(keys, limits)]
        maximum = max(maximum, max(values) + 0.1)
        values += values[:1]
        colour = colours[idx % len(colours)]
        ax.plot(angles, values, label=name, color=colour, linewidth=2)
        ax.fill(angles, values, color=colour, alpha=0.12)

    ax.plot(angles, [1] * len(angles), "--", color="grey", linewidth=1, label="Thresholds")
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, maximum)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=8)

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "Descriptor values divided by their screening thresholds. "
        "The dashed line is 1.0. Negative LogP values are shown at zero."
    )


# ============================================================
# PAGES
# ============================================================

def page_home():
    render_lab_hero(
        "🧪 Drug-Likeness Virtual Lab",
        "Explore the chemistry behind medicines. Inspect molecular structures, "
        "compare their properties, solve molecule mysteries and build your own lab notebook.",
    )
    st.write("")

    a, b, c, d = st.columns(4)
    a.metric("Library compounds", len(LIBRARY))
    b.metric("Categories", len(CATEGORIES))
    c.metric("Your XP", st.session_state["xp"])
    d.metric("Badges", len(st.session_state["badges"]))

    st.subheader("Your virtual laboratory")
    a, b, c = st.columns(3)

    with a:
        st.markdown("### 🔬 Explore")
        st.write("Inspect 2D structures and generated 3D conformers.")
        st.button(
            "Open molecule lab",
            on_click=go_to,
            args=("🔬 Molecule Lab",),
            key="home_lab",
        )

    with b:
        st.markdown("### ⚖️ Compare")
        st.write("Compare molecular size, polarity and screening results.")
        st.button(
            "Compare compounds",
            on_click=go_to,
            args=("⚖️ Compare",),
            key="home_compare",
        )

    with c:
        st.markdown("### 🎮 Investigate")
        st.write("Solve a mystery or explore a property-design challenge.")
        st.button(
            "Enter challenge room",
            on_click=go_to,
            args=("🎮 Challenge Room",),
            key="home_challenges",
        )

    st.divider()
    st.subheader("☀️ Compound of the day")

    entry = LIBRARY[datetime.date.today().toordinal() % len(LIBRARY)]
    props, error = analyse(entry["smiles"])
    if error:
        st.warning(error)
        return

    left, right = st.columns([1, 2])
    with left:
        image = draw_structure(entry["smiles"])
        if image is not None:
            st.image(image, use_container_width=True)

    with right:
        st.markdown(f"### {entry['emoji']} {entry['name']}")
        st.write(entry["context"])
        st.write(f"Category: {entry['category']}")
        st.code(props["Formula"], language=None)
        st.write(
            f"MW: {props['Molecular weight (Da)']:.2f} Da · "
            f"LogP: {props['LogP']:.2f} · "
            f"TPSA: {props['TPSA (Å²)']:.2f} Å²"
        )
        st.button(
            "Explore this compound",
            on_click=go_to,
            args=("🔬 Molecule Lab", entry["name"]),
            key="daily_compound",
        )

    st.info(DISCLAIMER)


def page_theory():
    st.header("📖 Theory")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Screening rules", "Descriptors", "SMILES", "Limitations"]
    )

    with tab1:
        st.write(
            "This lab uses simple physicochemical screening thresholds "
            "to support structure–property learning."
        )
        table = pd.DataFrame(
            [
                {"Property": key, "Threshold": f"≤ {limit}"}
                for key, limit in {**RULE_LIMITS, **VEBER_LIMITS}.items()
            ]
        )
        st.dataframe(table, hide_index=True, use_container_width=True)
        st.info(
            "The first four thresholds form the Lipinski screen used "
            "here. TPSA and rotatable bonds are displayed separately "
            "as a Veber-style screen."
        )

    with tab2:
        st.markdown(
            """
            ### Molecular weight
            A measure of molecular mass using RDKit's average molecular weight.

            ### LogP
            An estimate of octanol/water partitioning—not a direct solubility
            measurement or a pH-dependent LogD value.

            ### Hydrogen-bond donors and acceptors
            Counts of groups able to donate or accept hydrogen bonds per RDKit.

            ### TPSA
            Topological polar surface area in square ångströms.

            ### Rotatable bonds
            Molecular flexibility count using RDKit's Strict definition.
            """
        )

    with tab3:
        st.write(
            "A molecular formula gives atom counts. A SMILES string "
            "also encodes connectivity so the app can calculate descriptors."
        )
        st.dataframe(
            pd.DataFrame(
                {
                    "Compound": ["Ethanol", "Benzene", "Acetic acid"],
                    "SMILES": ["CCO", "c1ccccc1", "CC(=O)O"],
                }
            ),
            hide_index=True,
            use_container_width=True,
        )

    with tab4:
        st.warning(DISCLAIMER)


def page_lab():
    st.header("🔬 Molecule Lab")

    selected_cat = st.selectbox("Filter by category", ["All"] + CATEGORIES)
    pool = (
        NAMES
        if selected_cat == "All"
        else [n for n in NAMES if DRUGS[n]["category"] == selected_cat]
    )

    default_mol = (
        st.session_state["current_molecule"]
        if st.session_state["current_molecule"] in pool
        else pool[0]
    )
    chosen_name = st.selectbox("Choose a library compound", pool, index=pool.index(default_mol))
    st.session_state["current_molecule"] = chosen_name

    entry = DRUGS[chosen_name]
    smiles_input = st.text_input("SMILES string (edit to test custom structures)", value=entry["smiles"])

    props, error = analyse(smiles_input)
    if error:
        st.error(error)
        return

    record_analysis(chosen_name, smiles_input, props)
    fragment_warning(props)
    show_verdict(props)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("MW (Da)", f"{props['Molecular weight (Da)']:.2f}")
    m2.metric("LogP", f"{props['LogP']:.2f}")
    m3.metric("TPSA (Å²)", f"{props['TPSA (Å²)']:.2f}")
    m4.metric("Lipinski violations", failed_count(props))

    left, right = st.columns(2)
    with left:
        st.subheader("2D Structure")
        img = draw_structure(smiles_input)
        if img is not None:
            st.image(img, use_container_width=True)
        st.dataframe(property_table(props), hide_index=True, use_container_width=True)

    with right:
        st.subheader("3D Conformer")
        style = st.selectbox(
            "Representation",
            ["Ball and stick", "Stick", "Wireframe", "Space filling"],
        )
        c1, c2 = st.columns(2)
        spin = c1.checkbox("Auto-spin", value=False)
        surface = c2.checkbox("VDW surface", value=False)
        show_3d(smiles_input, style, spin, surface)

    st.divider()
    render_rule_checks(props)


def page_compare():
    st.header("⚖️ Compare Compounds")

    picks = st.multiselect(
        "Select up to 3 compounds to compare",
        NAMES,
        default=NAMES[:2],
        max_selections=3,
    )

    if len(picks) < 2:
        st.info("Pick at least 2 compounds to view side-by-side comparisons.")
        return

    rows = []
    series = []
    for name in picks:
        props, error = analyse(DRUGS[name]["smiles"])
        if error:
            st.warning(f"{name}: {error}")
            continue
        series.append((name, props))
        rows.append(
            {
                "Compound": name,
                "Formula": props["Formula"],
                "MW (Da)": round(props["Molecular weight (Da)"], 2),
                "LogP": round(props["LogP"], 2),
                "HBD": props["H-bond donors"],
                "HBA": props["H-bond acceptors"],
                "TPSA (Å²)": round(props["TPSA (Å²)"], 2),
                "Rot. Bonds": props["Rotatable bonds"],
                "Lipinski Violations": failed_count(props),
            }
        )

    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        radar_plot(series)


def page_challenges():
    st.header("🎮 Challenge Room")

    tab1, tab2, tab3 = st.tabs(["Profile Missions", "Mystery Molecule", "Quick Quiz"])

    with tab1:
        mission_idx = st.selectbox(
            "Select a screening profile",
            range(len(MISSIONS)),
            format_func=lambda i: MISSIONS[i]["title"],
        )
        mission = MISSIONS[mission_idx]
        st.write(mission["brief"])

        matches = []
        for entry in LIBRARY:
            props, err = analyse(entry["smiles"])
            if err:
                continue
            ok = all(
                low <= props[metric] <= high
                for metric, (low, high) in mission["targets"].items()
            )
            if ok:
                matches.append(entry["name"])

        st.write(f"Matching library compounds ({len(matches)}): {', '.join(matches) if matches else 'None'}")
        if matches:
            award_once(f"mission:{mission_idx}", 15)
            unlock_badge("designer")

    with tab2:
        idx = st.session_state["mystery_index"] % len(LIBRARY)
        target = LIBRARY[idx]
        props, _ = analyse(target["smiles"])

        st.write(f"**Clue:** Category is *{target['category']}* — {target['context']}.")
        st.write(
            f"**Descriptors:** Formula `{props['Formula']}` · "
            f"MW `{props['Molecular weight (Da)']:.2f} Da` · "
            f"LogP `{props['LogP']:.2f}`"
        )

        guess = st.selectbox("Your guess", NAMES, key="mystery_guess")
        col1, col2 = st.columns(2)
        if col1.button("Submit guess"):
            if guess == target["name"]:
                st.success(f"Correct! It is **{target['name']}**.")
                award_once(f"mystery:{target['name']}", 20)
                unlock_badge("detective")
            else:
                st.error("Not quite—check the formula, MW, or category clue and try again.")
        if col2.button("Next mystery"):
            st.session_state["mystery_index"] = (idx + 1) % len(LIBRARY)
            st.rerun()

    with tab3:
        score = 0
        for i, (question, options, correct_idx, explanation) in enumerate(QUIZ):
            choice = st.radio(question, options, key=f"quiz_{i}", index=None)
            if choice is not None:
                if options.index(choice) == correct_idx:
                    score += 1
                    st.caption(f"✅ {explanation}")
                else:
                    st.caption(f"❌ {explanation}")

        if st.button("Check quiz score"):
            st.info(f"You answered {score} / {len(QUIZ)} correctly.")
            if score >= 6:
                award_once("quiz_ace", 25)
                unlock_badge("ace")


def page_notebook():
    st.header("📓 Lab Notebook")

    st.metric("Total XP", st.session_state["xp"])
    if st.session_state["badges"]:
        badge_labels = [
            f"{BADGES[b][0]} {BADGES[b][1]}"
            for b in st.session_state["badges"]
            if b in BADGES
        ]
        st.write("**Unlocked badges:** " + " · ".join(badge_labels))
    else:
        st.write("**Unlocked badges:** None yet—analyse molecules in Molecule Lab!")

    notebook = st.session_state["notebook"]
    if not notebook:
        st.info("No analysed molecules recorded yet.")
    else:
        df = pd.DataFrame(notebook)
        st.dataframe(df, hide_index=True, use_container_width=True)
        st.download_button(
            "Download notebook CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="drug_likeness_notebook.csv",
            mime="text/csv",
        )

    st.divider()
    if st.button("Reset session progress"):
        reset_session()
        st.rerun()


# ============================================================
# MAIN
# ============================================================

def main():
    inject_css()
    initialise_state()

    if "nav_radio" not in st.session_state:
        st.session_state["nav_radio"] = st.session_state["nav"]

    with st.sidebar:
        st.markdown("### Navigation")
        page = st.radio(
            "Go to",
            PAGES,
            key="nav_radio",
            label_visibility="collapsed",
        )
        st.session_state["nav"] = page

        st.divider()
        st.metric("XP", st.session_state["xp"])
        st.metric("Analysed", len(st.session_state["notebook"]))

    show_college_header()

    current_page = st.session_state["nav"]
    if current_page == "🏠 Home":
        page_home()
    elif current_page == "📖 Theory":
        page_theory()
    elif current_page == "🔬 Molecule Lab":
        page_lab()
    elif current_page == "⚖️ Compare":
        page_compare()
    elif current_page == "🎮 Challenge Room":
        page_challenges()
    elif current_page == "📓 Lab Notebook":
        page_notebook()


if __name__ == "__main__":
    main()
