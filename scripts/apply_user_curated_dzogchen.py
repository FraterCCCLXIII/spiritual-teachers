#!/usr/bin/env python3
"""Apply user-curated Dzogchen teacher list: create missing profiles and enrich metadata."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"

# Import profile builder from existing Dzogchen import
sys.path.insert(0, str(Path(__file__).parent))
from import_dzogchen_teachers import make_profile, yaml_quote  # noqa: E402

TRAD_SUB = {
    "nyingma": "Tibetan / Vajrayana / Nyingma / Dzogchen",
    "kagyu": "Tibetan / Vajrayana / Kagyu / Dzogchen",
    "rime": "Tibetan / Vajrayana / Rimé / Dzogchen",
    "gelug": "Tibetan / Vajrayana / Gelug / Dzogchen",
    "bon": "Tibetan / Vajrayana / Bön / Dzogchen",
    "western": "Tibetan / Vajrayana / Dzogchen",
}

SLUG_MAP: dict[str, str] = {
    "Chökyi Nyima Rinpoche": "chokyi-nyima-rinpoche",
    "Tsoknyi Rinpoche": "tsoknyi-rinpoche",
    "Yongey Mingyur Rinpoche": "yongey-mingyur-rinpoche",
    "Shechen Rabjam Rinpoche": "shechen-rabjam",
    "Kyabgön Phakchok Rinpoche": "kyabgon-phakchok-rinpoche",
    "Dzigar Kongtrul Rinpoche": "dzigar-kongtrul-rinpoche",
    "Khenpo Tsewang Dongyal Rinpoche": "khenpo-tsewang-dongyal",
    "Khenchen Tsewang Gyatso Rinpoche": "khenchen-tsewang-gyatso",
    "Anam Thubten": "anam-thubten",
    "Anyen Rinpoche": "anyen-rinpoche",
    "Orgyen Chowang Rinpoche": "orgyen-chowang",
    "Pema Khandro": "pema-khandro",
    "Alak Zenkar Rinpoche": "alak-zenkar-rinpoche",
    "Ranyak Patrul Rinpoche": "dzogchen-ranyak-patrul-rinpoche",
    "Kilung Rinpoche": "kilung-rinpoche",
    "Lama Lena": "lama-lena",
    "Lama Dechen Yeshe Wangmo": "lama-dechen-yeshe-wangmo",
    "Khemsar Rinpoche": "khemsar-rinpoche",
    "Chaphur Rinpoche": "chaphur-rinpoche",
    "Khenpo Namdrol Rinpoche": "khenpo-namdrol-rinpoche",
    "Lama Jigme": "lama-jigme-rinpoche",
    "Lama Sonam Tsering": "lama-sonam-tsering",
    "Lama Thubten Nima (Gape Lama)": "lama-thubten-nima",
    "Tulku Thadral": "tulku-thadral",
    "Orgyen Jigme Rinpoche": "orgyen-jigme-rinpoche",
    "Chakung Jigme Wangdrak Rinpoche": "chakung-jigme-wangdrak",
    "Namkha Drimed Rinpoche": "namkha-drimed",
    "Katok Moktsa Rinpoche": "katok-moktsa",
    "Lhalung Sungtrul Rinpoche": "lhalung-sungtrul",
    "Lho Ontül Rinpoche": "lho-ontul",
    "Bardor Tulku Rinpoche": "third-bardor-tulku-rinpoche",
    "Khenpo Sönam Tobgyal": "khenpo-sonam-tobgyal",
    "Lama Drimed Lodro": "lama-drimed-lodro",
    "Lama Drimed Norbu": "lama-drimed-norbu",
    "Tulku Dakpa Rinpoche": "tulku-dakpa",
    "Tulku Sang-ngag": "tulku-sang-ngag",
    "Rigdzin Dorjee Rinpoche": "rigdzin-dorjee-rinpoche",
    "Rahob Tulku": "rahob-tulku",
    "Kyabje Namkhai Nyingpo": "kyabje-namkhai-nyingpo-rinpoche",
    "Chamtrul Rinpoche": "chamtrul-rinpoche",
    "Jigme Tromge Rinpoche": "jigme-tromge",
    "Sangye Nyenpa Rinpoche": "sangye-nyenpa",
    "Karma Lhundup Rinpoche": "karma-lhundup",
    "Gangteng Tulku Rinpoche": "gangteng-tulku",
    "Dungse Rigdzin Dorje Rinpoche": "dungse-rigdzin-dorje",
    "Khandro Rinpoche": "khandro-rinpoche",
    "Gyurmey Pema": "gyurmey-pema",
    "Sridhar Rana Rinpoche": "sridhar-rana",
    "Lama Namdrol Zangpo": "lama-namdrol-zangpo",
    "Lama Justin von Bujdoss": "lama-justin-von-bujdoss",
    "Khenchen Pema Sherab": "khenchen-pema-sherab",
    "Orgyen Tobgyal Rinpoche": "orgyen-tobgyal",
    "Tulku Ridgzin Pema Rinpoche": "tulku-ridgzin-pema-rinpoche",
    "Neten Chokling Rinpoche": "neten-chokling",
    "Ringu Tulku Rinpoche": "ringu-tulku-rinpoche",
    "Lama Wangdor Rinpoche": "lama-wangdor",
    "Lama Tenzin Samphel": "lama-tenzin-samphel",
    "Lama Jigme Tenzin": "lama-jigme-tenzin-yonphula",
    "Lama Tempa Dukte": "lama-tempa-dukte",
    "Dungzin Garab Dorje": "dungzin-garab-dorje",
    "Garab Dorje Rinpoche": "dungsey-garab-dorje-rinpoche",
    "Bhakha Tulku Rinpoche": "bhakha-tulku",
    "Chongtul Rinpoche": "chongtul-rinpoche",
    "Lachen Gomchen Rinpoche": "lachen-gomchen-rinpoche",
    "Drupon Thinley Ningpo": "drupon-thinley-ningpo",
    "Lopon Jigme Thutop Namgyal": "lopon-jigme-thutop-namgyal",
    "Ngawang Jigdral Rinpoche": "ngawang-jigdral-rinpoche",
    "Khyentse Yangsi Rinpoche": "khyentse-yangsi",
    "Dzogchen Ponlop Rinpoche": "dzogchen-ponlop-rinpoche",
    "Garchen Rinpoche": "garchen-rinpoche",
    "Dzongsar Jamyang Khyentse Rinpoche": "dzongsar-khyentse",
    "Tenzin Gyatso, 14th Dalai Lama": "dalai-lama",
    "Lopön Tenzin Namdak Rinpoche": "lopon-tenzin-namdak",
    "Tenzin Wangyal Rinpoche": "tenzin-wangyal-rinpoche",
    "Lungtok Dawa Dhargyal Rinpoche": "34th-menri-trizin",
    "Khenchen Tenpa Yungdrung Rinpoche": "khenchen-tenpa-yungdrung",
    "Geshe YongDong Losar": "geshe-yongdong",
    "Geshe Dangsong Namgyal": "geshe-dangsong-namgyal",
    "Geshe Sonam (Bön)": "geshe-ngawang-sonam",
    "Nida Chenagtsang": "nida-chenagtsang",
    "Ngakchang Rinpoche": "ngakchang-rinpoche",
    "Latri Nyima Dakpa Rinpoche": "latri-nyima-dakpa",
    "Lopon Ogyan Tenzin": "lopon-ogyan-tenzin",
    "Yogi Prabodha Jnana": "yogi-prabodha-jnana",
    "Yogini Abhaya Devi": "yogini-abhaya-devi",
    "B. Alan Wallace": "b-allan-wallace",
    "Lama Surya Das": "surya-das",
    "James Low": "james-low",
    "Keith Dowman": "keith-dowman",
    "Erik Pema Kunsang": "erik-pema-kunsang",
    "Ācārya Malcolm Smith": "malcolm-smith",
    "Jean-Luc Achard": "jean-luc-achard",
    "Jim Valby": "jim-valby",
    "Elias Capriles": "elias-capriles",
    "Lama Tsultrim Allione": "tsultrim-allione",
    "Lama Tony Duff": "lama-tony-duff",
    "Daniel Brown": "daniel-brown",
    "Elizabeth Mattis Namgyel": "elizabeth-mattis-namgyel",
}

TEACHERS = [
    {"name": "Chökyi Nyima Rinpoche", "birth": "1951", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "Nepal", "website": "shedrub.org", "notes": "Son of Tulku Urgyen; abbot of Ka-Nying Shedrup Ling, Kathmandu"},
    {"name": "Tsoknyi Rinpoche", "birth": "1966", "tradition": "Nyingma / Drukpa Kagyu", "trad": "nyingma", "location": "Nepal / USA", "website": "tsoknyirinpoche.org", "notes": "Son of Tulku Urgyen; teaches widely in the West"},
    {"name": "Yongey Mingyur Rinpoche", "birth": "1975", "tradition": "Nyingma / Karma Kagyu", "trad": "nyingma", "location": "India / International", "website": "tergar.org", "notes": "Son of Tulku Urgyen; founder of Tergar International"},
    {"name": "Shechen Rabjam Rinpoche", "birth": "1960", "tradition": "Nyingma", "trad": "nyingma", "location": "Nepal", "website": "shechen.org", "notes": "Abbot of Shechen Monastery; grandson of Dilgo Khyentse Rinpoche"},
    {"name": "Kyabgön Phakchok Rinpoche", "birth": "1981", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "Nepal / International", "website": "phakchokrinpoche.org", "notes": "Son of Tsikey Chokling Rinpoche; active global teacher"},
    {"name": "Dzigar Kongtrul Rinpoche", "birth": "1964", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "USA", "website": "mangalashribhuti.org", "notes": "Founder of Mangala Shri Bhuti; teaches Longchen Nyingtik"},
    {"name": "Khenpo Tsewang Dongyal Rinpoche", "birth": "1950", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "padmasambhava.org", "notes": "Co-director of Padmasambhava Buddhist Center"},
    {"name": "Khenchen Tsewang Gyatso Rinpoche", "birth": "1954", "tradition": "Nyingma", "trad": "nyingma", "location": "India / USA", "website": "—", "notes": "Born Lhodrak, Tibet; acharya from Central Institute of Higher Tibetan Studies"},
    {"name": "Anam Thubten", "birth": "1958", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "anamthubten.com", "notes": "Based in Point Richmond, CA; accessible Western-oriented teacher"},
    {"name": "Anyen Rinpoche", "birth": "1970s", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "anyenrinpoche.com", "notes": "Student of Khenpo Jigme Phuntsok"},
    {"name": "Orgyen Chowang Rinpoche", "birth": "1970s", "tradition": "Nyingma / Dzogchen", "trad": "nyingma", "location": "USA", "website": "orgyenchowang.com", "notes": "Author of Our Pristine Mind; active retreat teacher"},
    {"name": "Pema Khandro", "birth": "1975", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "pemakhandro.com", "notes": "Tulku & scholar; founder of Buddhist Studies Institute"},
    {"name": "Alak Zenkar Rinpoche", "birth": "1943", "tradition": "Nyingma", "trad": "nyingma", "location": "Tibet / USA", "website": "—", "notes": "Renowned scholar; Director of Paltseg Tibetan Rare Texts Research Center"},
    {"name": "Ranyak Patrul Rinpoche", "birth": "1970s", "tradition": "Nyingma", "trad": "nyingma", "location": "Tibet / International", "website": "—", "notes": "Lineage holder; active teaching schedule"},
    {"name": "Kilung Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "kilung.org", "notes": "Based in USA; Nyingma lineage holder"},
    {"name": "Lama Lena", "birth": "1950s", "tradition": "Nyingma / Dzogchen", "trad": "nyingma", "location": "USA", "website": "lamalenateachings.com", "notes": "Western Dzogchen teacher in the Nyingma lineage"},
    {"name": "Lama Dechen Yeshe Wangmo", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "—", "notes": "Senior Western Nyingma practitioner and teacher"},
    {"name": "Khemsar Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "—", "notes": "Included in multiple living-teachers catalogs"},
    {"name": "Chaphur Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "India / USA", "website": "—", "notes": "Nyingma lineage holder"},
    {"name": "Khenpo Namdrol Rinpoche", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "—", "notes": "Senior Nyingma khenpo; widely cited in Dzogchen teaching contexts"},
    {"name": "Lama Jigme", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "France", "website": "—", "notes": "Teacher in Nyingma tradition; Europe-based"},
    {"name": "Lama Sonam Tsering", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "International", "website": "—", "notes": "Nyingma teacher; appears in community catalogs"},
    {"name": "Lama Thubten Nima (Gape Lama)", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "Nepal", "website": "—", "notes": "Nyingma teacher; active teaching role"},
    {"name": "Tulku Thadral", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "Tibet / Nepal", "website": "—", "notes": "Nyingma tulku; cited in multiple recent sources"},
    {"name": "Orgyen Jigme Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "France", "website": "—", "notes": "Son of Dilgo Khyentse Rinpoche; France-based"},
    {"name": "Chakung Jigme Wangdrak Rinpoche", "birth": "1970s", "tradition": "Nyingma", "trad": "nyingma", "location": "Nepal", "website": "—", "notes": "Nyingma lineage holder"},
    {"name": "Namkha Drimed Rinpoche", "birth": "1938", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "—", "notes": "Senior Nyingma master; head of Ripa lineage"},
    {"name": "Katok Moktsa Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "India / International", "website": "—", "notes": "From Katok monastery; active Dzogchen teacher"},
    {"name": "Lhalung Sungtrul Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "—", "notes": "Nyingma teacher in community catalogs"},
    {"name": "Lho Ontül Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "Bhutan / India", "website": "—", "notes": "Nyingma teacher from Bhutan"},
    {"name": "Bardor Tulku Rinpoche", "birth": "1950s", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "USA", "website": "—", "notes": "Karma Triyana Dharmachakra, Woodstock NY"},
    {"name": "Khenpo Sönam Tobgyal", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "—", "notes": "Nyingma khenpo; appears in teacher catalogs"},
    {"name": "Lama Drimed Lodro", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "—", "notes": "Western Nyingma teacher"},
    {"name": "Lama Drimed Norbu", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "—", "notes": "Listed in community Dzogchen teacher catalogs"},
    {"name": "Tulku Dakpa Rinpoche", "birth": "1970s", "tradition": "Nyingma", "trad": "nyingma", "location": "International", "website": "—", "notes": "Nyingma tulku; active teacher"},
    {"name": "Tulku Sang-ngag", "birth": "1970s", "tradition": "Nyingma", "trad": "nyingma", "location": "International", "website": "—", "notes": "Nyingma tulku"},
    {"name": "Rigdzin Dorjee Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "—", "notes": "Nyingma teacher in contemporary catalogs"},
    {"name": "Rahob Tulku", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "—", "notes": "Nyingma lineage; appears in current teacher lists"},
    {"name": "Kyabje Namkhai Nyingpo", "birth": "1940s", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "—", "notes": "Senior Nyingma master"},
    {"name": "Chamtrul Rinpoche", "birth": "1971", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "chamtrul.com", "notes": "Author of Tibetan Buddhism Path to Enlightenment; active global teacher"},
    {"name": "Jigme Tromge Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "India / USA", "website": "—", "notes": "From Chagdud Gonpa lineage; son of Chagdud Tulku Rinpoche"},
    {"name": "Sangye Nyenpa Rinpoche", "birth": "1964", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "India", "website": "—", "notes": "11th Sangye Nyenpa; recognized by Karmapa; active teacher"},
    {"name": "Karma Lhundup Rinpoche", "birth": "1960s", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "India", "website": "—", "notes": "Listed in contemporary Dzogchen teaching catalogs"},
    {"name": "Gangteng Tulku Rinpoche", "birth": "1955", "tradition": "Nyingma", "trad": "nyingma", "location": "Bhutan", "website": "yeshekhorlo.com", "notes": "9th Gangteng Tulku; master of Pema Lingpa's Dzogchen teachings in Bhutan"},
    {"name": "Dungse Rigdzin Dorje Rinpoche", "birth": "1970s", "tradition": "Nyingma", "trad": "nyingma", "location": "Bhutan / International", "website": "—", "notes": "Son of Kunzang Dechen Lingpa Rinpoche; active Dzogchen teacher"},
    {"name": "Khandro Rinpoche", "birth": "1967", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "khandro.net", "notes": "Jetsün Khandro Rinpoche; founder of Samten Tse Retreat Centre"},
    {"name": "Gyurmey Pema", "birth": "1980s", "tradition": "Nyingma", "trad": "nyingma", "location": "International", "website": "—", "notes": "Young Nyingma lineage holder"},
    {"name": "Sridhar Rana Rinpoche", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "Nepal", "website": "—", "notes": "Nepal-based Nyingma teacher"},
    {"name": "Lama Namdrol Zangpo", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "International", "website": "—", "notes": "Nyingma teacher listed in contemporary catalogs"},
    {"name": "Lama Justin von Bujdoss", "birth": "1970s", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "—", "notes": "Western Nyingma teacher; lama in the Karma Kagyu / Nyingma tradition"},
    {"name": "Khenchen Pema Sherab", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "India / USA", "website": "—", "notes": "Senior khenpo; teaches in Rigpa's program"},
    {"name": "Orgyen Tobgyal Rinpoche", "birth": "1951", "tradition": "Nyingma", "trad": "nyingma", "location": "India / International", "website": "orgyentobgyal.com", "notes": "Master of Chokling Tersar; biographer of Guru Rinpoche lineage holders"},
    {"name": "Tulku Ridgzin Pema Rinpoche", "birth": "1970s", "tradition": "Nyingma", "trad": "nyingma", "location": "International", "website": "—", "notes": "Listed among Rigpa-affiliated teachers"},
    {"name": "Neten Chokling Rinpoche", "birth": "1973", "tradition": "Nyingma", "trad": "nyingma", "location": "India / International", "website": "choklingtersar.com", "notes": "4th Neten Chokling; filmmaker and lineage holder"},
    {"name": "Ringu Tulku Rinpoche", "birth": "1952", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "India / International", "website": "bodhicharya.org", "notes": "Founder of Bodhicharya; widely traveled teacher"},
    {"name": "Lama Wangdor Rinpoche", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "—", "notes": "Senior Nyingma teacher; listed in living-teacher catalogs"},
    {"name": "Lama Tenzin Samphel", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "—", "notes": "Nyingma teacher in community directories"},
    {"name": "Lama Jigme Tenzin", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "International", "website": "—", "notes": "Nyingma teacher; appears in living-teachers lists"},
    {"name": "Lama Tempa Dukte", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "International", "website": "—", "notes": "Nyingma teacher in community catalogs"},
    {"name": "Dungzin Garab Dorje", "birth": "1980s", "tradition": "Nyingma", "trad": "nyingma", "location": "Bhutan", "website": "—", "notes": "Young lineage holder from Dudjom and Thinley Norbu lineage"},
    {"name": "Garab Dorje Rinpoche", "birth": "1970s", "tradition": "Nyingma", "trad": "nyingma", "location": "Bhutan / International", "website": "—", "notes": "Son of Thinley Norbu; active Dudjom Tersar teacher"},
    {"name": "Bhakha Tulku Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "Bhutan", "website": "—", "notes": "Bhutanese Nyingma teacher; listed in contemporary catalogs"},
    {"name": "Chongtul Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "—", "notes": "Nyingma teacher based in the West"},
    {"name": "Lachen Gomchen Rinpoche", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "India / Sikkim", "website": "—", "notes": "Nyingma teacher; listed in contemporary catalogs"},
    {"name": "Drupon Thinley Ningpo", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "International", "website": "—", "notes": "Retreat master; Nyingma Dzogchen teacher"},
    {"name": "Lopon Jigme Thutop Namgyal", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "International", "website": "—", "notes": "Nyingma lopon; appears in Dzogchen teacher catalogs"},
    {"name": "Ngawang Jigdral Rinpoche", "birth": "1950s", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "—", "notes": "Nyingma teacher; listed in contemporary catalogs"},
    {"name": "Khyentse Yangsi Rinpoche", "birth": "1993", "tradition": "Nyingma / Rimé", "trad": "nyingma", "location": "India / Bhutan", "website": "khyentseyangsi.org", "notes": "Recognized reincarnation of Dilgo Khyentse Rinpoche; now actively teaching"},
    {"name": "Dzogchen Ponlop Rinpoche", "birth": "1965", "tradition": "Karma Kagyu / Nyingma", "trad": "kagyu", "location": "USA", "website": "dpr.info", "notes": "Founder of Nalandabodhi; widely published author"},
    {"name": "Garchen Rinpoche", "birth": "1936", "tradition": "Drikung Kagyu / Nyingma", "trad": "kagyu", "location": "USA / International", "website": "garchen.net", "notes": "Survived 20 yrs Chinese imprisonment; renowned for Dzogchen transmission"},
    {"name": "Dzongsar Jamyang Khyentse Rinpoche", "birth": "1961", "tradition": "Rimé / Sakya-Nyingma", "trad": "rime", "location": "Bhutan / International", "website": "khyentsefoundation.org", "notes": "Author, filmmaker; one of the most recognized contemporary teachers"},
    {"name": "Tenzin Gyatso, 14th Dalai Lama", "birth": "1935", "tradition": "Gelug / Dzogchen transmissions", "trad": "gelug", "location": "India", "website": "dalailama.com", "notes": "Frequently listed as a Dzogchen transmission holder in modern teaching contexts"},
    {"name": "Lopön Tenzin Namdak Rinpoche", "birth": "1926", "tradition": "Yungdrung Bön", "trad": "bon", "location": "Nepal", "website": "ligmincha.org", "notes": "The most senior living Bön master; founder of Triten Norbutse Monastery"},
    {"name": "Tenzin Wangyal Rinpoche", "birth": "1961", "tradition": "Yungdrung Bön", "trad": "bon", "location": "USA", "website": "ligmincha.org", "notes": "Founder of Ligmincha International; widely published Western Bön teacher"},
    {"name": "Lungtok Dawa Dhargyal Rinpoche", "birth": "1968", "tradition": "Yungdrung Bön", "trad": "bon", "location": "India", "website": "menri.org", "notes": "34th Menri Trizin; head of Menri Monastery, Dolanji, India"},
    {"name": "Khenchen Tenpa Yungdrung Rinpoche", "birth": "1969", "tradition": "Yungdrung Bön", "trad": "bon", "location": "Nepal", "website": "shenten.org", "notes": "Abbot of Triten Norbutse Monastery; co-founder of Shenten Dargye Ling, France"},
    {"name": "Geshe YongDong Losar", "birth": "1969", "tradition": "Yungdrung Bön", "trad": "bon", "location": "Canada", "website": "sherabchammaling.org", "notes": "Born in Ngawa County; founder of Sherab Chamma Ling, BC, Canada"},
    {"name": "Geshe Dangsong Namgyal", "birth": "1960s", "tradition": "Yungdrung Bön", "trad": "bon", "location": "International", "website": "—", "notes": "Bön teacher; listed in contemporary Dzogchen catalogs"},
    {"name": "Geshe Sonam (Bön)", "birth": "1960s", "tradition": "Yungdrung Bön", "trad": "bon", "location": "International", "website": "—", "notes": "Bön Geshe; Dzogchen teacher"},
    {"name": "Nida Chenagtsang", "birth": "1971", "tradition": "Bön / Tibetan medicine", "trad": "bon", "location": "International", "website": "sorig.com", "notes": "Author and founder of Sorig Khang; Tibetan medicine & Bön Dzogchen"},
    {"name": "Ngakchang Rinpoche", "birth": "1952", "tradition": "Nyingma / Bön lineage", "trad": "bon", "location": "UK / International", "website": "aroter.org", "notes": "Recognized by Dudjom Rinpoche; founder of Sang-ngak-chö-dzong"},
    {"name": "Latri Nyima Dakpa Rinpoche", "birth": "1960s", "tradition": "Yungdrung Bön", "trad": "bon", "location": "International", "website": "latrinytmadakpa.org", "notes": "Bön Dzogchen teacher; regular tours of Europe and USA"},
    {"name": "Lopon Ogyan Tenzin", "birth": "1950s", "tradition": "Yungdrung Bön", "trad": "bon", "location": "Nepal", "website": "—", "notes": "Senior Bön lopon at Triten Norbutse"},
    {"name": "Yogi Prabodha Jnana", "birth": "1960s", "tradition": "Bön / Dzogchen", "trad": "bon", "location": "International", "website": "—", "notes": "Bön Dzogchen yogi; listed in contemporary catalogs"},
    {"name": "Yogini Abhaya Devi", "birth": "1960s", "tradition": "Bön / Dzogchen", "trad": "bon", "location": "International", "website": "—", "notes": "Female Bön Dzogchen teacher; listed in contemporary catalogs"},
    {"name": "B. Alan Wallace", "birth": "1950", "tradition": "Nyingma-oriented Western teacher", "trad": "western", "location": "USA / International", "website": "alanwallace.org", "notes": "Founder of Santa Barbara Institute; prolific scholar and translator"},
    {"name": "Lama Surya Das", "birth": "1950", "tradition": "Nyingma-oriented Western teacher", "trad": "western", "location": "USA", "website": "dzogchen.org", "notes": "Founder of Dzogchen Foundation; lineage holder; author"},
    {"name": "James Low", "birth": "1945", "tradition": "Dzogchen / nonsectarian", "trad": "western", "location": "UK", "website": "simplybeing.co.uk", "notes": "Student of Chhimed Rigdzin Rinpoche; teacher in Europe"},
    {"name": "Keith Dowman", "birth": "1945", "tradition": "Nyingma translator / teacher", "trad": "western", "location": "UK / International", "website": "keithdowman.net", "notes": "Major translator of Dzogchen texts; active teacher and author"},
    {"name": "Erik Pema Kunsang", "birth": "1951", "tradition": "Nyingma translator / teacher", "trad": "western", "location": "Denmark / Nepal", "website": "lotsawahouse.org", "notes": "Prolific translator; long-time student of Chökyi Nyima Rinpoche"},
    {"name": "Ācārya Malcolm Smith", "birth": "1960s", "tradition": "Nyingma translator / teacher", "trad": "western", "location": "USA", "website": "lotsawahouse.org", "notes": "Translator and Dzogchen teacher; Vajrayana.com community"},
    {"name": "Jean-Luc Achard", "birth": "1960s", "tradition": "Nyingma scholar / teacher", "trad": "western", "location": "France", "website": "—", "notes": "CNRS researcher; major Dzogchen scholar and teacher"},
    {"name": "Jim Valby", "birth": "1950s", "tradition": "Dzogchen Community", "trad": "western", "location": "USA", "website": "—", "notes": "Long-time student of Namkhai Norbu Rinpoche; authorized instructor"},
    {"name": "Elias Capriles", "birth": "1950", "tradition": "Dzogchen / scholar", "trad": "western", "location": "Venezuela / International", "website": "—", "notes": "Philosopher, author, Dzogchen teacher; student of Namkhai Norbu"},
    {"name": "Lama Tsultrim Allione", "birth": "1947", "tradition": "Nyingma-oriented Western teacher", "trad": "western", "location": "USA", "website": "taramandala.org", "notes": "Founder of Tara Mandala Retreat Center; author of Women of Wisdom"},
    {"name": "Lama Tony Duff", "birth": "1950s", "tradition": "Nyingma / Kagyu translator-teacher", "trad": "western", "location": "New Zealand / Nepal", "website": "tibet.dharmabook.com", "notes": "Prolific translator of Tibetan Buddhist texts; founder of Padma Karpo Translation Committee"},
    {"name": "Daniel Brown", "birth": "1947", "tradition": "Nyingma-lineage Western teacher", "trad": "western", "location": "USA", "website": "—", "notes": "Clinical psychologist; authorized by Pema Wangyal and Gyatrul Rinpoche"},
    {"name": "Elizabeth Mattis Namgyel", "birth": "1960s", "tradition": "Nyingma / Kagyu Western teacher", "trad": "western", "location": "USA", "website": "elizabethnamgyel.com", "notes": "Author of The Power of an Open Question; teaches in Dzigar Kongtrul's lineage"},
]

STUB_BIO = re.compile(
    r"spiritual teacher documented on Wikipedia|^\s*$",
    re.I,
)


def normalize_website(url: str) -> str:
    url = (url or "").strip()
    if not url or url in {"—", "-", "n/a"}:
        return ""
    if not url.startswith("http"):
        return f"https://{url}"
    return url


def normalize_born(birth: str) -> str | None:
    birth = (birth or "").strip()
    if not birth or re.search(r"s$", birth):
        return None
    if birth.isdigit() and len(birth) == 4:
        return birth
    return None


def is_stub(text: str) -> bool:
    if re.search(r"^profile_completeness:\s*stub", text, re.MULTILINE):
        return True
    if "wikipedia-import" in text:
        body = text.split("---", 2)[-1] if text.count("---") >= 2 else ""
        paras = [p.strip() for p in body.split("\n\n") if p.strip() and not p.startswith("#")]
        if paras and STUB_BIO.search(paras[0]):
            return True
    return False


def entry_from_teacher(t: dict) -> dict:
    slug = SLUG_MAP[t["name"]]
    born = normalize_born(t.get("birth", ""))
    website = normalize_website(t.get("website", ""))
    trad = t.get("trad", "nyingma")
    notes = t["notes"]
    tradition = t["tradition"]
    bio = f"{t['name']} ({tradition}). {notes}"
    return {
        "slug": slug,
        "name": t["name"],
        "born": born or "",
        "status": "living",
        "nationality": "Tibetan" if trad != "western" else "",
        "current_location": t.get("location", ""),
        "website": website,
        "sub_tradition": TRAD_SUB.get(trad, TRAD_SUB["nyingma"]),
        "school": tradition,
        "bio": bio,
        "core_teachings": [notes, f"{tradition} Dzogchen transmission"],
        "tags": ["user-curated-dzogchen", trad],
        "profile_completeness": "full",
    }


def patch_field(text: str, field: str, value: str, *, quote: bool = True) -> str:
    if not value:
        return text
    val = yaml_quote(value) if quote else value
    if re.search(rf"^{field}:", text, re.MULTILINE):
        return re.sub(rf"^{field}:.*$", f"{field}: {val}", text, count=1, flags=re.MULTILINE)
    return text


def ensure_tag(text: str, tag: str) -> str:
    if tag in text:
        return text
    if re.search(r"^tags:\s*\n", text, re.MULTILINE):
        return re.sub(r"^(tags:\s*\n(?:  - .+\n)+)", rf"\1  - {tag}\n", text, count=1, flags=re.MULTILINE)
    return text


def enrich_existing(path: Path, entry: dict) -> bool:
    text = path.read_text(encoding="utf-8")
    original = text
    born = entry.get("born")
    if born:
        if re.search(r"^born:\s*null", text, re.MULTILINE):
            text = re.sub(r"^born:\s*null", f'born: "{born}"', text, count=1, flags=re.MULTILINE)
        elif re.search(r'^born:\s*""', text, re.MULTILINE):
            text = re.sub(r'^born:\s*""', f'born: "{born}"', text, count=1, flags=re.MULTILINE)
    website = entry.get("website", "")
    if website:
        cur = re.search(r"^website:\s*(.+)$", text, re.MULTILINE)
        cur_val = cur.group(1).strip().strip('"') if cur else ""
        if not cur_val or "wikipedia.org" in cur_val:
            text = patch_field(text, "website", website)
    location = entry.get("current_location", "")
    if location:
        cur = re.search(r"^current_location:\s*(.+)$", text, re.MULTILINE)
        cur_val = cur.group(1).strip().strip('"') if cur else ""
        if not cur_val:
            text = patch_field(text, "current_location", location)
    school = entry.get("school", "")
    if school:
        cur = re.search(r"^school:\s*(.+)$", text, re.MULTILINE)
        cur_val = cur.group(1).strip().strip('"') if cur else ""
        if not cur_val:
            text = patch_field(text, "school", school)
    for tag in ("dzogchen-teachers-list", "user-curated-dzogchen", *entry.get("tags", [])):
        text = ensure_tag(text, tag)
    text = re.sub(r'^last_updated: "[^"]*"', f'last_updated: "{TODAY}"', text, count=1, flags=re.MULTILINE)
    if text != original:
        path.write_text(text, encoding="utf-8")
        return True
    return False


def main() -> None:
    out_dir = ROOT / "buddhist" / "tibetan"
    report = {"created": [], "replaced_stub": [], "enriched": [], "unchanged": []}

    for t in TEACHERS:
        slug = SLUG_MAP.get(t["name"])
        if not slug:
            raise SystemExit(f"No slug mapping for {t['name']}")
        entry = entry_from_teacher(t)
        path = out_dir / f"{slug}.md"

        if path.exists() and not is_stub(path.read_text(encoding="utf-8")):
            if enrich_existing(path, entry):
                report["enriched"].append(slug)
            else:
                report["unchanged"].append(slug)
            continue

        content = make_profile(entry)
        existed = path.exists()
        path.write_text(content, encoding="utf-8")
        if existed:
            report["replaced_stub"].append(slug)
        else:
            report["created"].append(slug)

    report_path = ROOT / "scripts" / "user-curated-dzogchen-report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: len(v) for k, v in report.items()}, indent=2))
    print(f"Report: {report_path.relative_to(ROOT)}")

    subprocess.run([sys.executable, str(ROOT / "scripts" / "update_indexes.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "update_root_index.py")], check=True)
    print("Regenerated indexes.")


if __name__ == "__main__":
    main()
