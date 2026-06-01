---
id: TAXONOMY
title: Taxonomy & Ontology
sidebar_position: 99
---

# Spiritual Teachers Database — Taxonomy & Ontology

## Purpose
A comprehensive, Docusaurus-compatible knowledge base of spiritual teachers with emphasis on nondual traditions. Designed for import into Docusaurus v3, Obsidian, or relational databases.

---

## Folder / Tradition Structure

```
spiritual-teachers/
├── index.md                          # Master index (all teachers)
├── TAXONOMY.md                       # This file
├── advaita-vedanta/
│   ├── index.md
│   └── [teacher-slug].md
├── buddhist/
│   ├── index.md
│   ├── theravada/
│   │   ├── index.md
│   │   └── [teacher-slug].md
│   ├── zen/
│   │   ├── index.md
│   │   └── [teacher-slug].md
│   ├── chan/
│   │   ├── index.md
│   │   └── [teacher-slug].md
│   ├── tibetan/
│   │   ├── index.md
│   │   └── [teacher-slug].md
│   └── mahayana/
│       ├── index.md
│       └── [teacher-slug].md
├── contemporary-nondual/
│   ├── index.md
│   └── [teacher-slug].md
├── taoism/
│   ├── index.md
│   └── [teacher-slug].md
├── sufism/
│   ├── index.md
│   └── [teacher-slug].md
├── christian-mysticism/
│   ├── index.md
│   └── [teacher-slug].md
├── new-age/
│   ├── index.md
│   └── [teacher-slug].md
├── spiritual-influencers/
│   ├── index.md
│   └── [teacher-slug].md
└── other-traditions/
    ├── index.md
    ├── fourth-way/
    │   ├── index.md
    │   └── [teacher-slug].md
    ├── traditionalism/
    │   ├── index.md
    │   └── [teacher-slug].md
    ├── theosophy/
    │   ├── index.md
    │   └── [teacher-slug].md
    └── [teacher-slug].md
```

---

## Ontology: Traditions & Sub-traditions

### 1. Advaita Vedanta (Non-dualism, Hindu)
- **Classical Advaita** — Adi Shankaracharya lineage
- **Neo-Advaita** — post-Ramana radical pointers (Papaji, Gangaji, Mooji, Tolle)
- **Kashmir Shaivism** — Abhinavagupta, Lakshman Joo
- **Shaiva Siddhanta**
- **Integral Vedanta** — Aurobindo, Mother Mirra

### 2. Buddhism
- **Theravada** — Vipassana, Forest tradition (Thai, Burmese, Sri Lankan)
- **Zen** — Japanese Rinzai, Soto
- **Chan** — Chinese source tradition
- **Tibetan / Vajrayana** — Gelug, Kagyu, Nyingma, Sakya, Bon
- **Mahayana** — Pure Land, Huayan, Tiantai
- **Secular Buddhism** — contemporary mindfulness-oriented teachers

### 3. Contemporary Nondual
- **Neo-Advaita / Satsang movement**
- **Integral Spirituality** — Ken Wilber, Andrew Cohen
- **Science & Nonduality (SAND)**
- **Direct Path** — Greg Goode, Francis Lucille
- **Perennial Philosophy** — Aldous Huxley lineage

### 4. Taoism
- **Classical Taoism** — Lao Tzu, Zhuangzi
- **Religious Taoism** — Quanzhen, Zhengyi
- **Contemporary Taoism**

### 5. Sufism
- **Chishti Order**
- **Naqshbandi Order**
- **Mevlevi Order** — Rumi lineage
- **Qadiri Order**
- **Universal Sufism** — Inayat Khan lineage

### 6. Christian Mysticism
- **Rhineland Mysticism** — Meister Eckhart, Hildegard
- **Hesychasm** — Eastern Orthodox contemplatives
- **Carmelite** — John of the Cross, Teresa of Ávila
- **Franciscan**
- **Contemporary Christian Mysticism** — Thomas Merton, Richard Rohr

