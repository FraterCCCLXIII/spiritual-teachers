#!/usr/bin/env python3
"""Generate missing teacher profile pages from structured data."""

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"


def slugify(name: str) -> str:
    s = name.lower()
    s = re.sub(r"[''.]", "", s)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def yaml_escape(s: str) -> str:
    if not s:
        return '""'
    if any(c in s for c in ':"\'\n[]{}'):
        return f'"{s.replace(chr(34), chr(92)+chr(34))}"'
    return s


def existing_ids() -> set[str]:
    ids = set()
    for md in ROOT.rglob("*.md"):
        if md.name in ("index.md", "TAXONOMY.md"):
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        m = re.match(r"^---\s*\nid:\s*(.+?)\s*\n", text, re.MULTILINE)
        if m:
            ids.add(m.group(1).strip())
    return ids


def existing_names() -> set[str]:
    names = set()
    for md in ROOT.rglob("*.md"):
        if md.name in ("index.md", "TAXONOMY.md"):
            continue
        text = md.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^name:\s*(.+?)\s*$", text, re.MULTILINE)
        if m:
            names.add(m.group(1).strip().lower())
    return names


def make_page(
    *,
    id_: str,
    name: str,
    folder: str,
    primary_tradition: str,
    sub_tradition: str,
    website: str = "",
    core_teachings: list[str],
    bio: str,
    associated_centers: list[dict] | None = None,
    lineage_chain: list[str] | None = None,
    teacher: str = "",
    influenced_by: list[str] | None = None,
    tags: list[str] | None = None,
    docusaurus_category: str = "",
    nondual_emphasis: str = "moderate",
    born: str | None = None,
    nationality: str = "",
    profile_completeness: str = "partial",
    sources: list[str] | None = None,
    books: list[dict] | None = None,
    dharma_transmission: bool | None = None,
) -> str:
    if not docusaurus_category:
        docusaurus_category = folder.replace("/", "-").replace("--", "-")
    if not tags:
        tags = [t for t in docusaurus_category.split("/") if t]

    lines = [
        "---",
        f"id: {id_}",
        f"name: {name}",
        'known_also_as: []',
        'photo_url: ""',
        f"born: {born if born else 'null'}",
        "died: null",
        "status: living",
    ]
    if nationality:
        lines.append(f"nationality: {nationality}")
    if associated_centers:
        lines.append("associated_centers:")
        for c in associated_centers:
            lines.append(f"  - name: {yaml_escape(c['name'])}")
            if c.get("location"):
                lines.append(f"    location: {yaml_escape(c['location'])}")
    lines.extend([
        f"primary_tradition: {primary_tradition}",
        f"sub_tradition: {sub_tradition}",
    ])
    if lineage_chain:
        lines.append("lineage_chain:")
        for item in lineage_chain:
            lines.append(f"  - {yaml_escape(item)}")
    if teacher:
        lines.append(f"teacher: {yaml_escape(teacher)}")
    if dharma_transmission is not None:
        lines.append(f"dharma_transmission: {'true' if dharma_transmission else 'false'}")
    lines.append("core_teachings:")
    for t in core_teachings:
        lines.append(f"  - {yaml_escape(t)}")
    lines.append('approach: "Talks, meetings, writing, online"')
    lines.append("teaching_style: [talk, dialogue, online, retreat]")
    lines.append("key_concepts: []")
    lines.append("languages_spoken: [English]")
    lines.append("languages_taught_in: [English]")
    if website:
        lines.append(f"website: {yaml_escape(website)}")
    lines.append("online_teachings: true")
    if books:
        lines.append("books:")
        for b in books:
            lines.append(f"  - title: {yaml_escape(b['title'])}")
            if b.get("year"):
                lines.append(f"    year: {b['year']}")
    if influenced_by:
        lines.append(f"influenced_by: [{', '.join(influenced_by)}]")
    lines.append("tags:")
    for tag in tags:
        lines.append(f"  - {tag}")
    lines.append("era: contemporary")
    lines.append(f"nondual_emphasis: {nondual_emphasis}")
    lines.append(f"docusaurus_category: {docusaurus_category}")
    lines.append(f"profile_completeness: {profile_completeness}")
    lines.append(f"last_updated: {yaml_escape(TODAY)}")
    if sources:
        lines.append("sources:")
        for s in sources:
            lines.append(f"  - {yaml_escape(s)}")
    lines.extend(["---", "", f"# {name}", "", bio])
    return "\n".join(lines) + "\n"


