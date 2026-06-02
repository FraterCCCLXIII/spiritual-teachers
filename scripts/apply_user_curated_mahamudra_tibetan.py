#!/usr/bin/env python3
"""Apply user-curated Mahamudra and cross-tradition Tibetan Buddhist teacher lists."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"
LIST_TAG = "mahamudra-teachers-list"
CURATED_TAG = "user-curated-mahamudra"
ROSTER_TAG = "tibetan-teachers-roster"

sys.path.insert(0, str(Path(__file__).parent))
from import_dzogchen_teachers import build_indexes, make_profile, yaml_quote  # noqa: E402

TRAD_SUB = {
    "gelug": "Tibetan / Vajrayana / Gelug",
    "kagyu": "Tibetan / Vajrayana / Kagyu / Mahamudra",
    "drikung": "Tibetan / Vajrayana / Drikung Kagyu / Mahamudra",
    "nyingma": "Tibetan / Vajrayana / Nyingma",
    "sakya": "Tibetan / Vajrayana / Sakya",
    "bon": "Tibetan / Vajrayana / Bön",
    "jonang": "Tibetan / Vajrayana / Jonang",
    "rime": "Tibetan / Vajrayana / Rimé",
    "western": "Tibetan / Vajrayana / Mahamudra",
}

SLUG_MAP: dict[str, str] = {
    "Yongey Mingyur Rinpoche": "yongey-mingyur-rinpoche",
    "Garchen Rinpoche": "garchen-rinpoche",
    "Tai Situ Rinpoche": "tai-situ-rinpoche",
    "Thrangu Rinpoche": "thrangu-rinpoche",
    "17th Karmapa Ogyen Trinley Dorje": "17th-karmapa",
    "Chökyi Nyima Rinpoche": "chokyi-nyima-rinpoche",
    "Lama Lena (Yeshe Kaytup)": "lama-lena",
    "B. Alan Wallace": "b-allan-wallace",
    "Dr. Reggie Ray": "reginald-ray",
    "James Low": "james-low",
    "Erik Pema Kunsang": "erik-pema-kunsang",
    "Loch Kelly": "loch-kelly",
    "Pema Khandro": "pema-khandro",
    "Chamtrul Rinpoche": "chamtrul-rinpoche",
    "Khandro Rinpoche": "khandro-rinpoche",
    "Kyabgön Phakchok Rinpoche": "kyabgon-phakchok-rinpoche",
    "Tenzin Wangyal Rinpoche": "tenzin-wangyal-rinpoche",
    "Dzigar Kongtrul Rinpoche": "dzigar-kongtrul-rinpoche",
    "Tulku Thondup": "tulku-thondup",
    "Anyen Rinpoche": "anyen-rinpoche",
    "Bardor Tulku Rinpoche": "third-bardor-tulku-rinpoche",
    "Nida Chenagtsang": "nida-chenagtsang",
    "Orgyen Chowang Rinpoche": "orgyen-chowang",
    "Shechen Rabjam Rinpoche": "shechen-rabjam",
    "Traktung Yeshe Dorje": "traktung-yeshe-dorje",
    "Tulku Sang-ngag": "tulku-sang-ngag",
    "Tulku Thadral": "tulku-thadral",
    "Tulku Yeshi Rinpoche": "tulku-yeshi-rinpoche",
    "Tenzin Gyatso, 14th Dalai Lama": "dalai-lama",
    "Lama Zopa Rinpoche": "thubten-zopa-rinpoche",
    "Geshe Lhakdor": "geshe-lhakdor",
    "Robina Courtin": "robina-courtin",
    "Thubten Chodron": "thubten-chodron",
    "Thupten Jinpa": "thupten-jinpa",
    "Robert Thurman": "robert-thurman",
    "Glenn Mullin": "glenn-mullin",
    "Matthieu Ricard": "matthieu-ricard",
    "Tsoknyi Rinpoche": "tsoknyi-rinpoche",
    "Dzogchen Ponlop Rinpoche": "dzogchen-ponlop-rinpoche",
    "Ringu Tulku Rinpoche": "ringu-tulku-rinpoche",
    "Tarthang Tulku": "tarthang-tulku",
    "Khenpo Sodargye": "khenpo-sodargye",
    "Orgyen Tobgyal Rinpoche": "orgyen-tobgyal",
    "Sakya Trizin Ratna Vajra Rinpoche": "ratna-vajra-rinpoche",
    "Sakya Trizin Gyana Vajra Rinpoche": "gyana-vajra-rinpoche",
    "Yangthang Rinpoche": "yangthang-rinpoche",
    "Khentrul Rinpoche": "khentrul-lodro-thaye-rinpoche",
    "Tenzin Palmo": "tenzin-palmo",
    "Pema Chödrön": "pema-chodron",
    "Chagdud Khadro": "chagdud-khadro",
    "Sakyong Mipham Rinpoche": "sakyong-mipham",
    "Drikung Kyabgon Chetsang Rinpoche": "chetsang-rinpoche",
    "Shechen Gyaltsab Rinpoche": "shechen-gyaltsab",
    "Dudjom Rinpoche (younger)": "dudjom-pema-zhepa",
    "Andy Karr": "andy-karr",
    "Elizabeth Mattis Namgyel": "elizabeth-mattis-namgyel",
    "Judith Simmer-Brown": "judith-simmer-brown",
    "Dzongsar Khyentse Rinpoche": "dzongsar-khyentse",
    "Khenpo Tsewang Dongyal Rinpoche": "khenpo-tsewang-dongyal",
    "Khenpo Palden Sherab Rinpoche": "khenpo-palden-sherab",
    "Jigme Khyentse Rinpoche": "jigme-khyentse-rinpoche",
    "Kilung Rinpoche": "kilung-rinpoche",
    "Neten Chokling Rinpoche": "neten-chokling",
    "Khenpo Kunga Wangchuk": "khenpo-kunga-wangchuk",
    "Khenpo Tsewong": "khenpo-tsewong",
    "Drubwang Rinpoche (Khenchen Konchok Gyaltsen)": "khenchen-konchok-gyaltsen",
    "Geshe Tashi Tsering": "geshe-tashi-tsering",
    "Lama Surya Das": "surya-das",
    "Lama Tsultrim Allione": "tsultrim-allione",
}

TEACHERS: list[dict] = [
    # Widely recognized Mahamudra teachers
    {"name": "Yongey Mingyur Rinpoche", "birth": "1975", "tradition": "Karma Kagyu / Nyingma", "trad": "kagyu", "location": "India / International", "website": "tergar.org", "notes": "Founder of Tergar International; teaches Mahamudra and Dzogchen widely", "tier": "mahamudra-primary"},
    {"name": "Garchen Rinpoche", "birth": "1936", "tradition": "Drikung Kagyu / Nyingma", "trad": "drikung", "location": "USA / International", "website": "garchen.net", "notes": "Renowned Drikung master; Mahamudra and Dzogchen transmissions", "tier": "mahamudra-primary"},
    {"name": "Tai Situ Rinpoche", "birth": "1954", "tradition": "Karma Kagyu", "trad": "kagyu", "location": "India / International", "website": "kagyuoffice.org", "notes": "Senior Karma Kagyu lineage holder; Mahamudra transmission holder", "tier": "mahamudra-primary"},
    {"name": "Thrangu Rinpoche", "birth": "1933", "tradition": "Karma Kagyu", "trad": "kagyu", "location": "Nepal / International", "website": "thrangu.org", "notes": "Major Karma Kagyu teacher; author of Mahamudra texts", "tier": "mahamudra-primary", "status": "deceased", "died": "2023"},
    {"name": "17th Karmapa Ogyen Trinley Dorje", "birth": "1985", "tradition": "Karma Kagyu", "trad": "kagyu", "location": "India / International", "website": "kagyuoffice.org", "notes": "Head of Karma Kagyu; Mahamudra lineage holder", "tier": "mahamudra-primary"},
    {"name": "Chökyi Nyima Rinpoche", "birth": "1951", "tradition": "Kagyu / Nyingma", "trad": "kagyu", "location": "Nepal", "website": "dharmasun.org", "notes": "Son of Tulku Urgyen; teaches Mahamudra and Dzogchen", "tier": "mahamudra-primary"},
    {"name": "Lama Lena (Yeshe Kaytup)", "birth": "1950s", "tradition": "Nyingma / Mahamudra", "trad": "nyingma", "location": "USA", "website": "lamalenateachings.com", "notes": "Western teacher in Tulku Urgyen lineage; Mahamudra and Dzogchen", "tier": "mahamudra-primary"},
    {"name": "B. Alan Wallace", "birth": "1950", "tradition": "Gelug / Rimé", "trad": "gelug", "location": "USA / International", "website": "alanwallace.org", "notes": "Scholar and retreat teacher; Mahamudra and shamatha programs", "tier": "mahamudra-primary"},
    {"name": "Dr. Reggie Ray", "birth": "1941", "tradition": "Kagyu / Nyingma", "trad": "kagyu", "location": "USA", "website": "drreggierey.com", "notes": "Dharma Ocean founder; Mahamudra and somatic Vajrayana", "tier": "mahamudra-primary", "aliases": ["Reggie Ray"]},
    {"name": "James Low", "birth": "1945", "tradition": "Dzogchen / Mahamudra", "trad": "western", "location": "UK", "website": "simplybeing.co.uk", "notes": "Nonsectarian teacher; Mahamudra and Dzogchen in Europe", "tier": "mahamudra-primary"},
    {"name": "Erik Pema Kunsang", "birth": "1951", "tradition": "Nyingma / Kagyu translator", "trad": "western", "location": "Denmark / Nepal", "website": "lotsawahouse.org", "notes": "Translator and teacher; Mahamudra texts with Chökyi Nyima Rinpoche", "tier": "mahamudra-primary"},
    {"name": "Loch Kelly", "birth": "1957", "tradition": "Mahamudra-influenced Western teacher", "trad": "western", "location": "USA", "website": "lochkelly.org", "notes": "Effortless mindfulness; draws on Mahamudra and Dzogchen", "tier": "mahamudra-primary", "category": "contemporary-nondual"},
    # Other teachers commonly associated with Mahamudra
    {"name": "Pema Khandro", "birth": "1975", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "pemakhandro.com", "notes": "Nyingma teacher; Mahamudra and Dzogchen programs", "tier": "mahamudra-associated"},
    {"name": "Chamtrul Rinpoche", "birth": "1971", "tradition": "Nyingma", "trad": "nyingma", "location": "India / International", "website": "chamtrulrinpoche.org", "notes": "Active global Nyingma teacher", "tier": "mahamudra-associated"},
    {"name": "Khandro Rinpoche", "birth": "1967", "tradition": "Nyingma", "trad": "nyingma", "location": "India", "website": "khandrorinpoche.org", "notes": "Jetsün Khandro Rinpoche; Samten Tse Retreat Centre", "tier": "mahamudra-associated"},
    {"name": "Kyabgön Phakchok Rinpoche", "birth": "1981", "tradition": "Nyingma / Kagyu", "trad": "kagyu", "location": "Nepal / International", "website": "phakchokrinpoche.org", "notes": "Son of Tsikey Chokling; Mahamudra and Dzogchen", "tier": "mahamudra-associated"},
    {"name": "Tenzin Wangyal Rinpoche", "birth": "1961", "tradition": "Bön", "trad": "bon", "location": "USA", "website": "ligmincha.org", "notes": "Bön Dzogchen and Mahamudra-style teachings", "tier": "mahamudra-associated"},
    {"name": "Dzigar Kongtrul Rinpoche", "birth": "1964", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "USA", "website": "mangalashribhuti.org", "notes": "Mangala Shri Bhuti; Longchen Nyingtik and Mahamudra", "tier": "mahamudra-associated"},
    {"name": "Tulku Thondup", "birth": "1939", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "tulku.org", "notes": "Author and Nyingma teacher; Mahamudra and Dzogchen writings", "tier": "mahamudra-associated"},
    {"name": "Anyen Rinpoche", "birth": "1970s", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "anyenrinpoche.com", "notes": "Nyingma lama; Mahamudra and Dzogchen retreats", "tier": "mahamudra-associated"},
    {"name": "Bardor Tulku Rinpoche", "birth": "1950s", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "USA", "website": "ktbuddhistcenter.org", "notes": "Karma Triyana Dharmachakra, Woodstock NY", "tier": "mahamudra-associated"},
    {"name": "Nida Chenagtsang", "birth": "1971", "tradition": "Bön / Tibetan medicine", "trad": "bon", "location": "International", "website": "sorigkhang.org", "notes": "Sorig Khang; Bön Dzogchen and Mahamudra-related teachings", "tier": "mahamudra-associated"},
    {"name": "Orgyen Chowang Rinpoche", "birth": "1970s", "tradition": "Nyingma / Dzogchen", "trad": "nyingma", "location": "USA", "website": "orgyenchowang.com", "notes": "Author of Our Pristine Mind; retreat teacher", "tier": "mahamudra-associated"},
    {"name": "Shechen Rabjam Rinpoche", "birth": "1966", "tradition": "Nyingma", "trad": "nyingma", "location": "Nepal", "website": "shechen.org", "notes": "Abbot of Shechen Monastery", "tier": "mahamudra-associated"},
    {"name": "Traktung Yeshe Dorje", "birth": "1950s", "tradition": "Nyingma / Kagyu", "trad": "kagyu", "location": "USA", "website": "vajrayana.com", "notes": "Western Vajrayana teacher; Mahamudra transmissions", "tier": "mahamudra-associated"},
    {"name": "Tulku Sang-ngag", "birth": "1970s", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "ewam.org", "notes": "Founder of Ewam Buddhist Institute, Montana", "tier": "mahamudra-associated"},
    {"name": "Tulku Thadral", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "Nepal / Tibet", "website": "", "notes": "Nyingma tulku; active teacher", "tier": "mahamudra-associated"},
    {"name": "Tulku Yeshi Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "sakya.org", "notes": "Seattle-based Nyingma teacher", "tier": "mahamudra-associated"},
    # Cross-tradition living Tibetan Buddhist teachers (user roster)
    {"name": "Tenzin Gyatso, 14th Dalai Lama", "birth": "1935", "tradition": "Gelug", "trad": "gelug", "location": "India", "website": "dalailama.com", "notes": "14th Dalai Lama; Rimé approach across schools", "tier": "cross-tradition"},
    {"name": "Lama Zopa Rinpoche", "birth": "1946", "tradition": "Gelug / FPMT", "trad": "gelug", "location": "Nepal / International", "website": "fpmt.org", "notes": "Spiritual director of FPMT", "tier": "cross-tradition"},
    {"name": "Geshe Lhakdor", "birth": "1956", "tradition": "Gelug", "trad": "gelug", "location": "India", "website": "lamayeshe.com", "notes": "Director of Library of Tibetan Works and Archives", "tier": "cross-tradition"},
    {"name": "Robina Courtin", "birth": "1944", "tradition": "Gelug / FPMT", "trad": "gelug", "location": "Australia / International", "website": "robinacourtin.com", "notes": "FPMT teacher; prison and outreach programs", "tier": "cross-tradition"},
    {"name": "Thubten Chodron", "birth": "1950", "tradition": "Gelug / FPMT", "trad": "gelug", "location": "USA", "website": "thubtenchodron.org", "notes": "Abbess and author; Sravasti Abbey founder", "tier": "cross-tradition"},
    {"name": "Thupten Jinpa", "birth": "1958", "tradition": "Gelug", "trad": "gelug", "location": "Canada / India", "website": "thuptenjinpa.org", "notes": "Principal English translator for the Dalai Lama", "tier": "cross-tradition"},
    {"name": "Robert Thurman", "birth": "1941", "tradition": "Gelug / academic", "trad": "gelug", "location": "USA", "website": "bobthurman.com", "notes": "Columbia professor; Tibet House US co-founder", "tier": "cross-tradition"},
    {"name": "Glenn Mullin", "birth": "1949", "tradition": "Gelug / translator", "trad": "gelug", "location": "USA / Mongolia", "website": "glennmullin.com", "notes": "Translator and Gelug scholar", "tier": "cross-tradition"},
    {"name": "Geshe Tashi Tsering", "birth": "1958", "tradition": "Gelug", "trad": "gelug", "location": "Australia / UK", "website": "geshetashitsering.org", "notes": "Jam Yang Buddhist Centre; Foundation of Buddhist Thought", "tier": "cross-tradition"},
    {"name": "Matthieu Ricard", "birth": "1946", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "Nepal / France", "website": "karuna-shechen.org", "notes": "Author and humanitarian; student of Dilgo Khyentse", "tier": "cross-tradition"},
    {"name": "Tsoknyi Rinpoche", "birth": "1966", "tradition": "Kagyu / Nyingma", "trad": "kagyu", "location": "Nepal / USA", "website": "tsoknyirinpoche.org", "notes": "Son of Tulku Urgyen; teaches globally", "tier": "cross-tradition"},
    {"name": "Dzogchen Ponlop Rinpoche", "birth": "1965", "tradition": "Kagyu / Nyingma", "trad": "kagyu", "location": "USA", "website": "nalandabodhi.org", "notes": "Founder of Nalandabodhi", "tier": "cross-tradition"},
    {"name": "Ringu Tulku Rinpoche", "birth": "1952", "tradition": "Kagyu / Rimé", "trad": "rime", "location": "India / International", "website": "bodhicharya.org", "notes": "Founder of Bodhicharya", "tier": "cross-tradition"},
    {"name": "Tarthang Tulku", "birth": "1935", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "nitartha.org", "notes": "Founder of Nyingma organizations in California", "tier": "cross-tradition"},
    {"name": "Khenpo Sodargye", "birth": "1962", "tradition": "Nyingma", "trad": "nyingma", "location": "China / International", "website": "khenposodargye.org", "notes": "Larung Gar teacher; widely followed online", "tier": "cross-tradition"},
    {"name": "Orgyen Tobgyal Rinpoche", "birth": "1951", "tradition": "Nyingma", "trad": "nyingma", "location": "India / International", "website": "orgyentobgyal.com", "notes": "Chokling Tersar master", "tier": "cross-tradition"},
    {"name": "Sakya Trizin Ratna Vajra Rinpoche", "birth": "1974", "tradition": "Sakya", "trad": "sakya", "location": "India / International", "website": "sakyatradition.org", "notes": "41st Sakya Trizin (head of Sakya)", "tier": "cross-tradition", "aliases": ["Ratna Vajra Rinpoche"]},
    {"name": "Sakya Trizin Gyana Vajra Rinpoche", "birth": "1979", "tradition": "Sakya", "trad": "sakya", "location": "India / International", "website": "sakya.org", "notes": "42nd Sakya Trizin; co-head of Sakya lineage", "tier": "cross-tradition"},
    {"name": "Yangthang Rinpoche", "birth": "1948", "tradition": "Sakya", "trad": "sakya", "location": "USA / India", "website": "sakyatradition.org", "notes": "Senior Sakya master", "tier": "cross-tradition"},
    {"name": "Khentrul Rinpoche", "birth": "1972", "tradition": "Jonang", "trad": "jonang", "location": "Australia / International", "website": "jonangfoundation.org", "notes": "Jonang Kalachakra and Zhentong teacher", "tier": "cross-tradition", "aliases": ["Khentrul Lodro Thaye Rinpoche"]},
    {"name": "Tenzin Palmo", "birth": "1943", "tradition": "Drukpa Kagyu", "trad": "kagyu", "location": "India", "website": "tenzinpalmo.com", "notes": "Dongyu Gatsal Ling founder; cave yogini", "tier": "cross-tradition"},
    {"name": "Pema Chödrön", "birth": "1936", "tradition": "Kagyu / Shambhala", "trad": "kagyu", "location": "USA / Canada", "website": "pemachodronfoundation.org", "notes": "Author and senior Shambhala teacher", "tier": "cross-tradition"},
    {"name": "Chagdud Khadro", "birth": "1949", "tradition": "Nyingma", "trad": "nyingma", "location": "Brazil / USA", "website": "chagdudgonpa.org", "notes": "Wife of Chagdud Tulku; leads Chagdud Gonpa centers", "tier": "cross-tradition"},
    {"name": "Sakyong Mipham Rinpoche", "birth": "1962", "tradition": "Kagyu / Nyingma / Shambhala", "trad": "kagyu", "location": "USA / Canada", "website": "sakyong.com", "notes": "Head of Shambhala lineage", "tier": "cross-tradition"},
    {"name": "Drikung Kyabgon Chetsang Rinpoche", "birth": "1938", "tradition": "Drikung Kagyu", "trad": "drikung", "location": "India / International", "website": "drikung.org", "notes": "Head of Drikung Kagyu", "tier": "cross-tradition"},
    {"name": "Shechen Gyaltsab Rinpoche", "birth": "1963", "tradition": "Nyingma", "trad": "nyingma", "location": "Nepal", "website": "shechen.org", "notes": "Shechen lineage holder", "tier": "cross-tradition"},
    {"name": "Dudjom Rinpoche (younger)", "birth": "1987", "tradition": "Nyingma", "trad": "nyingma", "location": "Nepal / International", "website": "dudjomrinpoche.org", "notes": "Dudjom Yangsi; head of Dudjom Tersar", "tier": "cross-tradition", "aliases": ["Dudjom Sangye Pema Shepa"]},
    {"name": "Andy Karr", "birth": "1950s", "tradition": "Kagyu / Nyingma", "trad": "kagyu", "location": "Canada", "website": "nalandabodhi.org", "notes": "Senior Nalandabodhi teacher", "tier": "cross-tradition"},
    {"name": "Elizabeth Mattis Namgyel", "birth": "1960s", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "USA", "website": "elizabethmattisnamgyel.com", "notes": "Author; teaches in Dzigar Kongtrul's lineage", "tier": "cross-tradition"},
    {"name": "Judith Simmer-Brown", "birth": "1945", "tradition": "Kagyu / Rimé", "trad": "kagyu", "location": "USA", "website": "naropa.edu", "notes": "Naropa University professor; Shambhala teacher", "tier": "cross-tradition"},
    {"name": "Dzongsar Khyentse Rinpoche", "birth": "1961", "tradition": "Rimé / Sakya-Nyingma", "trad": "rime", "location": "Bhutan / International", "website": "khyentsefoundation.org", "notes": "Filmmaker, author, Rimé teacher", "tier": "cross-tradition"},
    {"name": "Khenpo Tsewang Dongyal Rinpoche", "birth": "1950", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "padmasambhava.org", "notes": "Co-director of Padmasambhava Buddhist Center", "tier": "cross-tradition"},
    {"name": "Khenpo Palden Sherab Rinpoche", "birth": "1940", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "padmasambhavasociety.org", "notes": "Co-founder of Padmasambhava Buddhist Center (living)", "tier": "cross-tradition"},
    {"name": "Jigme Khyentse Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "France / Bhutan", "website": "jigmekhyentse.org", "notes": "Son of Dilgo Khyentse; Dhondrup Ling centers", "tier": "cross-tradition"},
    {"name": "Kilung Rinpoche", "birth": "1960s", "tradition": "Nyingma", "trad": "nyingma", "location": "USA", "website": "kilung.org", "notes": "Kilung lineage; Pemakilaya Foundation", "tier": "cross-tradition"},
    {"name": "Neten Chokling Rinpoche", "birth": "1973", "tradition": "Nyingma", "trad": "nyingma", "location": "India / International", "website": "choklingtersar.com", "notes": "4th Neten Chokling; filmmaker and lineage holder", "tier": "cross-tradition"},
    {"name": "Khenpo Kunga Wangchuk", "birth": "1960s", "tradition": "Sakya", "trad": "sakya", "location": "India", "website": "sakyatradition.org", "notes": "Senior Sakya khenpo", "tier": "cross-tradition"},
    {"name": "Khenpo Tsewong", "birth": "1950s", "tradition": "Sakya", "trad": "sakya", "location": "India", "website": "sakyatradition.org", "notes": "Sakya khenpo and scholar", "tier": "cross-tradition"},
    {"name": "Drubwang Rinpoche (Khenchen Konchok Gyaltsen)", "birth": "1940s", "tradition": "Drikung Kagyu", "trad": "drikung", "location": "USA", "website": "threeriverstibetancc.org", "notes": "Drikung master; Three Rivers Tibetan Culture Center", "tier": "cross-tradition", "aliases": ["Khenchen Konchok Gyaltsen"]},
    {"name": "Lama Surya Das", "birth": "1950", "tradition": "Nyingma-oriented Western", "trad": "western", "location": "USA", "website": "surya.org", "notes": "Dzogchen Foundation founder", "tier": "cross-tradition"},
    {"name": "Lama Tsultrim Allione", "birth": "1947", "tradition": "Nyingma / Kagyu", "trad": "nyingma", "location": "USA", "website": "taramandala.org", "notes": "Tara Mandala founder", "tier": "cross-tradition"},
]

STUB_BIO = re.compile(
    r"spiritual teacher documented on Wikipedia|^\s*$",
    re.I,
)

TIER_TITLES = {
    "mahamudra-primary": "Widely Recognized Mahamudra Teachers",
    "mahamudra-associated": "Other Teachers Commonly Associated with Mahamudra",
    "cross-tradition": "Cross-Tradition Living Tibetan Buddhist Teachers",
}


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


def mahamudra_profile(entry: dict) -> str:
    content = make_profile(entry)
    content = content.replace("  - dzogchen\n", "  - mahamudra\n")
    content = content.replace("  - dzogchen-teachers-list\n", f"  - {LIST_TAG}\n")
    content = content.replace("Dzogchen", "Mahamudra")
    content = content.replace("  - Rigpa\n", "  - Pointing-out instruction\n")
    content = re.sub(
        r"Featured on the \[List of Living Dzogchen Teachers.*?\]\(.*?\)\.",
        f"Curated Mahamudra and Tibetan Buddhist teachers roster ({TODAY}).",
        content,
        flags=re.DOTALL,
    )
    if ROSTER_TAG in entry.get("tags", []) and ROSTER_TAG not in content:
        content = re.sub(
            r"(tags:\n(?:  - .+\n)+)",
            rf"\1  - {ROSTER_TAG}\n",
            content,
            count=1,
        )
    return content


def entry_from_teacher(t: dict) -> dict:
    slug = SLUG_MAP[t["name"]]
    born = normalize_born(t.get("birth", ""))
    website = normalize_website(t.get("website", ""))
    trad = t.get("trad", "kagyu")
    status = t.get("status", "living")
    tier = t.get("tier", "cross-tradition")
    tags = [CURATED_TAG, trad, tier.replace("-", "_")]
    if tier == "cross-tradition":
        tags.append(ROSTER_TAG)
    return {
        "slug": slug,
        "name": t["name"],
        "known_also_as": t.get("aliases", []),
        "born": born or "",
        "died": t.get("died", ""),
        "status": status,
        "nationality": "Tibetan" if trad not in {"western"} else "",
        "current_location": t.get("location", ""),
        "website": website,
        "sub_tradition": TRAD_SUB.get(trad, TRAD_SUB["kagyu"]),
        "school": t["tradition"],
        "bio": f"{t['name']} ({t['tradition']}). {t['notes']}",
        "core_teachings": [t["notes"], f"{t['tradition']} teachings"],
        "tags": tags,
        "profile_completeness": "full",
        "sources": ["User-curated Mahamudra and Tibetan teachers roster"],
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
    elif re.search(r"^tags:\s*\[", text, re.MULTILINE):
        return re.sub(r"^tags:\s*\[(.*)\]", rf"tags: [\1, {tag}]", text, count=1, flags=re.MULTILINE)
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
    status = entry.get("status", "living")
    if status == "deceased":
        text = patch_field(text, "status", "deceased", quote=False)
        died = entry.get("died")
        if died:
            text = patch_field(text, "died", died)
    website = entry.get("website", "")
    if website:
        cur = re.search(r"^website:\s*(.+)$", text, re.MULTILINE)
        cur_val = cur.group(1).strip().strip('"') if cur else ""
        if not cur_val or "wikipedia.org" in cur_val:
            text = patch_field(text, "website", website)
    for field in ("current_location", "school"):
        value = entry.get(field if field != "current_location" else "current_location", "")
        if field == "school":
            value = entry.get("school", "")
        else:
            value = entry.get("current_location", "")
        if value:
            cur = re.search(rf"^{field}:\s*(.+)$", text, re.MULTILINE)
            cur_val = cur.group(1).strip().strip('"') if cur else ""
            if not cur_val:
                text = patch_field(text, field, value)
    for tag in (LIST_TAG, CURATED_TAG, *entry.get("tags", [])):
        text = ensure_tag(text, tag)
    text = ensure_tag(text, "mahamudra")
    if re.search(r"^profile_completeness:\s*stub", text, re.MULTILINE):
        text = re.sub(r"^profile_completeness:\s*stub", "profile_completeness: full", text, count=1, flags=re.MULTILINE)
    text = re.sub(r'^last_updated: "[^"]*"', f'last_updated: "{TODAY}"', text, count=1, flags=re.MULTILINE)
    if text != original:
        path.write_text(text, encoding="utf-8")
        return True
    return False


def profile_path(slug: str, category: str = "buddhist/tibetan") -> Path:
    return ROOT / category / f"{slug}.md"


def resolve_path(by_id: dict[str, Path], slug: str, category: str) -> Path:
    if slug in by_id:
        return by_id[slug]
    return profile_path(slug, category)


def born_display(entry: dict) -> str:
    born = entry.get("born") or ""
    if born:
        return born
    return "—"


def write_list_page(by_id: dict[str, Path]) -> None:
    lines = [
        "---",
        "id: mahamudra-teachers-list",
        'title: "Living Mahamudra & Tibetan Buddhist Teachers"',
        'description: "Curated cross-tradition roster of Mahamudra teachers and prominent living Tibetan Buddhist teachers."',
        f'last_updated: "{TODAY}"',
        "---",
        "",
        "# Mahamudra & Cross-Tradition Tibetan Teachers",
        "",
        "Curated roster from user research tables. Not an exhaustive census of every living lama worldwide.",
        "",
    ]
    living = sum(1 for t in TEACHERS if t.get("status", "living") == "living")
    deceased = len(TEACHERS) - living
    lines.append(f"**{len(TEACHERS)} teachers** &nbsp;|&nbsp; 🟢 **{living} living** &nbsp;|&nbsp; ⚫ **{deceased} deceased**")
    lines.extend(["", "---", ""])

    for tier_key, title in TIER_TITLES.items():
        tier_teachers = [t for t in TEACHERS if t.get("tier") == tier_key]
        if not tier_teachers:
            continue
        lines.extend([f"## {title}", ""])
        lines.append("| Name | School | Born | Site | Profile |")
        lines.append("|------|--------|------|------|---------|")
        for t in sorted(tier_teachers, key=lambda x: x["name"]):
            slug = SLUG_MAP[t["name"]]
            entry = entry_from_teacher(t)
            path = by_id.get(slug)
            link = f"./{slug}.md" if path and "buddhist/tibetan" in str(path) else (
                f"../../contemporary-nondual/{slug}.md" if slug == "loch-kelly" else f"./{slug}.md"
            )
            site = normalize_website(t.get("website", ""))
            site_cell = f"[{site.replace('https://', '')}]({site})" if site else "—"
            status_mark = " ⚫" if t.get("status") == "deceased" else ""
            lines.append(
                f"| {t['name']}{status_mark} | {t['tradition']} | {born_display(entry)} | {site_cell} | [{t['name'].split(',')[0]}]({link}) |"
            )
        lines.extend(["", ""])

    list_path = ROOT / "buddhist" / "tibetan" / "mahamudra-teachers-list.md"
    list_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    by_id = build_indexes()
    report = {"created": [], "replaced_stub": [], "enriched": [], "unchanged": [], "skipped_duplicate_name": []}

    seen_names: set[str] = set()
    for t in TEACHERS:
        if t["name"] in seen_names:
            report["skipped_duplicate_name"].append(t["name"])
            continue
        seen_names.add(t["name"])

        slug = SLUG_MAP.get(t["name"])
        if not slug:
            raise SystemExit(f"No slug mapping for {t['name']}")
        entry = entry_from_teacher(t)
        category = t.get("category", "buddhist/tibetan")
        path = resolve_path(by_id, slug, category)

        if path.exists() and not is_stub(path.read_text(encoding="utf-8")):
            if enrich_existing(path, entry):
                report["enriched"].append(slug)
            else:
                report["unchanged"].append(slug)
            by_id[slug] = path
            continue

        content = mahamudra_profile(entry)
        existed = path.exists()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        by_id[slug] = path
        if existed:
            report["replaced_stub"].append(slug)
        else:
            report["created"].append(slug)

    write_list_page(by_id)

    report_path = ROOT / "scripts" / "user-curated-mahamudra-report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({k: len(v) for k, v in report.items()}, indent=2))
    print(f"Report: {report_path.relative_to(ROOT)}")

    subprocess.run([sys.executable, str(ROOT / "scripts" / "update_indexes.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "update_root_index.py")], check=True)
    print("Regenerated indexes.")


if __name__ == "__main__":
    main()