### 7. Other Traditions
- **Jewish Mysticism / Kabbalah**
- **Shamanic / Indigenous** — e.g. Dhyani Ywahoo (Sunray)
- **Integral / Perennial**
- **Jainism**
- **Sikhism**
- **Fourth Way** (`other-traditions/fourth-way/`) — Gurdjieff–Ouspensky Work and heirs: George Gurdjieff, P.D. Ouspensky (see also root `other-traditions/`), Madame Ouspensky, Alfred Orage, Colin de Ropp, John G. Bennett, Jeanne de Salzmann, Leon Maclaren
- **Traditionalism** (`other-traditions/traditionalism/`) — Perennialist / Guénonian line: René Guénon, Frithjof Schuon, Titus Burckhardt, Ivan Agueli
- **Theosophy** (`other-traditions/theosophy/`) — Theosophical Society and proto–New Age esotericism: Helena Blavatsky, Henry Steel Olcott

Profiles sourced from Andrew Rawlinson's *The Book of Enlightened Masters* (1997) carry the tag `rawlinson-enlightened-masters` and cite [Internet Archive](https://archive.org/details/bookofenlightene00rawl).

### 8. New Age
Authors, channelers, and movement leaders in the New Age marketplace — Law of Attraction, channeling, holistic wellness, ascended masters, and related contemporary movements. Distinct from classical lineage teachers.

- **Law of Attraction** — Rhonda Byrne, Esther Hicks, Neville Goddard
- **Channeling** — Neale Donald Walsch, Lee Carroll, J. Z. Knight
- **Holistic wellness** — Deepak Chopra, Joe Dispenza, Caroline Myss
- **Ascended masters / Theosophy** — Elizabeth Clare Prophet, Alice Bailey lineage
- **Eclectic / Integral New Age** — Sadhguru, Sri Sri Ravi Shankar, Marianne Williamson

### 9. Spiritual Influencers
Figures influential in the spiritual marketplace who are not primarily lineage teachers — media personalities, scholars, psychologists, activists, artists, and public intellectuals shaping popular spirituality.

- **Media / Celebrity** — Oprah Winfrey, Jay Shetty, Gwyneth Paltrow
- **Psychology / Wellness** — Gabor Maté, Bessel van der Kolk, Daniel Goleman
- **Scholars / Authors** — Karen Armstrong, Elaine Pagels, Pico Iyer
- **Activists / Public figures** — Jane Goodall, Greta Thunberg, Vandana Shiva
- **Contemplative voices** — Brian McLaren, Matthew Fox, Parker Palmer

---

## Teacher Profile Schema (YAML Frontmatter)