# --- Contemporary Nondual teachers missing from corpus ---
NONDUAL = [
    dict(
        id_="joan-tollifson", name="Joan Tollifson", website="https://www.joantollifson.com/",
        born="1948", nationality="American",
        sub_tradition="Advaita / Buddhism / Radical nonduality (nontraditional)",
        core_teachings=["Being this one bottomless moment, here and now", "Open exploration without tradition or answers", "Nothing to grasp — immediate ordinary awareness"],
        bio="Joan Tollifson (born 1948 in Chicago) is a writer and teacher who points to the simplicity of what is, here and now. Her background spans Buddhism, Advaita, radical nonduality, addiction recovery, and somatic work. She lived and worked for five years at Toni Packer's Springwater Center and draws especially on that open, formless approach. She offers Zoom meetings, Substack writing, and occasional retreats from southern Oregon.",
        influenced_by=["Toni Packer", "Charlotte Joko Beck", "Sojun Mel Weitsman"],
        books=[{"title": "Bare-Bones Meditation", "year": 1996}, {"title": "Nothing to Grasp", "year": 2012}],
        sources=["https://www.joantollifson.com/joan.html"],
        tags=["contemporary-nondual", "nondual", "inquiry", "north-america", "contemporary"],
    ),
    dict(
        id_="richard-lang", name="Richard Lang", website="https://www.headless.org/",
        nationality="British",
        sub_tradition="The Headless Way (Douglas Harding)",
        core_teachings=["Direct experiments in having no head", "Seeing who you really are as boundless aware space", "Self-inquiry through first-person pointing"],
        bio="Richard Lang is a meditation teacher and primary exponent of The Headless Way, founded by Douglas Harding (author of On Having No Head). Lang met Harding at age 17 and has shared these direct experiments for over fifty years. He coordinates the Shollond Trust, making Headless Way resources freely available through books, workshops, and online gatherings.",
        teacher="Douglas Harding",
        lineage_chain=["Douglas Harding", "Richard Lang"],
        books=[{"title": "Seeing Who You Really Are", "year": 2000}, {"title": "The Man with No Head", "year": 2012}],
        sources=["https://www.headless.org/", "https://dynamic.wakingup.com/person/PEWZ75"],
    ),
    dict(
        id_="mukti", name="Mukti", website="https://mukti.opengatesangha.org/",
        sub_tradition="Zen-influenced nonduality / Open Gate Sangha",
        core_teachings=["Liberation as attunement to being and the heart of awareness", "Meditation and self-inquiry integrated with embodiment", "Energetic unfolding of realization in the body"],
        bio="Mukti (Anne Marie Gunning) is head teacher of Open Gate Sangha, which she cofounded with Adyashanti in 1996. An associate teacher since 2004, she became head teacher upon Adyashanti's retirement in 2023. Her teaching integrates self-inquiry with body awareness from acupuncture, Traditional Chinese Medicine, and Hatha yoga, informed by Catholic contemplative roots and decades of study with Yogananda's teachings.",
        teacher="Adyashanti",
        lineage_chain=["Adyashanti", "Mukti"],
        associated_centers=[{"name": "Open Gate Sangha", "location": "USA"}],
        sources=["https://mukti.opengatesangha.org/about-mukti"],
    ),
    dict(
        id_="jim-newman", name="Jim Newman", website="http://www.simply-this.com/",
        nationality="American",
        sub_tradition="Radical nonduality",
        core_teachings=["There is no separate self and no path to follow", "Reality is already whole — nothing is missing", "Liberation as the revelation that there never was a seeker"],
        bio="Jim Newman is an American teacher of radical nonduality based in Vienna, Austria. Influenced initially by Tony Parsons and The Open Secret, he speaks in a direct, uncompromising style that rejects spiritual seeking, hierarchy, and the notion of personal improvement. He hosts meetings and retreats internationally, pointing to the immediacy of what already is.",
        influenced_by=["Tony Parsons"],
        sources=["http://www.simply-this.com/", "https://www.awakeningcollective.org/jim-newman-non-duality.html"],
        nondual_emphasis="high",
    ),
    dict(
        id_="ilona-ciunaite", name="Ilona Ciunaite", website="https://liberationunleashed.com/",
        nationality="Lithuanian",
        sub_tradition="Direct seeing / Liberation Unleashed",
        core_teachings=["Direct seeing that there is no separate self", "Guided inquiry through the Liberation Unleashed process", "No-self as immediate recognition, not belief"],
        bio="Ilona Ciunaite is a Lithuanian teacher and writer associated with the direct seeing movement. She cofounded Liberation Unleashed, a global network offering guided inquiry into the absence of a separate self. Her work emphasizes practical, direct investigation rather than traditional spiritual paths.",
        sources=["https://liberationunleashed.com/"],
    ),
    dict(
        id_="angelo-dilullo", name="Angelo DiLullo", website="https://www.angelodilullo.com/",
        nationality="American",
        sub_tradition="Direct awakening / self-inquiry",
        core_teachings=["Direct awakening through seeing through selfing", "Meditation and inquiry into the nature of consciousness", "Practical pointers to what you already are"],
        bio="Angelo DiLullo, MD, is a physician and spiritual teacher focused on direct awakening and seeing through the illusion of separate selfhood. He offers online teachings, retreats, and guided inquiry into the nature of awareness and the dissolution of self-referential thinking.",
        sources=["https://www.angelodilullo.com/"],
    ),
    dict(
        id_="jeannie-zandi", name="Jeannie Zandi", website="https://www.jeanniezandi.com/",
        nationality="American",
        sub_tradition="Awakening and embodiment",
        core_teachings=["Awakening integrated with emotional healing", "Embodiment of realization in daily life", "Meeting shadow and feeling with presence"],
        bio="Jeannie Zandi is a teacher who blends nondual awakening with emotional integration and embodiment. She offers retreats and online programs helping students meet psychological material while resting in the openness of awareness.",
        sources=["https://www.jeanniezandi.com/"],
    ),
    dict(
        id_="jon-bernie", name="Jon Bernie", website="https://www.sf-satsang.org/",
        nationality="American",
        sub_tradition="Direct realization / satsang",
        core_teachings=["Resting in natural awareness", "Satsang as direct recognition of what is", "Embodied presence and open inquiry"],
        bio="Jon Bernie is a satsang teacher in the San Francisco Bay Area offering meetings in the direct realization tradition. His teaching emphasizes resting in natural awareness and embodied presence through open dialogue and inquiry.",
        associated_centers=[{"name": "SF Satsang", "location": "San Francisco Bay Area, USA"}],
        sources=["https://www.sf-satsang.org/"],
    ),
    dict(
        id_="madhukar", name="Madhukar", website="https://www.madhukar.org/",
        nationality="Indian-German",
        sub_tradition="Advaita / nondual satsang",
        core_teachings=["Self-inquiry in the Advaita tradition", "Silence and satsang as direct pointing", "Recognition of what you already are"],
        bio="Madhukar is a contemporary satsang teacher in the Advaita nondual tradition, teaching internationally through retreats and satsangs. Born in India and based in Europe, he emphasizes silence, inquiry, and the direct recognition of awareness.",
        sources=["https://www.madhukar.org/"],
    ),
    dict(
        id_="amoda-maa", name="Amoda Maa", website="https://www.amodamaa.com/",
        nationality="British",
        sub_tradition="Nondual awakening / devotional",
        core_teachings=["Awakening beyond the personal self", "Devotional and contemplative nonduality", "Resting in the ground of being"],
        bio="Amoda Maa is a British contemporary teacher in the nondual and devotional awakening space. She offers retreats, online satsangs, and writings pointing beyond the personal self to the ground of being.",
        sources=["https://www.amodamaa.com/"],
    ),
    dict(
        id_="susanne-marie", name="Susanne Marie", website="https://www.susannemarie.org/",
        sub_tradition="Contemporary awakening",
        core_teachings=["Direct recognition of awareness", "Embodied nondual inquiry", "Open meetings and dialogue"],
        bio="Susanne Marie is a contemporary awakening teacher listed in nondual recommendation circles. She offers meetings and teachings focused on direct recognition of awareness and embodied inquiry.",
        sources=["https://www.susannemarie.org/"],
    ),
    dict(
        id_="patricia-clum", name="Patricia Clum", website="",
        sub_tradition="Contemporary nonduality",
        core_teachings=["Direct inquiry into the nature of self", "Nondual pointers in satsang format"],
        bio="Patricia Clum is a contemporary teacher mentioned in nondual recommendation lists, offering satsang-style meetings and inquiry into the nature of awareness and the absence of a separate self.",
        profile_completeness="stub",
    ),
    dict(
        id_="adam-chacksfield", name="Adam Chacksfield", website="https://www.nondualcenter.org/",
        sub_tradition="Nondual facilitation",
        core_teachings=["Nondual inquiry and facilitation", "Community-based awakening exploration"],
        bio="Adam Chacksfield is a nondual teacher and facilitator associated with the Nondual Center, offering workshops and community resources for direct inquiry.",
        associated_centers=[{"name": "Nondual Center", "location": "USA"}],
        sources=["https://www.nondualcenter.org/"],
    ),
    dict(
        id_="antal-szalay", name="Antal Szalay", website="https://www.nondualinstitut.com/",
        nationality="Hungarian",
        sub_tradition="Nondual Institute",
        core_teachings=["Nondual inquiry and education", "Direct seeing in community settings"],
        bio="Antal Szalay is a nondual teacher associated with the Nondual Institute, offering trainings and meetings in direct inquiry and nondual recognition.",
        associated_centers=[{"name": "Nondual Institute", "location": "Europe"}],
        sources=["https://www.nondualinstitut.com/"],
    ),
    dict(
        id_="shayla-wright", name="Shayla Wright", website="https://www.barefootjourneys.net/",
        sub_tradition="Nondual coaching / facilitation",
        core_teachings=["Barefoot journeys into direct awareness", "Coaching through nondual inquiry"],
        bio="Shayla Wright is a coach and facilitator included in nondual training community resources, offering guidance through inquiry and embodied exploration of awareness.",
        sources=["https://www.barefootjourneys.net/"],
    ),
    dict(
        id_="melissa-stuart", name="Melissa Stuart", website="https://www.radicallovefoundation.org/",
        sub_tradition="Nondual facilitation",
        core_teachings=["Radical love and nondual inquiry", "Facilitation in awakening communities"],
        bio="Melissa Stuart is a nondual facilitator and coach associated with the Radical Love Foundation, supporting inquiry and community exploration of direct awareness.",
        sources=["https://www.radicallovefoundation.org/"],
    ),
    dict(
        id_="selene-seltzer", name="Selene Seltzer", website="https://www.metta-morphosis.com/",
        sub_tradition="Nondual facilitation",
        core_teachings=["Metta-morphosis through nondual inquiry", "Embodied facilitation of awakening"],
        bio="Selene Seltzer is a nondual facilitator offering programs through Metta-morphosis, integrating inquiry with compassionate exploration of awareness.",
        sources=["https://www.metta-morphosis.com/"],
    ),
    dict(
        id_="sue-cawthorne", name="Sue Cawthorne", website="https://www.youaretheone.be/",
        nationality="Belgian",
        sub_tradition="Nondual inquiry",
        core_teachings=["You are the One — direct recognition", "Nondual inquiry in European community"],
        bio="Sue Cawthorne is a nondual teacher listed in community directories, based in Belgium and offering inquiry into the direct recognition of what we are.",
        sources=["https://www.youaretheone.be/"],
    ),
    dict(
        id_="daniel-beierstettel", name="Daniel Beierstettel", website="https://www.offeneweite.de/",
        nationality="German",
        sub_tradition="Nondual facilitation",
        core_teachings=["Open wide (Offene Weite) — spacious awareness", "Nondual inquiry in German-speaking communities"],
        bio="Daniel Beierstettel is a nondual facilitator listed in community directories, offering meetings and inquiry through Offene Weite in Germany.",
        sources=["https://www.offeneweite.de/"],
    ),
    dict(
        id_="christian-palocz", name="Christian Palocz", website="https://www.mardava.com/",
        nationality="Austrian",
        sub_tradition="Philosophy / therapy / nonduality",
        core_teachings=["Nondual inquiry integrated with psychotherapy", "Philosophical exploration of awareness"],
        bio="Christian Palocz is a philosopher, therapist, and nondual teacher based in Austria, integrating direct inquiry with therapeutic and philosophical frameworks.",
        sources=["https://www.mardava.com/"],
    ),
    dict(
        id_="stephan-wormland", name="Stephan Wormland", website="https://www.naturalmindfulness.net/",
        nationality="Norwegian",
        sub_tradition="Natural mindfulness / Radiant Mind",
        core_teachings=["Natural mindfulness and nondual awareness", "Radiant Mind facilitation"],
        bio="Stephan Wormland is a natural mindfulness instructor and Radiant Mind facilitator, also associated with Potential Project. He teaches embodied inquiry and nondual awareness in Scandinavian and international settings.",
        sources=["https://www.naturalmindfulness.net/"],
    ),
    dict(
        id_="elizabeth-rabia-roberts", name="Elizabeth Rabia Roberts", website="https://www.boulderinstitute.org/",
        sub_tradition="Sufi / peacework / nondual training",
        core_teachings=["Sufi wisdom and peacework", "Contemplative inquiry in community"],
        bio="Elizabeth Rabia Roberts is a Sufi teacher and peaceworker included in nondual training community directories, associated with the Boulder Institute.",
        associated_centers=[{"name": "Boulder Institute", "location": "Boulder, Colorado, USA"}],
        sources=["https://www.boulderinstitute.org/"],
        docusaurus_category="sufism",
    ),
    dict(
        id_="kent-welsh", name="Kent Welsh", website="https://www.eastbayopencircle.org/",
        sub_tradition="Nondual community leadership",
        core_teachings=["Open circle inquiry and community practice", "Nondual exploration in group settings"],
        bio="Kent Welsh is a nondual leader associated with East Bay Open Circle, facilitating community inquiry and open meetings in the San Francisco Bay Area.",
        associated_centers=[{"name": "East Bay Open Circle", "location": "San Francisco Bay Area, USA"}],
        sources=["https://www.eastbayopencircle.org/"],
    ),
    dict(
        id_="alexander-zollner", name="Alexander Zöllner", website="https://www.artoflife.nu/",
        nationality="Swedish",
        sub_tradition="Nondual inquiry",
        core_teachings=["Art of life as direct awareness", "Nondual inquiry in Nordic communities"],
        bio="Alexander Zöllner is a nondual teacher listed in community resources, offering inquiry and programs through Art of Life in Sweden.",
        sources=["https://www.artoflife.nu/"],
    ),
    dict(
        id_="steve-march", name="Steve March", website="https://www.newventureswest.com/",
        sub_tradition="Nondual coaching",
        core_teachings=["Coaching through nondual inquiry", "Integration of awakening in professional life"],
        bio="Steve March is a nondual coach associated with New Ventures West, listed in community resources for inquiry-based coaching and awakening exploration.",
        sources=["https://www.newventureswest.com/"],
    ),
    dict(
        id_="myra-pieters-engelkes", name="Myra Pieters-Engelkes", website="https://www.innertrust.nl/",
        nationality="Dutch",
        sub_tradition="Psychology / nondual facilitation",
        core_teachings=["Inner trust and nondual inquiry", "Psychological integration with direct seeing"],
        bio="Myra Pieters-Engelkes is a psychologist and nondual facilitator based in the Netherlands, offering inquiry through Inner Trust.",
        sources=["https://www.innertrust.nl/"],
    ),
    dict(
        id_="jordan-shafer", name="Jordan Shafer", website="https://jshafer.wordpress.com/",
        sub_tradition="Nondual inquiry",
        core_teachings=["Direct inquiry into the nature of experience", "Writing and dialogue on nonduality"],
        bio="Jordan Shafer is a nondual teacher listed in community resources, sharing inquiry and writings on direct recognition of awareness.",
        sources=["https://jshafer.wordpress.com/"],
    ),
    dict(
        id_="art-rosengarten", name="Art Rosengarten", website="https://www.moonlightcounseling.com/",
        sub_tradition="Psychology / nondual training",
        core_teachings=["Nondual inquiry in therapeutic context", "Integration of psychology and direct seeing"],
        bio="Art Rosengarten is a psychologist included in nondual training directories, integrating therapeutic work with inquiry into awareness.",
        sources=["https://www.moonlightcounseling.com/"],
    ),
    dict(
        id_="linda-cole", name="Linda Cole", website="https://www.lyndacole.org/",
        sub_tradition="Therapy / nondual inquiry",
        core_teachings=["Therapeutic inquiry into awareness", "Embodied nondual exploration"],
        bio="Linda Cole is a therapist listed in nondual training directories, offering inquiry-based work integrating psychological and spiritual dimensions.",
        sources=["https://www.lyndacole.org/"],
    ),
    dict(
        id_="shannon-pernetti", name="Shannon Pernetti", website="https://www.shannonpernetti.com/",
        sub_tradition="Archetypal pattern analysis / nondual",
        core_teachings=["Archetypal patterns and direct awareness", "Inquiry through symbolic and embodied lenses"],
        bio="Shannon Pernetti is an archetypal pattern analyst included in nondual training directories, weaving depth psychology with inquiry into awareness.",
        sources=["https://www.shannonpernetti.com/"],
    ),
    dict(
        id_="patrick-bertoliatti", name="Patrick Bertoliatti", website="https://www.psyche-therapie.com/",
        nationality="French",
        sub_tradition="Nondual therapy",
        core_teachings=["Nondual inquiry in psychotherapy", "Direct seeing in therapeutic relationship"],
        bio="Patrick Bertoliatti is a nondual therapy practitioner listed in community directories, based in France and integrating inquiry with psychotherapeutic work.",
        sources=["https://www.psyche-therapie.com/"],
    ),
    dict(
        id_="heather-dawson", name="Heather Dawson", website="https://www.heatherdawson.com/",
        sub_tradition="Therapy / nondual training",
        core_teachings=["Therapeutic inquiry into nondual awareness", "Embodied integration of realization"],
        bio="Heather Dawson is a therapist listed in the nondual training community, offering inquiry-based work integrating psychological healing with direct seeing.",
        sources=["https://www.heatherdawson.com/"],
    ),
    dict(
        id_="nicolas-gounaropoulos", name="Nicolas Gounaropoulos", website="https://www.komyo.info/",
        nationality="French",
        sub_tradition="Zen / nondual therapy",
        core_teachings=["Komyo — light of wisdom in Zen and nonduality", "Therapeutic and dharma integration"],
        bio="Nicolas Gounaropoulos is a nondual therapist and senior Zen Dharma teacher based in France, integrating Zen practice with nondual inquiry and therapeutic work.",
        sources=["https://www.komyo.info/"],
    ),
    dict(
        id_="eric-leroy", name="Eric Leroy", website="https://www.prajna13.fr/",
        nationality="French",
        sub_tradition="Nondual facilitation",
        core_teachings=["Prajna — wisdom inquiry in French communities", "Direct recognition of awareness"],
        bio="Eric Leroy is a nondual facilitator based in France, offering inquiry and community meetings through Prajna13.",
        sources=["https://www.prajna13.fr/"],
    ),
    dict(
        id_="judith-ansara", name="Judith Ansara", website="https://www.sacredunion.com/",
        sub_tradition="MSW / nondual-oriented practice",
        core_teachings=["Sacred union of psychology and nondual inquiry", "Embodied relational awakening"],
        bio="Judith Ansara is an MSW and nondual-oriented practitioner associated with Sacred Union, integrating therapeutic and contemplative inquiry.",
        sources=["https://www.sacredunion.com/"],
    ),
    dict(
        id_="david-spero", name="David Spero", website="https://www.davidspero.org/",
        sub_tradition="Contemporary nonduality",
        core_teachings=["Devotional and direct nondual inquiry", "Satsang in the contemporary awakening stream"],
        bio="David Spero is listed in older nonduality teacher collections as a contemporary teacher offering satsang and inquiry into direct recognition of the divine and awareness.",
        sources=["https://www.davidspero.org/"],
    ),
    dict(
        id_="joan-ruvinsky", name="Joan Ruvinsky", website="https://www.pathlessyoga.com/",
        nationality="Canadian",
        sub_tradition="Pathless yoga / nondual inquiry",
        core_teachings=["Pathless approach beyond methods", "Direct inquiry without tradition"],
        bio="Joan Ruvinsky is a Canadian teacher included in older nonduality lists, associated with Pathless Yoga and offering inquiry beyond traditional spiritual frameworks.",
        sources=["https://www.pathlessyoga.com/"],
    ),
    dict(
        id_="om-c-parkin", name="Om C. Parkin", website="https://www.om-c-parkin.de/",
        nationality="German",
        sub_tradition="Contemporary nondual / mystical",
        core_teachings=["Mystical nonduality in German and international circles", "Direct inquiry and satsang"],
        bio="Om C. Parkin is a contemporary nondual teacher active in German and international circles, offering teachings on direct recognition and mystical inquiry.",
        sources=["https://www.om-c-parkin.de/"],
    ),
    dict(
        id_="peter-brown", name="Peter Brown", website="https://www.theopendoorway.org/",
        sub_tradition="Contemporary nonduality",
        core_teachings=["The open doorway to what is", "Direct nondual inquiry and satsang"],
        bio="Peter Brown was a nondual teacher listed in contemporary directories, associated with The Open Doorway. His teaching emphasized direct, non-conceptual engagement with what is already present.",
        sources=["https://www.theopendoorway.org/"],
    ),
    dict(
        id_="premananda", name="Premananda", website="https://www.premanandasatsang.org/",
        sub_tradition="Contemporary satsang",
        core_teachings=["Satsang as direct recognition", "Devotional and inquiry-based awakening"],
        bio="Premananda is a contemporary satsang teacher offering meetings in the direct recognition tradition, emphasizing open inquiry and devotional presence.",
        sources=["https://www.premanandasatsang.org/"],
    ),
    dict(
        id_="satyananda", name="Satyananda", website="https://www.satyananda.org/",
        sub_tradition="Contemporary nondual satsang",
        core_teachings=["Truth (Satya) and bliss (Ananda) as direct recognition", "Satsang in the nondual tradition"],
        bio="Satyananda is a nondual teacher listed in older directories, offering satsang and inquiry into the direct recognition of truth and awareness.",
        sources=["https://www.satyananda.org/"],
    ),
    dict(
        id_="dennis-waite", name="Dennis Waite", website="https://www.advaita.org.uk/",
        nationality="British",
        sub_tradition="Advaita Vedanta",
        core_teachings=["Traditional Advaita in contemporary context", "Self-inquiry and scriptural study", "Clarifying nondual teachings for Western students"],
        bio="Dennis Waite is a British Advaita author and teacher, known for books and resources on traditional nondual Vedanta. His website advaita.org.uk has been a major reference for Advaita study in the West.",
        sources=["https://www.advaita.org.uk/"],
        docusaurus_category="advaita-vedanta",
    ),
    dict(
        id_="benjamin-smythe", name="Benjamin Smythe", website="",
        sub_tradition="Contemporary nonduality",
        core_teachings=["Direct pointers in the nondual stream", "Writing and talks on awakening"],
        bio="Benjamin Smythe is a teacher and author included in current nonduality archives, offering direct pointers and writings on the nature of awareness.",
        profile_completeness="stub",
    ),
    dict(
        id_="chris-hebard", name="Chris Hebard", website="",
        sub_tradition="Contemporary nonduality",
        core_teachings=["Film and media on spiritual teachers", "Nondual inquiry and community"],
        bio="Chris Hebard is known in nondual circles as founder of Stillness Speaks and producer of films on spiritual teachers, supporting the contemporary nondual community.",
        profile_completeness="stub",
    ),
    dict(
        id_="randall-friend", name="Randall Friend", website="",
        sub_tradition="Contemporary nonduality",
        core_teachings=["Direct inquiry into the nature of self", "Pointers in the Sailor Bob lineage stream"],
        bio="Randall Friend is a teacher listed in current nonduality archives, offering inquiry and pointers in the direct-path tradition influenced by Sailor Bob Adamson and similar teachers.",
        influenced_by=["Sailor Bob Adamson"],
        profile_completeness="stub",
    ),
    dict(
        id_="kenny-johnson", name="Kenny Johnson", website="",
        sub_tradition="Contemporary nonduality",
        core_teachings=["Direct recognition of awareness", "Satsang-style inquiry"],
        bio="Kenny Johnson is a teacher listed in current nonduality archives, offering meetings and inquiry in the direct recognition tradition.",
        profile_completeness="stub",
    ),
    dict(
        id_="david-lang", name="David Lang", website="",
        sub_tradition="Contemporary nonduality",
        core_teachings=["Direct inquiry into the nature of experience", "Pointers in the nondual archives tradition"],
        bio="David Lang is a teacher listed in current nonduality archives, sharing inquiry and pointers on direct recognition of awareness.",
        profile_completeness="stub",
    ),
    dict(
        id_="frances-bennett", name="Frances Bennett", website="",
        sub_tradition="Contemporary nonduality",
        core_teachings=["Integration of awakening with daily life", "Direct inquiry and embodiment"],
        bio="Frances Bennett is a teacher listed in current nonduality archives, offering inquiry into the integration of awakening with ordinary life.",
        profile_completeness="stub",
    ),
    dict(
        id_="suzanne-foxton", name="Suzanne Foxton", website="https://www.suzannefoxton.com/",
        sub_tradition="Contemporary nonduality",
        core_teachings=["Writing and inquiry on nondual recognition", "Integration of psychology and direct seeing"],
        bio="Suzanne Foxton is a teacher and writer listed in current nonduality archives, exploring the intersection of psychological inquiry and direct recognition of awareness.",
        sources=["https://www.suzannefoxton.com/"],
    ),
    dict(
        id_="john-taylor", name="John Taylor", website="https://www.choosetobefree.com/",
        sub_tradition="Contemporary nonduality",
        core_teachings=["Choose to be free — direct liberation", "Inquiry into the illusion of bondage"],
        bio="John Taylor is a contemporary nondual teacher associated with Choose to Be Free, included in older and current teacher lists for direct inquiry into freedom from self-imposed limitation.",
        sources=["https://www.choosetobefree.com/"],
    ),
    dict(
        id_="gina-lake", name="Gina Lake", website="https://www.radicalhappiness.com/",
        sub_tradition="Nondual happiness / channeling",
        core_teachings=["Radical happiness through awareness", "Messages from Jesus and nondual wisdom", "Living from the truth of what you are"],
        bio="Gina Lake is a teacher and author in the nondual happiness stream, channeling teachings and writing extensively on awakening, relationships, and living from awareness. Her Radical Happiness website offers books, channeled messages, and online programs.",
        books=[{"title": "Radical Happiness", "year": 2010}, {"title": "Living from the Heart", "year": 2012}],
        sources=["https://www.radicalhappiness.com/"],
    ),
]

# --- Zen teachers from LZTA/AZTA lists ---
ZEN_CSV = """Gregory Hosho Abels|AZTA / Still Mind Zendo|http://zenteachers.org/members-of-azta
Janet Jiryu Abels|AZTA / Still Mind Zendo|http://zenteachers.org/members-of-azta
Robert Joshin Althouse|Contemporary Zen teacher|https://dharmanet.org/Zenteachers.htm
Marsha Angus|SZBA / Dragons Leap Zen Center|https://www.lzta.org/teachers
Susan Myoyu Andersen|AZTA|http://zenteachers.org/members-of-azta
Alan Block|LZTA / Everyday Zen|https://www.lzta.org/teachers
Bruce Seiryu Blackman|LZTA / Zen Community of Baltimore|https://www.lzta.org/teachers
Mary Keien Boutselis|LZTA / Six Rings Sangha|https://www.lzta.org/teachers
Marcy Daijun Brenner|LZTA / Long River Sangha|https://www.lzta.org/teachers
Laura Burges|LZTA / San Francisco Zen Center|https://www.lzta.org/teachers
Carl Genjo Bachmann|LZTA / Clear Mountain Zen Center|https://www.lzta.org/teachers
James Daikan Bastien|LZTA / Howling Dragon|https://www.lzta.org/teachers
Bernd Bender|LZTA / San Francisco Zen Center / Berlin Zen Practice Center|https://www.lzta.org/teachers
Sarah Bender|LZTA / Springs Mountain Sangha|https://www.lzta.org/teachers
Dan Myoen Toshin Birnbaum|LZTA / Bay Zen Center|https://www.lzta.org/teachers
Marisa Seishin Cespedes|LZTA / Still Mind Zendo|https://www.lzta.org/teachers
Chris Chapman|LZTA / Blue Heron Zen Community|https://www.lzta.org/teachers
Simon Child|LZTA / Western Chan Fellowship|https://www.lzta.org/teachers
Anna Christensen|LZTA / Ordinary Mind Sangha|https://www.lzta.org/teachers
Larry Christensen|LZTA / Zen Center of Portland|https://www.lzta.org/teachers
Ray Ruzan Cicetti|LZTA / Empty Bowl Zendo|https://www.lzta.org/teachers
Meghan Collins|LZTA / Berkeley Zen Center|https://www.lzta.org/teachers
Nancy Kodo Conover|LZTA / Zen Community of Oregon|https://www.lzta.org/teachers
Cathy Crouch|LZTA / Houston Zen Center|https://www.lzta.org/teachers
Michele Keido Daniels|LZTA / Empty Bowl Zendo|https://www.lzta.org/teachers
Geoff Dawson|LZTA / Ordinary Mind Sydney|https://www.lzta.org/teachers
Martha deBarros|LZTA / Everyday Zen|https://www.lzta.org/teachers
Karen DeCotis|LZTA / Bozeman Zen Group|https://www.lzta.org/teachers
Greg Denny|LZTA / Berkeley Zen Center|https://www.lzta.org/teachers
Frank Seisho Diaz|LZTA / Open Mind Zen Indiana|https://www.lzta.org/teachers
Kanho Doug Dittman|LZTA / Tending the Ox--Branched Oak Farm|https://www.lzta.org/teachers
Hokyo Louise Dreyfus|LZTA / Houston Zen Center|https://www.lzta.org/teachers
Jack Duffy|LZTA / Mountain Lamp Three Treasures Sangha|https://www.lzta.org/teachers
Jody Shintai Dungay|LZTA / Dharma Rain Zen Center|https://www.lzta.org/teachers
Mary Honkyo Josu Duryee|LZTA / Berkeley Zen Center|https://www.lzta.org/teachers
Susan KoDo Efird|LZTA / Sky Above Great Wind|https://www.lzta.org/teachers
Robert Koho Epstein|LZTA / Open Mind Zen|https://www.lzta.org/teachers
Robert Jin Gen Ertman|LZTA / Silver Spring Zendo / One Heart Sangha|https://www.lzta.org/teachers
Anita Feng (Jeong Ji)|LZTA / Blue Heron Zen Community|https://www.lzta.org/teachers
James Flaherty|LZTA teacher listing|https://www.lzta.org/teachers
Nelson Foster|LZTA / Ring of Bone Zendo|https://www.lzta.org/teachers
Esther Myobun Freinkel Tishman|LZTA / Buddha Eye Zen Community Temple|https://www.lzta.org/teachers
Barbara Jikai Gabrys|LZTA / zenspace.org.uk|https://www.lzta.org/teachers
Jean Seiwa Gallagher|LZTA / Still Mind Zendo|https://www.lzta.org/teachers
Kellie Shojaku Garza|LZTA / Open Mind Zen|https://www.lzta.org/teachers
Pat George|LZTA / Zen Center of Philadelphia|https://www.lzta.org/teachers
Daya Goldschlag|LZTA / Stonewillow Zendo|https://www.lzta.org/teachers
Barbara Tokuen Gray|LZTA / Moon-on-the-Lake Sangha|https://www.lzta.org/teachers
Patrick Bansho Green|LZTA / Zen Community of Oregon|https://www.lzta.org/teachers
Katherine Senshin Griffith|LZTA / Zen Center of Los Angeles|https://www.lzta.org/teachers
Guo Gu (Jimmy Yu)|Tallahassee Chan Center|https://www.lzta.org/teachers
Richard Haefele|LZTA / Berkeley Zen Center|https://www.lzta.org/teachers
Elizabeth Hamilton|Zen Center San Diego|https://www.lzta.org/teachers
Kim Hoben Hansen|LZTA / North Shore Zendo|https://www.lzta.org/teachers
Kate Hartland|LZTA / Boundless Way Zen|https://www.lzta.org/teachers
Rebecca MuSeiDo Hawes|LZTA / One Heart Sangha / Silver Spring Zendo|https://www.lzta.org/teachers
Christopher Hawkins|LZTA / Ordinary Mind Zendo|https://www.lzta.org/teachers
Kipp Ryodo Hawley|LZTA / Westchester Zen Circle|https://www.lzta.org/teachers
Jan Jinrin Hencke|LZTA / New River Zen|https://www.lzta.org/teachers
Will Genro Holcomb|LZTA / Heartland Zen|https://www.lzta.org/teachers
Gregg Howard|LZTA / Ordinary Mind Zen Brisbane|https://www.lzta.org/teachers
Jamie Howell|LZTA / San Francisco Zen Center|https://www.lzta.org/teachers
Leslie James|LZTA / Tassajara Zen Mountain Center|https://www.lzta.org/teachers
Wendy Johnson|LZTA / Green Gulch Farm|https://www.lzta.org/teachers
Unshin Sangaku Dan Joslyn Sensei|LZTA / Falmouth Soto Zen Sangha|https://www.lzta.org/teachers
Al Genkai Kaszniak|LZTA / Upaya Sangha of Tucson|https://www.lzta.org/teachers
Karin Kempe|LZTA / Zen Center of Denver|https://www.lzta.org/teachers
Michael Kieran|LZTA / Honolulu Diamond Sangha, Palolo Zen Center and Maui Zen Center|https://www.lzta.org/teachers
Robert Koller|LZTA / Zen Center of Philadelphia|https://www.lzta.org/teachers
Peter Levitt|LZTA / Salt Spring Zen Circle|https://www.lzta.org/teachers
Rebecca Li|LZTA / Dharma Drum Retreat Center|https://www.lzta.org/teachers
Laurie Kido Lyons|LZTA / Open Mind Zen Naples|https://www.lzta.org/teachers
Barry Magid|LZTA / Ordinary Mind Zendo|https://www.lzta.org/teachers
Eve Myonen Marko|LZTA / Green River Zen Center|https://www.lzta.org/teachers
Debra Seido Martin|LZTA / Zen West|https://www.lzta.org/teachers
Laura Jomon Martin|LZTA / Zen Community of Oregon|https://www.lzta.org/teachers
Rafe Martin|LZTA / Endless Path Zendo|https://www.lzta.org/teachers
Susan McDonald|LZTA / Monterey Bay Zen Center|https://www.lzta.org/teachers
Barry Kaigen McMahon|LZTA / Three Treasures Zen Community|https://www.lzta.org/teachers
Russell Kyofu Seikyo Mitchell|LZTA / Clear and Open Zen|https://www.lzta.org/teachers
Susan Moon|LZTA / Everyday Zen|https://www.lzta.org/teachers
Kim Mosley|LZTA / Appamada|https://www.lzta.org/teachers
Tenney Nathanson|LZTA / Desert Rain Zen|https://www.lzta.org/teachers
Myoki Marcia Nehemiah|LZTA / Two Rivers Zen Community|https://www.lzta.org/teachers
J. Lee Nelson|LZTA / Everyday Zen|https://www.lzta.org/teachers
Julie Seido Nelson|LZTA / Greater Boston Zen Center|https://www.lzta.org/teachers
Peter Nichols|LZTA / Zen Center of Philadelphia|https://www.lzta.org/teachers
Rebecca Nie|LZTA / Rebex Art Studio|https://www.lzta.org/teachers
Glenn Noblin|LZTA / Austin Zen Center|https://www.lzta.org/teachers
Barbara Joshin O'Hara|LZTA / Village Zendo|https://www.lzta.org/teachers
Martine Taikai Palmiter|LZTA / Joyful Mind Zendo|https://www.lzta.org/teachers
Joshua R. Paszkiewicz|LZTA / Blue Dragon Zen|https://www.lzta.org/teachers
Deirdre Eisho Peterson|LZTA / Red Rocks Zen Circle|https://www.lzta.org/teachers
Douglas Kaishin Phillips|LZTA / Empty Sky Sangha|https://www.lzta.org/teachers
Ann Purna Pirruccello|LZTA / Three Treasures Zen Community|https://www.lzta.org/teachers
Benjamin Mui Pumphrey|LZTA / Shenandoah Zen|https://www.lzta.org/teachers
Al Fusho Rapaport|LZTA / Open Mind Zen|https://www.lzta.org/teachers
Bernie Rhie|LZTA / Williamstown Zen Group|https://www.lzta.org/teachers
Judith Roitman|LZTA / Kansas Zen Center|https://www.lzta.org/teachers
Bob Rosenbaum|LZTA / Sacramento Ordinary Mind Zen|https://www.lzta.org/teachers
Steve Kanji Ruhl|LZTA / Yale Buddhist Sangha|https://www.lzta.org/teachers
Megan Rundel|LZTA / Crimson Gate Meditation Community|https://www.lzta.org/teachers
Greg Samuelson (Mu Chak)|LZTA / Awakened Meditation Centre, Newmarket Zen Group|https://www.lzta.org/teachers
KC Kyozen Sato|LZTA teacher listing|https://www.lzta.org/teachers
Laurie Schley Senauke|LZTA / watching my mind|https://www.lzta.org/teachers
Jeff Kågen Seul|LZTA / Full Moon Zen|https://www.lzta.org/teachers
Leland Shields|LZTA / Three Treasures Sangha of the Pacific Northwest|https://www.lzta.org/teachers
Claire Slemmer|LZTA / Ordinary Mind Zendo|https://www.lzta.org/teachers
Stephen Mugen Snyder|LZTA / Awakening Dharma|https://www.lzta.org/teachers
Andy Hoseki Solis|LZTA / Palmetto Zendo|https://www.lzta.org/teachers
Flint Sparks|LZTA / Appamada|https://www.lzta.org/teachers
John Genyo Sprague|LZTA / Green River Zen Center|https://www.lzta.org/teachers
Mike Jiun Stamper|LZTA / Open Mind Zen, Inc.|https://www.lzta.org/teachers
Ava Louise Stanton|LZTA / Just Show Up Zen Sangha|https://www.lzta.org/teachers
Jane Myogetsu Steinberg|LZTA / Everyday Zen and Upaya Zen Center|https://www.lzta.org/teachers
Mark Strathern|LZTA / Mindfulness Meditation Bedford|https://www.lzta.org/teachers
Hannah Sullivan|LZTA / Red Cedar Zen|https://www.lzta.org/teachers
Matthew Juksan Sullivan|LZTA / Awakened Meditation Centre|https://www.lzta.org/teachers
Karen Sundheim|LZTA / Berkeley Zen Center|https://www.lzta.org/teachers
Peg Syverson|LZTA / Appamada|https://www.lzta.org/teachers
Cynthia Kin Ryu Taberner|LZTA / Day Star Zendo|https://www.lzta.org/teachers
Peter Taylor|LZTA / Awakened Meditation Centre|https://www.lzta.org/teachers
Mushin Abby Terris|LZTA / Sangha Jewel Temple|https://www.lzta.org/teachers
Karen Terzano|LZTA / Ordinary Mind Zendo Finland|https://www.lzta.org/teachers
Sallie Jiko Tisdale|LZTA / Dharma Rain Zen Center|https://www.lzta.org/teachers
Andrew Tootell|LZTA / Ordinary Mind Zen Mid North Coast|https://www.lzta.org/teachers
Kyri Kengan Treiman|LZTA / Dharma Rain Zen Center / Hood River Zen|https://www.lzta.org/teachers
Larry Fuho Trussell|LZTA / Zen Community of Oregon|https://www.lzta.org/teachers
Dave Jitsusan Vititoe|LZTA / Open Mind Zen|https://www.lzta.org/teachers
Dokan Rick Wadsworth|LZTA / San Antonio Zen Center|https://www.lzta.org/teachers
Suzanne Shunryo Webber|LZTA / Green River Zen Center|https://www.lzta.org/teachers
Nancy Nanshin White|LZTA / Open Land Sangha|https://www.lzta.org/teachers
Seishu John Wiley|LZTA / Red Cedar Zen Community Bellingham Washington|https://www.lzta.org/teachers
Dr. Patricia Wolff|LZTA / Monterey Bay Zen Center|https://www.lzta.org/teachers
Domyo Burk|Bright Way Zen|https://brightwayzen.org/practice/zen-teachers/teachersbio/
Shodo Spring|SZBA teacher page|https://www.szba.org/shodo-spring
Brigitte D'Ortschy|DharmaNet contemporary Zen teachers|https://dharmanet.org/Zenteachers.htm
Taisen Deshimaru Roshi|DharmaNet contemporary Zen teachers|https://dharmanet.org/Zenteachers.htm"""