```yaml
---
# === IDENTITY ===
id: rupert-spira                        # unique slug (kebab-case)
name: Rupert Spira
name_other_scripts:                     # name in native scripts
  - "रूपर्ट स्पीरा"
known_also_as: []                       # aliases, honorifics
photo_url: ""
born: 1960                              # year or YYYY-MM-DD
died:                                   # null if living
status: living                          # living | deceased | unknown

# === LOCATION ===
nationality: British
birth_place: "London, UK"
current_location: "England, UK"
associated_centers:
  - name: "The Guild of Potters"
    location: "Shropshire, UK"

# === TRADITION & LINEAGE ===
primary_tradition: Advaita Vedanta
sub_tradition: Neo-Advaita / Direct Path
school: Direct Path
lineage_chain:                          # oldest → newest
  - Ramana Maharshi
  - Atmananda Krishna Menon
  - Jean Klein
  - Francis Lucille
  - Rupert Spira
teacher: Francis Lucille                # primary root teacher
dharma_transmission: false             # formal transmission (Zen/Tibetan)
transmission_from:                     # if applicable

# === TEACHINGS ===
core_teachings:
  - Non-dual awareness
  - The nature of experience
  - "I Am" as the basis of consciousness
  - Art and spirituality
approach: Direct inquiry, satsang, retreat
teaching_style: [inquiry, guided-meditation, satsang, lecture]
key_concepts:
  - Awareness
  - Consciousness
  - Present moment
  - The "I Am"

# === LANGUAGES ===
languages_spoken: [English, French]
languages_taught_in: [English]
teachings_translated_to: [Spanish, German, French, Dutch, Portuguese]

# === MEDIA & PRESENCE ===
website: "https://rupertspira.com"
youtube: "https://youtube.com/@RupertSpira"
podcast: ""
social:
  instagram: ""
  facebook: ""
online_teachings: true
retreat_center_url: ""

# === BIBLIOGRAPHY ===
books:
  - title: "The Transparency of Things"
    year: 2008
    isbn: "978-1590560815"
  - title: "Presence: The Art of Peace and Happiness"
    year: 2011
    isbn: "978-1908664013"
  - title: "Being Aware of Being Aware"
    year: 2017
    isbn: "978-1626258518"
  - title: "The Nature of Consciousness"
    year: 2017
    isbn: "978-1626258525"
audio_teachings: []
video_series: []

# === RELATIONSHIPS ===
notable_students: []
influenced_by: [Ramana Maharshi, Jean Klein, Francis Lucille, Nisargadatta Maharaj]
influences: []
contemporaries: [Francis Lucille, Mooji, Adyashanti, Gangaji]

# === CLASSIFICATION ===
tags:
  - nondual
  - consciousness
  - direct-path
  - satsang
  - contemporary
era: contemporary                       # ancient | classical | medieval | modern | contemporary
nondual_emphasis: high                  # high | moderate | contextual
profile_type: teacher                    # teacher | influencer | new-age-leader
docusaurus_category: advaita-vedanta

# === METADATA ===
profile_completeness: full             # stub | partial | full
last_updated: 2026-05-31
sources: []
---
```

---

## Taxonomy: Tags Reference

### By Era
- `ancient` — pre-500 CE
- `classical` — 500–1500 CE
- `medieval` — 1000–1700 CE
- `modern` — 1700–1950
- `contemporary` — 1950–present

### By Teaching Approach
- `satsang` — question-and-answer meetings
- `inquiry` — self-inquiry (Ramana-style)
- `vipassana` — insight meditation
- `zazen` — Zen sitting
- `dzogchen` — Tibetan direct pointing
- `mahamudra` — Tibetan pointing-out
- `koan` — Zen koan training
- `retreat` — primarily retreat-based
- `online` — primarily online teacher
- `somatic` — body-based approaches
- `devotional` — bhakti, prayer-based
- `integral` — Ken Wilber AQAL framework

### By Nondual Emphasis
- `high` — nonduality is the central, explicit message
- `moderate` — nonduality is present but embedded in other frameworks
- `contextual` — nonduality as one aspect of broader spiritual path

### By Status
- `living`
- `deceased`

### By Geographical Region
- `india` / `south-asia`
- `east-asia` (China, Japan, Korea, Vietnam, Tibet)
- `southeast-asia` (Burma, Thailand, Sri Lanka)
- `north-america`
- `europe`
- `middle-east`
- `latin-america`
- `global` (no fixed base or worldwide presence)

---

## Docusaurus Integration Notes

1. Each `.md` file's frontmatter is Docusaurus-compatible.
2. Sidebar is auto-generated from folder structure + `_category_.json` files.
3. `id` field maps to the Docusaurus doc id.
4. Tags are surfaced via Docusaurus tag pages.
5. For database import, parse YAML frontmatter with `gray-matter` (Node.js) or `python-frontmatter`.

### Sample `_category_.json`
```json
{
  "label": "Advaita Vedanta",
  "position": 1,
  "link": {
    "type": "doc",
    "id": "advaita-vedanta/index"
  }
}
```

---

## Relationship Graph Concepts

Teachers are connected by:
- **Lineage** (`lineage_chain`) — direct transmission
- **Influence** (`influenced_by`) — acknowledged influences
- **Contemporary** (`contemporaries`) — same era/circle
- **Student** (`notable_students`) — who they taught

This enables graph visualizations (e.g., in Obsidian or a D3.js network).