def parse_center(lineage: str) -> tuple[str, str]:
    parts = lineage.split(" / ")
    org = parts[-1].strip() if parts else lineage
    affiliation = parts[0].strip() if parts else ""
    return org, affiliation


def zen_teacher_entry(name: str, lineage: str, source: str) -> dict:
    org, affiliation = parse_center(lineage)
    display_name = re.sub(r"\s*\([^)]+\)", "", name).strip()
    id_ = slugify(display_name)
    # Handle special cases
    aliases = {
        "guo-gu": "Guo Gu",
        "dr-patricia-wolff": "Patricia Wolff",
        "unshin-sangaku-dan-joslyn-sensei": "Unshin Sangaku Dan Joslyn",
        "taisen-deshimaru-roshi": "Taisen Deshimaru",
    }
    if id_ in aliases:
        display_name = aliases[id_]
    core = [
        f"Zen practice at {org}",
        "Sitting meditation, precepts, and sangha",
        "Dharma transmission in contemporary Western Zen",
    ]
    bio = (
        f"{display_name} is a contemporary Zen teacher"
        + (f" affiliated with {affiliation}" if affiliation and affiliation != org else "")
        + f", associated with {org}. "
        + "Listed in the American Zen Teachers Association / Lay Zen Teacher Association directories."
    )
    status = "living"
    if "Deshimaru" in name or "D'Ortschy" in name:
        status = "deceased"
    entry = dict(
        id_=id_,
        name=display_name,
        folder="buddhist/zen",
        primary_tradition="Buddhism",
        sub_tradition="Zen / Soto-Rinzai synthesis",
        website=source if source.startswith("http") else "",
        core_teachings=core,
        bio=bio,
        associated_centers=[{"name": org, "location": "USA / international"}],
        lineage_chain=[affiliation, org] if affiliation else [org],
        dharma_transmission=True,
        tags=["buddhism", "zen", "lzta", "north-america", "contemporary"],
        docusaurus_category="buddhist/zen",
        profile_completeness="stub",
        sources=[source] if source else [],
    )
    if status == "deceased":
        entry["bio"] = bio.replace("is a contemporary", "was a contemporary")
    return entry


def main():
    ids = existing_ids()
    names = existing_names()
    created = []
    skipped = []

    for t in NONDUAL:
        id_ = t["id_"]
        name = t["name"]
        if id_ in ids or name.lower() in names:
            skipped.append(f"nondual:{name} ({id_})")
            continue
        folder = t.get("folder", "contemporary-nondual")
        if t.get("docusaurus_category") == "advaita-vedanta":
            folder = "advaita-vedanta"
        elif t.get("docusaurus_category") == "sufism":
            folder = "sufism"
        path = ROOT / folder / f"{id_}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        content = make_page(
            id_=id_,
            name=name,
            folder=folder,
            primary_tradition=t.get("primary_tradition", "Contemporary Nondual"),
            sub_tradition=t.get("sub_tradition", "Nonduality"),
            website=t.get("website", ""),
            core_teachings=t["core_teachings"],
            bio=t["bio"],
            associated_centers=t.get("associated_centers"),
            lineage_chain=t.get("lineage_chain"),
            teacher=t.get("teacher", ""),
            influenced_by=t.get("influenced_by"),
            tags=t.get("tags"),
            docusaurus_category=t.get("docusaurus_category", folder),
            nondual_emphasis=t.get("nondual_emphasis", "high"),
            born=t.get("born"),
            nationality=t.get("nationality", ""),
            profile_completeness=t.get("profile_completeness", "partial"),
            sources=t.get("sources"),
            books=t.get("books"),
        )
        path.write_text(content, encoding="utf-8")
        created.append(str(path.relative_to(ROOT)))

    # Skip zen teachers already in corpus by name match
    zen_existing = {n for n in names}
    zen_name_map = {
        "norman fischer": "zoketsu-norman-fischer",
        "joan halifax": "roshi-joan-halifax",
        "wendy egyoku nakao": "wendy-egyoku-nakao",
    }

    for line in ZEN_CSV.strip().split("\n"):
        name, lineage, source = line.split("|", 2)
        display = re.sub(r"\s*\([^)]+\)", "", name).strip()
        id_ = slugify(display)
        if id_ in ids:
            skipped.append(f"zen:{display} (id exists)")
            continue
        if display.lower() in zen_existing:
            skipped.append(f"zen:{display} (name exists)")
            continue
        # Wendy Johnson etc - check partial
        for existing_file in (ROOT / "buddhist" / "zen").glob("*.md"):
            if existing_file.stem.replace("-", " ") in display.lower().replace(".", ""):
                skipped.append(f"zen:{display} (file fuzzy match)")
                break
        else:
            entry = zen_teacher_entry(name, lineage, source)
            if entry["id_"] in ids:
                skipped.append(f"zen:{display} (slug exists)")
                continue
            path = ROOT / "buddhist" / "zen" / f"{entry['id_']}.md"
            content = make_page(**entry)
            path.write_text(content, encoding="utf-8")
            created.append(str(path.relative_to(ROOT)))
            ids.add(entry["id_"])

    print(f"Created {len(created)} pages")
    for c in created[:20]:
        print(f"  + {c}")
    if len(created) > 20:
        print(f"  ... and {len(created) - 20} more")
    print(f"\nSkipped {len(skipped)} duplicates")
    for s in skipped[:15]:
        print(f"  - {s}")


if __name__ == "__main__":
    main()
