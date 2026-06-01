#!/usr/bin/env python3
"""Import teachers/influencers from curated list sources."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = "2026-06-01"

# (id, name, folder, sub_tradition, bio, website, sources, extra_tags, profile_type, status)
# profile_type: influencer | new-age-leader
# status: living | deceased
Entry = tuple[str, str, str, str, str, str, list[str], list[str], str, str]

ENTRIES: list[Entry] = [
    # Watkins Spiritual 100 2025 — spiritual influencers
    ("pope-francis", "Pope Francis", "spiritual-influencers", "Catholic / Global religious leadership",
     "266th Pope of the Roman Catholic Church, widely cited for humility, mercy, and interfaith dialogue.",
     "https://www.vatican.va/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["catholic"], "influencer", "living"),
    ("jane-goodall", "Jane Goodall", "spiritual-influencers", "Ecology / Compassion",
     "Primatologist and UN Messenger of Peace whose work on nature and compassion appears on Watkins' Spiritual 100.",
     "https://www.janegoodall.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["ecology"], "influencer", "living"),
    ("david-lynch", "David Lynch", "spiritual-influencers", "Transcendental Meditation / Creativity",
     "Filmmaker and longtime Transcendental Meditation advocate; promotes consciousness and creativity.",
     "https://www.davidlynchfoundation.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["tm", "creativity"], "influencer", "living"),
    ("gwyneth-paltrow", "Gwyneth Paltrow", "spiritual-influencers", "Wellness marketplace",
     "Actress and founder of Goop, a major commercial gateway to wellness and alternative spirituality.",
     "https://goop.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["wellness"], "influencer", "living"),
    ("jordan-b-peterson", "Jordan B. Peterson", "spiritual-influencers", "Psychology / Meaning",
     "Clinical psychologist and public intellectual whose lectures on meaning and responsibility reach millions.",
     "https://www.jordanbpeterson.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["psychology"], "influencer", "living"),
    ("oprah-winfrey", "Oprah Winfrey", "spiritual-influencers", "Media / Self-help",
     "Media mogul whose Super Soul platform amplified Eckhart Tolle, Byron Katie, and many spiritual authors.",
     "https://www.oprah.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://iamfearlesssoul.com/top-ten-spiritual-teachers/"], ["media"], "influencer", "living"),
    ("paulo-coelho", "Paulo Coelho", "spiritual-influencers", "Literary spirituality",
     "Brazilian novelist whose works such as The Alchemist shaped global popular spirituality.",
     "https://paulocoelhoblog.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["literature"], "influencer", "living"),
    ("wim-hof", "Wim Hof", "spiritual-influencers", "Breath / Cold exposure",
     "Dutch extreme athlete who popularized the Wim Hof Method combining breathwork and cold exposure.",
     "https://www.wimhofmethod.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["breathwork"], "influencer", "living"),
    ("uri-geller", "Uri Geller", "spiritual-influencers", "Parapsychology / Popular mysticism",
     "Israeli-British performer known for spoon-bending demonstrations and paranormal claims.",
     "https://urigeller.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["parapsychology"], "influencer", "living"),
    ("gabor-mate", "Gabor Maté", "spiritual-influencers", "Trauma / Addiction",
     "Physician and author linking trauma, addiction, and healing; influential in wellness culture.",
     "https://drgabormate.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["trauma"], "influencer", "living"),
    ("esther-perel", "Esther Perel", "spiritual-influencers", "Relationships / Psychology",
     "Psychotherapist and speaker on intimacy, relationships, and modern love.",
     "https://www.estherperel.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["relationships"], "influencer", "living"),
    ("graham-hancock", "Graham Hancock", "spiritual-influencers", "Alternative history",
     "Journalist and author of speculative archaeology and consciousness narratives.",
     "https://grahamhancock.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["alternative-history"], "influencer", "living"),
    ("arianna-huffington", "Arianna Huffington", "spiritual-influencers", "Wellness / Media",
     "Founder of HuffPost and Thrive Global, promoting sleep, wellness, and burnout recovery.",
     "https://www.thriveglobal.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["wellness"], "influencer", "living"),
    ("jay-shetty", "Jay Shetty", "spiritual-influencers", "Motivation / Mindfulness media",
     "Former monk turned podcast host and author with a massive social-media following.",
     "https://jayshetty.me/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["podcast"], "influencer", "living"),
    ("alan-moore", "Alan Moore", "spiritual-influencers", "Occultism / Art",
     "Comics writer and occultist whose work explores magic, mythology, and consciousness.",
     "", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["occultism"], "influencer", "living"),
    ("mel-robbins", "Mel Robbins", "spiritual-influencers", "Self-help / Motivation",
     "Motivational speaker known for the 5 Second Rule and mainstream personal development.",
     "https://www.melrobbins.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["motivation"], "influencer", "living"),
    ("rainn-wilson", "Rainn Wilson", "spiritual-influencers", "Baháʼí / Media",
     "Actor and Baháʼí advocate who hosts Soul Boom and discusses spirituality in popular media.",
     "https://soulboom.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["media"], "influencer", "living"),
    ("ryan-holiday", "Ryan Holiday", "spiritual-influencers", "Stoicism / Self-help",
     "Author and marketer who popularized Stoic philosophy for modern audiences.",
     "https://ryanholiday.net/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["stoicism"], "influencer", "living"),
    ("greta-thunberg", "Greta Thunberg", "spiritual-influencers", "Climate activism",
     "Climate activist whose moral urgency influences eco-spiritual discourse worldwide.",
     "https://fridaysforfuture.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["activism"], "influencer", "living"),
    ("mark-manson", "Mark Manson", "spiritual-influencers", "Self-help / Psychology",
     "Blogger and author of The Subtle Art of Not Giving a F*ck, blending psychology and life advice.",
     "https://markmanson.net/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["self-help"], "influencer", "living"),
    ("michael-pollan", "Michael Pollan", "spiritual-influencers", "Psychedelics / Nature writing",
     "Author exploring food, nature, and psychedelic therapy in How to Change Your Mind.",
     "https://michaelpollan.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["psychedelics"], "influencer", "living"),
    ("vandana-shiva", "Vandana Shiva", "spiritual-influencers", "Eco-feminism / Activism",
     "Indian scholar and activist linking ecology, seed sovereignty, and spiritual earth ethics.",
     "https://navdanya.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["ecology"], "influencer", "living"),
    ("robin-sharma", "Robin Sharma", "spiritual-influencers", "Leadership / Motivation",
     "Leadership author of The Monk Who Sold His Ferrari and personal development programs.",
     "https://www.robinsharma.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["leadership"], "influencer", "living"),
    ("ruby-wax", "Ruby Wax", "spiritual-influencers", "Mindfulness / Comedy",
     "Comedian and mental-health advocate teaching mindfulness and Frazzle courses.",
     "https://www.rubywax.net/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["mindfulness"], "influencer", "living"),
    ("rowan-williams", "Rowan Williams", "spiritual-influencers", "Anglican / Theology",
     "Former Archbishop of Canterbury and theologian engaged in contemplative Christianity.",
     "", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["christianity"], "influencer", "living"),
    ("daniel-goleman", "Daniel Goleman", "spiritual-influencers", "Emotional intelligence",
     "Psychologist who popularized emotional intelligence in business and education.",
     "https://www.danielgoleman.info/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["psychology"], "influencer", "living"),
    ("martin-seligman", "Martin Seligman", "spiritual-influencers", "Positive psychology",
     "Founder of positive psychology movement at the University of Pennsylvania.",
     "https://www.authentichappiness.sas.upenn.edu/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["psychology"], "influencer", "living"),
    ("richard-bach", "Richard Bach", "spiritual-influencers", "Literary spirituality",
     "Author of Jonathan Livingston Seagull and Illusions, blending allegory and mysticism.",
     "", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["literature"], "influencer", "living"),
    ("edith-eger", "Edith Eger", "spiritual-influencers", "Holocaust survivor / Psychology",
     "Psychologist and Auschwitz survivor whose books on choice and healing reached millions.",
     "https://dreditheger.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["psychology"], "influencer", "living"),
    ("karen-armstrong", "Karen Armstrong", "spiritual-influencers", "Comparative religion",
     "Scholar of religion and author of A History of God and Charter for Compassion work.",
     "https://charterforcompassion.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["scholar"], "influencer", "living"),
    ("george-noory", "George Noory", "spiritual-influencers", "Paranormal media",
     "Host of Coast to Coast AM, a long-running paranormal and alternative spirituality radio show.",
     "https://www.coasttocoastam.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["media"], "influencer", "living"),
    ("alex-grey", "Alex Grey", "spiritual-influencers", "Visionary art",
     "Visionary artist whose paintings of the body and spirit influenced psychedelic and New Age culture.",
     "https://alexgrey.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["art"], "influencer", "living"),
    ("bartholomew-i", "Bartholomew I of Constantinople", "spiritual-influencers", "Eastern Orthodox",
     "Ecumenical Patriarch of Constantinople and global Orthodox Christian leader.",
     "https://www.patriarchate.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["orthodox"], "influencer", "living"),
    ("seyyed-hossein-nasr", "Seyyed Hossein Nasr", "spiritual-influencers", "Perennial philosophy",
     "Iranian-American scholar of Islamic and perennial philosophy at George Washington University.",
     "", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["scholar"], "influencer", "living"),
    ("vishen-lakhiani", "Vishen Lakhiani", "spiritual-influencers", "Mindvalley / Personal growth",
     "Founder of Mindvalley, a major online personal-growth and spirituality platform.",
     "https://www.mindvalley.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["online"], "influencer", "living"),
    ("vex-king", "Vex King", "spiritual-influencers", "Social media / Self-love",
     "Influencer and author of Good Vibes, Good Life with a large Instagram following.",
     "https://vexking.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["social-media"], "influencer", "living"),
    ("susan-cain", "Susan Cain", "spiritual-influencers", "Introversion / Quiet",
     "Author of Quiet, reframing introversion and sensitivity in culture and work.",
     "https://www.susancain.net/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["psychology"], "influencer", "living"),
    ("pico-iyer", "Pico Iyer", "spiritual-influencers", "Travel / Contemplative writing",
     "Essayist on travel, stillness, and global spirituality; frequent Watkins list figure.",
     "https://www.picoiyer.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["writing"], "influencer", "living"),
    ("david-wolpe", "David Wolpe", "spiritual-influencers", "Judaism / Rabbi",
     "Influential American rabbi and author on faith and modern life.",
     "https://www.davidwolpe.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["judaism"], "influencer", "living"),
    ("charles-eisenstein", "Charles Eisenstein", "spiritual-influencers", "Sacred economics",
     "Author of Sacred Economics and The More Beautiful World Our Hearts Know Is Possible.",
     "https://charleseisenstein.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["economics"], "influencer", "living"),
    ("fritjof-capra", "Fritjof Capra", "spiritual-influencers", "Systems / Tao of Physics",
     "Physicist and author of The Tao of Physics linking science and Eastern mysticism.",
     "https://fritjofcapra.net/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["science"], "influencer", "living"),
    ("james-hollis", "James Hollis", "spiritual-influencers", "Jungian psychology",
     "Jungian analyst and author on midlife, meaning, and the examined life.",
     "https://www.jameshollis.net/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["jung"], "influencer", "living"),
    ("ronald-hutton", "Ronald Hutton", "spiritual-influencers", "Pagan studies",
     "Historian of British paganism and witchcraft at the University of Bristol.",
     "", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["scholar"], "influencer", "living"),
    ("jack-canfield", "Jack Canfield", "spiritual-influencers", "Chicken Soup / Success",
     "Co-creator of the Chicken Soup for the Soul series and success-training programs.",
     "https://jackcanfield.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["self-help"], "influencer", "living"),
    ("elaine-pagels", "Elaine Pagels", "spiritual-influencers", "Gnostic studies",
     "Religion scholar known for The Gnostic Gospels and early Christian mysticism research.",
     "", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["scholar"], "influencer", "living"),
    ("gary-lachman", "Gary Lachman", "spiritual-influencers", "Occult history",
     "Writer on occultism, Rudolf Steiner, and the history of Western esotericism.",
     "https://garylachman.co.uk/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["esoteric"], "influencer", "living"),
    ("bessel-van-der-kolk", "Bessel van der Kolk", "spiritual-influencers", "Trauma / Body",
     "Psychiatrist and author of The Body Keeps the Score, influential in trauma-informed wellness.",
     "https://www.besselvanderkolk.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["trauma"], "influencer", "living"),
    ("daniel-j-siegel", "Daniel J. Siegel", "spiritual-influencers", "Interpersonal neurobiology",
     "Psychiatrist developing interpersonal neurobiology and mindful parenting frameworks.",
     "https://www.drdansiegel.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["neuroscience"], "influencer", "living"),
    ("acharya-prashant", "Acharya Prashant", "spiritual-influencers", "Vedanta / Digital discourse",
     "Former civil servant turned Vedanta teacher with one of the largest spiritual social-media followings.",
     "https://acharyaprashant.org/", ["https://blog.dharmikvibes.com/p/the-10-most-followed-spiritual-leaders"], ["vedanta", "digital"], "influencer", "living"),
    ("gaur-gopal-das", "Gaur Gopal Das", "spiritual-influencers", "ISKCON / Motivation",
     "Monk and motivational speaker known as the Urban Monk with a global youth audience.",
     "https://gaurgopaldas.com/", ["https://blog.dharmikvibes.com/p/the-10-most-followed-spiritual-leaders"], ["iskcon"], "influencer", "living"),
    ("mark-epstein", "Mark Epstein", "spiritual-influencers", "Buddhist psychotherapy",
     "Psychiatrist integrating Buddhism and psychotherapy; Watkins Spiritual 100 figure.",
     "https://www.drmarkepstein.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://smukti.com/blog/the-united-states-of-awakening-15-spiritual-teachers-leading-americas-soul-revolution"], ["buddhism"], "influencer", "living"),
    ("steve-taylor", "Steve Taylor", "spiritual-influencers", "Transpersonal psychology",
     "Author on spiritual awakening, flow states, and the psychology of transformation.",
     "https://www.stevenmtaylor.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["psychology"], "influencer", "living"),
    ("alice-walker", "Alice Walker", "spiritual-influencers", "Literature / Womanism",
     "Pulitzer-winning author of The Color Purple and spiritual-political essays.",
     "", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["literature"], "influencer", "living"),
    ("thomas-moore", "Thomas Moore", "spiritual-influencers", "Care of the Soul",
     "Author of Care of the Soul bringing soulfulness to everyday life.",
     "https://www.thomasmoore.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["soul"], "influencer", "living"),
    ("rob-bell", "Rob Bell", "spiritual-influencers", "Progressive Christianity",
     "Pastor and author of Love Wins and NOOMA video series.",
     "https://robbell.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["christianity"], "influencer", "living"),
    ("stephen-cope", "Stephen Cope", "spiritual-influencers", "Yoga psychology / Kripalu",
     "Scholar-in-residence at Kripalu Center; author on yoga and Western psychology.",
     "https://kripalu.org/", ["https://smukti.com/blog/the-united-states-of-awakening-15-spiritual-teachers-leading-americas-soul-revolution"], ["yoga"], "influencer", "living"),
    ("phileena-nikole", "Phileena Nikole", "spiritual-influencers", "Contemplative activism",
     "Co-founder of Gravity, a Center for Contemplative Activism.",
     "https://www.gravitycenter.com/", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["contemplative"], "influencer", "living"),
    ("rupi-kaur", "Rupi Kaur", "spiritual-influencers", "Poetry / Instagram",
     "Poet whose Instagram-era verse influenced a generation of spiritual seekers.",
     "https://rupikaur.com/", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["poetry"], "influencer", "living"),
    ("kahlil-gibran", "Kahlil Gibran", "spiritual-influencers", "Poetry / Mysticism",
     "Lebanese poet and author of The Prophet, perennial wisdom in poetic form.",
     "", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life", "https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["poetry"], "influencer", "deceased"),
    ("alan-watts", "Alan Watts", "spiritual-influencers", "Zen / Popular philosophy",
     "British philosopher who popularized Zen and Eastern philosophy in the West.",
     "https://alanwatts.org/", ["https://iamfearlesssoul.com/top-ten-spiritual-teachers/", "https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["zen"], "influencer", "deceased"),
    ("brian-mclaren", "Brian McLaren", "spiritual-influencers", "Progressive Christianity",
     "Former evangelical pastor and author on contemplative Christianity and spiritual migration.",
     "https://brianmclaren.net/", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["christianity"], "influencer", "living"),
    ("barbara-holmes", "Barbara Holmes", "spiritual-influencers", "African American mysticism",
     "Theologian on African American spirituality, mysticism, and crisis contemplation.",
     "", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["contemplative"], "influencer", "living"),
    ("matthew-fox", "Matthew Fox", "spiritual-influencers", "Creation spirituality",
     "Theologian and author of Original Blessing on creation spirituality and feminist theology.",
     "https://www.matthewfox.org/", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["christianity"], "influencer", "living"),
    ("parker-palmer", "Parker Palmer", "spiritual-influencers", "Courage & Renewal",
     "Founder of the Center for Courage & Renewal; author of The Courage to Teach.",
     "https://www.couragerenewal.org/", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["education"], "influencer", "living"),
    ("thelma-hall", "Thelma Hall", "spiritual-influencers", "Lectio divina",
     "Author of Too Deep for Words on lectio divina and contemplative Christian spirituality.",
     "", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["contemplative"], "influencer", "deceased"),
    ("evelyn-underhill", "Evelyn Underhill", "spiritual-influencers", "Christian mysticism",
     "English mystic and author of Mysticism exploring mystic experience across traditions.",
     "", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["mysticism"], "influencer", "deceased"),
    ("howard-thurman", "Howard Thurman", "spiritual-influencers", "Social mysticism",
     "Theologian, mentor to Martin Luther King Jr., and author on the sound of the genuine.",
     "", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["christianity"], "influencer", "deceased"),
    ("james-finley", "James Finley", "spiritual-influencers", "Contemplative Christianity",
     "Psychologist and former student of Thomas Merton; host of Turning to the Mystics podcast.",
     "https://cac.org/", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["contemplative"], "influencer", "living"),
    ("mary-oliver", "Mary Oliver", "spiritual-influencers", "Nature poetry",
     "Pulitzer-winning poet whose nature verse shaped modern contemplative spirituality.",
     "", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["poetry"], "influencer", "deceased"),
    ("resmaa-menakem", "Resmaa Menakem", "spiritual-influencers", "Racialized trauma",
     "Therapist and author of My Grandmother's Hands on embodied racial trauma healing.",
     "https://www.resmaa.com/", ["https://www.andrewglang.com/blog/24-wisdom-teachers-who-have-changed-my-life"], ["trauma"], "influencer", "living"),
    ("howard-ray-carey", "Howard Ray Carey", "spiritual-influencers", "New Thought",
     "New Thought teacher and author.", "",
     ["https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["new-thought"], "influencer", "deceased"),
    ("dushyanth-sridhar", "Dushyanth Sridhar", "spiritual-influencers", "Hindu discourse",
     "Indian spiritual orator on Vaishnavism and Hindu philosophy.", "",
     ["https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["hinduism"], "influencer", "living"),
    ("chaganti-koteswara-rao", "Chaganti Koteswara Rao", "spiritual-influencers", "Hindu pravachan",
     "Telugu spiritual orator on Hindu scriptures.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["hinduism"], "influencer", "living"),
    ("velukkudi-krishnan", "Velukkudi Krishnan", "spiritual-influencers", "Sri Vaishnavism",
     "Tamil spiritual speaker on Sri Vaishnava tradition.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["hinduism"], "influencer", "living"),
    # Watkins / Fearless Soul / Wikipedia New Age — new-age leaders
    ("joe-dispenza", "Dr Joe Dispenza", "new-age", "Neuroscience / Meditation",
     "Chiropractor and author teaching meditation, neuroplasticity, and transformation retreats.",
     "https://drjoedispenza.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["meditation"], "new-age-leader", "living"),
    ("sadhguru", "Sadhguru (Jaggi Vasudev)", "new-age", "Isha Foundation / Yoga",
     "Founder of Isha Foundation; global yogi and speaker on Inner Engineering and ecology.",
     "https://isha.sadhguru.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://iamfearlesssoul.com/top-ten-spiritual-teachers/", "https://blog.dharmikvibes.com/p/the-10-most-followed-spiritual-leaders"], ["yoga"], "new-age-leader", "living"),
    ("sri-sri-ravi-shankar", "Sri Sri Ravi Shankar", "new-age", "Art of Living",
     "Founder of the Art of Living Foundation and Sudarshan Kriya breathing practices.",
     "https://www.srisriravishankar.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://blog.dharmikvibes.com/p/the-10-most-followed-spiritual-leaders"], ["art-of-living"], "new-age-leader", "living"),
    ("tony-nader", "Tony Nader", "new-age", "Transcendental Meditation",
     "Leader of the Transcendental Meditation movement and Maharishi Global Country of World Peace.",
     "https://www.tm.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["tm"], "new-age-leader", "living"),
    ("gregg-braden", "Gregg Braden", "new-age", "Heart coherence / Ancient wisdom",
     "Author blending science, spirituality, and indigenous wisdom in the New Age marketplace.",
     "https://www.greggbraden.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["heart-coherence"], "new-age-leader", "living"),
    ("rupert-sheldrake", "Rupert Sheldrake", "new-age", "Morphic resonance",
     "Biologist proposing morphic fields and morphic resonance; controversial science-spirituality figure.",
     "https://www.sheldrake.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["science"], "new-age-leader", "living"),
    ("bruce-lipton", "Bruce H. Lipton", "new-age", "Epigenetics / Biology of Belief",
     "Cell biologist and author of The Biology of Belief linking consciousness and cell biology.",
     "https://www.brucelipton.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["epigenetics"], "new-age-leader", "living"),
    ("andrew-weil", "Andrew Weil", "new-age", "Integrative medicine",
     "Physician founding integrative medicine at the University of Arizona.",
     "https://drweil.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["medicine"], "new-age-leader", "living"),
    ("brian-weiss", "Brian Weiss", "new-age", "Past-life regression",
     "Psychiatrist known for Many Lives, Many Masters and past-life regression therapy.",
     "https://www.brianweiss.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["regression"], "new-age-leader", "living"),
    ("eben-alexander", "Eben Alexander", "new-age", "Near-death experience",
     "Neurosurgeon author of Proof of Heaven describing a transformative NDE.",
     "https://ebenalexander.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["nde"], "new-age-leader", "living"),
    ("stanislav-grof", "Stanislav Grof", "new-age", "Holotropic breathwork",
     "Psychiatrist co-developing holotropic breathwork and transpersonal psychology.",
     "https://www.stanislavgrof.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["breathwork"], "new-age-leader", "living"),
    ("vadim-zeland", "Vadim Zeland", "new-age", "Reality transurfing",
     "Russian author of Reality Transurfing series on parallel realities and intention.",
     "", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["transurfing"], "new-age-leader", "living"),
    ("raymond-moody", "Raymond Moody", "new-age", "Near-death studies",
     "Philosopher who coined the term near-death experience in Life After Life.",
     "", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["nde"], "new-age-leader", "living"),
    ("caroline-myss", "Caroline Myss", "new-age", "Energy medicine",
     "Medical intuitive and author of Anatomy of the Spirit and Sacred Contracts.",
     "https://myss.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["energy"], "new-age-leader", "living"),
    ("anita-moorjani", "Anita Moorjani", "new-age", "Near-death experience",
     "Author of Dying to Be Me about healing after a reported NDE from lymphoma.",
     "https://anitamoorjani.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["nde"], "new-age-leader", "living"),
    ("richard-rudd", "Richard Rudd", "new-age", "Gene Keys",
     "Creator of the Gene Keys system blending I Ching, genetics, and spirituality.",
     "https://www.genekeys.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["gene-keys"], "new-age-leader", "living"),
    ("dan-millman", "Dan Millman", "new-age", "Way of the Peaceful Warrior",
     "Author of Way of the Peaceful Warrior blending athletic discipline and spiritual allegory.",
     "https://peacefulwarrior.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["literature"], "new-age-leader", "living"),
    ("don-miguel-ruiz", "don Miguel Ruiz", "new-age", "Toltec wisdom",
     "Author of The Four Agreements from Toltec shamanic tradition.",
     "https://www.miguelruiz.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["toltec"], "new-age-leader", "living"),
    ("rhonda-byrne", "Rhonda Byrne", "new-age", "Law of Attraction",
     "Creator of The Secret film and book, mainstreaming Law of Attraction globally.",
     "https://www.thesecret.tv/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://iamfearlesssoul.com/top-ten-spiritual-teachers/"], ["law-of-attraction"], "new-age-leader", "living"),
    ("neale-donald-walsch", "Neale Donald Walsch", "new-age", "Conversations with God",
     "Author of the Conversations with God series channeling divine dialogue.",
     "https://www.nealedonaldwalsch.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://iamfearlesssoul.com/top-ten-spiritual-teachers/", "https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["channeling"], "new-age-leader", "living"),
    ("marianne-williamson", "Marianne Williamson", "new-age", "A Course in Miracles",
     "Author and political activist teaching A Course in Miracles principles.",
     "https://www.marianne.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["acim"], "new-age-leader", "living"),
    ("esther-hicks", "Esther Hicks", "new-age", "Abraham-Hicks / Law of Attraction",
     "Channeler of Abraham teachings on Law of Attraction with Jerry Hicks.",
     "https://www.abraham-hicks.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://iamfearlesssoul.com/top-ten-spiritual-teachers/"], ["law-of-attraction"], "new-age-leader", "living"),
    ("wayne-dyer", "Wayne Dyer", "new-age", "Self-help / Motivation",
     "Motivational author of Your Erroneous Zones and Wishes Fulfilled.",
     "https://www.drwaynedyer.com/", ["https://iamfearlesssoul.com/top-ten-spiritual-teachers/"], ["self-help"], "new-age-leader", "deceased"),
    ("neville-goddard", "Neville Goddard", "new-age", "Law of Assumption",
     "Barbadian-American mystic teaching imagination and the law of assumption.",
     "https://nevillegoddard.com/", ["https://iamfearlesssoul.com/top-ten-spiritual-teachers/"], ["law-of-assumption"], "new-age-leader", "deceased"),
    ("barbara-marx-hubbard", "Barbara Marx Hubbard", "new-age", "Conscious evolution",
     "Futurist and author on conscious evolution and the emergence of a new humanity.",
     "https://barbaramarxhubbard.com/", ["https://iamfearlesssoul.com/top-ten-spiritual-teachers/"], ["evolution"], "new-age-leader", "deceased"),
    ("teal-swan", "Teal Swan", "new-age", "Shadow work / Controversial teacher",
     "Self-help influencer known for shadow work content and large YouTube following.",
     "https://tealswan.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["shadow-work"], "new-age-leader", "living"),
    ("gary-zukav", "Gary Zukav", "new-age", "Seat of the Soul",
     "Author of The Seat of the Soul on authentic power and spiritual partnership.",
     "https://garyzukav.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["authentic-power"], "new-age-leader", "living"),
    ("starhawk", "Starhawk", "new-age", "Wicca / Reclaiming",
     "Author of The Spiral Dance and co-founder of the Reclaiming witchcraft tradition.",
     "https://starhawk.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["wicca"], "new-age-leader", "living"),
    ("julia-cameron", "Julia Cameron", "new-age", "Artist's Way",
     "Author of The Artist's Way, teaching morning pages and creative recovery.",
     "https://juliacameronlive.com/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["creativity"], "new-age-leader", "living"),
    ("maharishi-mahesh-yogi", "Maharishi Mahesh Yogi", "new-age", "Transcendental Meditation",
     "Founder of the Transcendental Meditation movement and Maharishi University.",
     "https://www.maharishi.org/", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["tm"], "new-age-leader", "deceased"),
    ("elizabeth-clare-prophet", "Elizabeth Clare Prophet", "new-age", "Summit Lighthouse",
     "Leader of the Summit Lighthouse and ascended masters teachings.",
     "", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["ascended-masters"], "new-age-leader", "deceased"),
    ("lee-carroll", "Lee Carroll", "new-age", "Kryon channeling",
     "Channeler of Kryon messages since 1989, prolific New Age author.",
     "https://www.kryon.com/", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["channeling"], "new-age-leader", "living"),
    ("j-z-knight", "J. Z. Knight", "new-age", "Ramtha channeling",
     "Channeler of Ramtha, a 35,000-year-old warrior spirit, since the 1970s.",
     "https://www.ramtha.com/", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["channeling"], "new-age-leader", "living"),
    ("james-arthur-ray", "James Arthur Ray", "new-age", "The Secret / Sweat lodge",
     "Self-help speaker featured in The Secret; controversial sweat-lodge incident in 2009.",
     "", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["self-help"], "new-age-leader", "living"),
    ("ilchi-lee", "Ilchi Lee", "new-age", "Brain Wave Vibration",
     "Korean-born founder of Body & Brain and Brain Education programs.",
     "https://ilchi.com/", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["brain-education"], "new-age-leader", "living"),
    ("linda-goodman", "Linda Goodman", "new-age", "Astrology",
     "Astrologer whose Sun Signs (1968) popularized astrology for mass audiences.",
     "", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["astrology"], "new-age-leader", "deceased"),
    ("laurie-cabot", "Laurie Cabot", "new-age", "Witchcraft",
     "Official Witch of Salem and founder of the Cabot Tradition of Witchcraft.",
     "https://lauriecabot.com/", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["witchcraft"], "new-age-leader", "living"),
    ("jose-arguelles", "José Argüelles", "new-age", "Mayan calendar / Harmonic Convergence",
     "Author who promoted the Harmonic Convergence and Dreamspell calendar system.",
     "", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["mayan"], "new-age-leader", "deceased"),
    ("grigori-grabovoi", "Grigori Grabovoi", "new-age", "Number sequences",
     "Russian figure known for controversial healing number sequences and teachings.",
     "", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["controversial"], "new-age-leader", "living"),
    ("marc-gafni", "Marc Gafni", "new-age", "Integral spirituality",
     "Former rabbi and integral spirituality teacher; controversial public figure.",
     "", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["integral"], "new-age-leader", "living"),
    ("kamlesh-patel", "Kamlesh Patel (Daaji)", "new-age", "Heartfulness",
     "Global guide of Heartfulness meditation (Sahaj Marg / SRCM tradition).",
     "https://heartfulness.org/", ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["heartfulness"], "new-age-leader", "living"),
    ("prem-rawat", "Prem Rawat", "new-age", "Peace / Knowledge",
     "Speaker on inner peace and Knowledge techniques; formerly Guru Maharaj Ji.",
     "https://www.wopg.org/", ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025"], ["peace"], "new-age-leader", "living"),
    ("gabrielle-bernstein", "Gabrielle Bernstein", "new-age", "Spirit Junkie",
     "Self-help author and speaker on manifesting and spiritual sobriety.",
     "https://gabbybernstein.com/", ["https://iamfearlesssoul.com/top-ten-spiritual-teachers/"], ["self-help"], "new-age-leader", "living"),
    ("marshall-vian-summers", "Marshall Vian Summers", "new-age", "New Message from God",
     "Claimed receiver of the New Message from God; author of Steps to Knowledge.",
     "https://www.newmessage.org/", ["https://iamfearlesssoul.com/top-ten-spiritual-teachers/"], ["channeling"], "new-age-leader", "living"),
    ("amma", "Amma (Mata Amritanandamayi)", "new-age", "Hugging saint / Humanitarian",
     "Indian spiritual leader known for embracing devotees and humanitarian work.",
     "https://www.amma.org/",
     ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://blog.dharmikvibes.com/p/the-10-most-followed-spiritual-leaders"], ["humanitarian"], "new-age-leader", "living"),
    ("iyanla-vanzant", "Iyanla Vanzant", "new-age", "Oprah / Life coaching",
     "Inspirational speaker and former host of Iyanla: Fix My Life on OWN network.",
     "https://www.iyanla.com/",
     ["https://www.watkinsmagazine.com/watkins-spiritual-100-list-for-2025", "https://blog.dharmikvibes.com/p/the-10-most-followed-spiritual-leaders"], ["life-coaching"], "new-age-leader", "living"),
    ("vera-stanley-alder", "Vera Stanley Alder", "new-age", "Mysticism",
     "British occultist and author on mysticism and the inner life.", "",
     ["https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["mysticism"], "new-age-leader", "deceased"),
    ("benjamin-creme", "Benjamin Creme", "new-age", "Maitreya / Share International",
     "Proponent of Maitreya the World Teacher and Share International.",
     "https://share-international.org/",
     ["https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["maitreya"], "new-age-leader", "deceased"),
    ("peter-deunov", "Peter Deunov", "new-age", "Esoteric Christianity",
     "Bulgarian spiritual teacher; teacher of Omraam Mikhaël Aïvanhov.", "",
     ["https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["esoteric"], "new-age-leader", "deceased"),
    ("flower-newhouse", "Flower A. Newhouse", "new-age", "Christian mysticism",
     "Founder of Questhaven and Christian mystic teacher.", "",
     ["https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["christian-mysticism"], "new-age-leader", "deceased"),
    ("maurice-nicoll", "Maurice Nicoll", "new-age", "Fourth Way",
     "Psychiatrist and student of Gurdjieff and Ouspensky.", "",
     ["https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["fourth-way"], "new-age-leader", "deceased"),
    ("om-swami", "Om Swami", "new-age", "Himalayan monk",
     "Monk and author on meditation and monastic life.", "https://omswami.com/",
     ["https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["monastic"], "new-age-leader", "living"),
    ("baskaran-pillai", "Baskaran Pillai", "new-age", "Siddha / Tamil spirituality",
     "Founder of Pillai Center teaching Tamil Siddha traditions.", "https://www.pillaicenter.com/",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["siddha"], "new-age-leader", "living"),
    ("avdhoot-shivanand", "Avdhoot Shivanand", "new-age", "Shivyog",
     "Founder of Shivyog meditation programs.", "https://shivyog.com/",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["meditation"], "new-age-leader", "living"),
    ("eileen-caddy", "Eileen Caddy", "new-age", "Findhorn",
     "Co-founder of the Findhorn Foundation receiving inner guidance.", "https://www.findhorn.org/",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["findhorn"], "new-age-leader", "deceased"),
    ("peter-caddy", "Peter Caddy", "new-age", "Findhorn",
     "Co-founder of the Findhorn Foundation community.", "https://www.findhorn.org/",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["findhorn"], "new-age-leader", "deceased"),
    ("dorothy-maclean", "Dorothy Maclean", "new-age", "Findhorn",
     "Co-founder of Findhorn known for deva communication.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["findhorn"], "new-age-leader", "deceased"),
    ("kalki-bhagawan", "Kalki Bhagawan", "new-age", "Oneness Movement",
     "Indian guru founder of the Oneness Movement.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["oneness"], "new-age-leader", "living"),
    ("mark-l-prophet", "Mark L. Prophet", "new-age", "Summit Lighthouse",
     "Co-founder of the Summit Lighthouse ascended masters movement.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["ascended-masters"], "new-age-leader", "deceased"),
    ("jeff-divine", "Jeff Divine", "new-age", "Twin Flames Universe",
     "Co-leader of Twin Flames Universe with Shaleia Divine.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["controversial"], "new-age-leader", "living"),
    ("shaleia-divine", "Shaleia Divine", "new-age", "Twin Flames Universe",
     "Co-leader of Twin Flames Universe.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["controversial"], "new-age-leader", "living"),
    ("zinovia-dushkova", "Zinovia Dushkova", "new-age", "Esoteric writings",
     "Russian author on hidden Mahatma teachings.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["esoteric"], "new-age-leader", "living"),
    ("djwhal-khul", "Djwhal Khul", "new-age", "Theosophy / Alice Bailey",
     "Ascended master in Alice Bailey's Theosophical writings.", "",
     ["https://en.wikiquote.org/wiki/Category:Spiritual_teachers"], ["theosophy"], "new-age-leader", "deceased"),
    ("edna-wheeler-ballard", "Edna Anne Wheeler Ballard", "new-age", "I AM Activity",
     "Co-founder of the I AM Activity with Guy Ballard.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["i-am"], "new-age-leader", "deceased"),
    ("rolling-thunder", "Rolling Thunder", "new-age", "Native American teacher",
     "Intertribal medicine man and environmental activist.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["indigenous"], "new-age-leader", "deceased"),
    ("brooke-medicine-eagle", "Brooke Medicine Eagle", "new-age", "Native American wisdom",
     "Author on indigenous wisdom and earth spirituality.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["indigenous"], "new-age-leader", "living"),
    ("cheiro", "Cheiro", "new-age", "Palmistry",
     "Irish palmist and astrologer popular in the early 20th century.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["astrology"], "new-age-leader", "deceased"),
    ("kripalu-maharaj", "Kripalu Maharaj", "new-age", "Bhakti yoga",
     "Indian guru of Bhakti yoga and Prem Mandir.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["bhakti"], "new-age-leader", "deceased"),
    ("geraldine-innocente", "Geraldine Innocente", "new-age", "Bridge to Freedom",
     "Messenger in the Bridge to Freedom ascended masters dispensation.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["ascended-masters"], "new-age-leader", "deceased"),
    ("jomanda", "Jomanda", "new-age", "Channeling",
     "Dutch spiritual healer and channeler.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["channeling"], "new-age-leader", "deceased"),
    ("dorothy-martin", "Dorothy Martin", "new-age", "Seekers / UFO religion",
     "Figure in the Seekers UFO religion study (When Prophecy Fails).", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["ufo"], "new-age-leader", "deceased"),
    ("ernest-norman", "Ernest Norman", "new-age", "Unarius",
     "Co-founder of Unarius Academy of Science.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["ufo"], "new-age-leader", "deceased"),
    ("sheena-govan", "Sheena Govan", "new-age", "Fourth Way",
     "Scottish spiritual teacher in the Gurdjieff tradition.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["fourth-way"], "new-age-leader", "deceased"),
    ("nina-graboi", "Nina Graboi", "new-age", "Psychedelic spirituality",
     "Author on LSD experiences and spiritual search.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["psychedelic"], "new-age-leader", "deceased"),
    ("william-phillips-hall", "William Phillips Hall", "new-age", "New Thought",
     "New Thought author and teacher.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["new-thought"], "new-age-leader", "deceased"),
    ("amy-carlson", "Amy Carlson", "new-age", "Love Has Won",
     "Leader of Love Has Won spiritual group.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["controversial"], "new-age-leader", "deceased"),
    ("tomislav-vlasic", "Tomislav Vlašić", "new-age", "Sixties sect",
     "Former leader associated with New Age communities in Europe.", "",
     ["https://en.wikipedia.org/wiki/Category:New_Age_spiritual_leaders"], ["controversial"], "new-age-leader", "living"),
]

# Existing teacher IDs elsewhere — tag only, do not duplicate
TAG_EXISTING: dict[str, list[str]] = {
    "adyashanti": ["new-age"],
    "byron-katie": ["new-age"],
    "deepak-chopra": ["new-age"],
    "eckhart-tolle": ["new-age"],
    "gangaji": ["new-age"],
    "mooji": ["new-age"],
    "rupert-spira": ["new-age"],
    "bentinho-massaro": ["new-age"],
    "ken-wilber": ["spiritual-influencer"],
    "richard-rohr": ["spiritual-influencer"],
    "mirabai-starr": ["spiritual-influencer"],
}


def yaml_quote(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def tradition_label(folder: str) -> str:
    if folder == "new-age":
        return "New Age"
    if folder == "spiritual-influencers":
        return "Spiritual Influencers"
    return folder.replace("-", " ").title()


def build_id_index() -> dict[str, Path]:
    index: dict[str, Path] = {}
    for md in ROOT.rglob("*.md"):
        if md.name == "index.md" or md.name == "TAXONOMY.md":
            continue
        text = md.read_text(encoding="utf-8")
        m = re.match(r"^---\s*\n.*?^id:\s*(\S+)", text, re.MULTILINE | re.DOTALL)
        if m:
            index[m.group(1)] = md
    return index


def parse_tags(text: str) -> list[str]:
    block_match = re.search(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not block_match:
        return []
    block = block_match.group(1)
    inline = re.search(r"^tags:\s*\[(.*)\]", block, re.MULTILINE)
    if inline:
        inner = inline.group(1).strip()
        if not inner:
            return []
        tags: list[str] = []
        for quoted, bare in re.findall(r'"([^"]+)"|(\w[\w-]*)', inner):
            tags.append(quoted or bare)
        return tags
    multiline = re.search(r"^tags:\s*\n((?:  - .+\n)+)", block, re.MULTILINE)
    if multiline:
        return [t.strip().strip('"') for t in re.findall(r"^  - (.+)$", multiline.group(1), re.MULTILINE)]
    return []


def write_tags(text: str, tags: list[str]) -> str:
    unique = list(dict.fromkeys(tags))
    multiline = re.search(r"^tags:\s*\n((?:  - .+\n)+)", text, re.MULTILINE)
    if multiline:
        tag_block = "tags:\n" + "".join(f"  - {t}\n" for t in unique)
        return text[: multiline.start()] + tag_block + text[multiline.end() :]
    if re.search(r"^tags:\s*\[", text, re.MULTILINE):
        tag_str = ", ".join(unique)
        return re.sub(r"^tags:\s*\[.*\]", f"tags: [{tag_str}]", text, count=1, flags=re.MULTILINE)
    return re.sub(
        r"^(docusaurus_category: .+)$",
        rf"\1\ntags: [{', '.join(unique)}]",
        text,
        count=1,
        flags=re.MULTILINE,
    )


def add_tags_to_file(path: Path, new_tags: list[str], sources: list[str]) -> bool:
    text = path.read_text(encoding="utf-8")
    changed = False
    existing_tags = parse_tags(text)
    for tag in new_tags:
        if tag not in existing_tags:
            existing_tags.append(tag)
            changed = True

    if changed:
        text = write_tags(text, existing_tags)
        # Remove accidental duplicate inline tags block added by older runs
        text = re.sub(r"\n^tags: \[[^\]]+\]\n(?=profile_completeness:)", "\n", text, count=1, flags=re.MULTILINE)

    for src in sources:
        if src not in text:
            text = re.sub(
                r"^(sources:\s*\n(?:  - .+\n)*)",
                lambda m: m.group(1) + f'  - {yaml_quote(src)}\n',
                text,
                count=1,
                flags=re.MULTILINE,
            )
            if src not in text:
                if re.search(r"^profile_completeness:", text, re.MULTILINE):
                    text = re.sub(
                        r"^(profile_completeness: .+)$",
                        f"sources:\n  - {yaml_quote(src)}\n\\1",
                        text,
                        count=1,
                        flags=re.MULTILINE,
                    )
                elif re.search(r"^last_updated:", text, re.MULTILINE):
                    text = re.sub(
                        r"^(last_updated: .+)$",
                        f"sources:\n  - {yaml_quote(src)}\n\\1",
                        text,
                        count=1,
                        flags=re.MULTILINE,
                    )
            changed = True

    if changed:
        text = re.sub(r'^last_updated: "[^"]*"', f'last_updated: "{TODAY}"', text, count=1, flags=re.MULTILINE)
        path.write_text(text, encoding="utf-8")
    return changed


def make_page(entry: Entry) -> str:
    slug, name, folder, sub_tradition, bio, website, sources, extra_tags, profile_type, status = entry
    tradition = tradition_label(folder)
    category_tag = "new-age" if folder == "new-age" else "spiritual-influencer"
    tags = [category_tag, profile_type.replace("-leader", ""), *extra_tags]
    tag_line = ", ".join(dict.fromkeys(tags))

    died = "null" if status == "living" else '""'
    status_val = status if status in ("living", "deceased") else "living"
    website_line = f"website: {yaml_quote(website)}\n" if website else 'website: ""\n'
    source_lines = "\n".join(f"  - {yaml_quote(s)}" for s in sources) if sources else '  - ""'

    return f"""---
id: {slug}
name: {yaml_quote(name)}
known_also_as: []
photo_url: ""
born: null
died: {died}
status: {status_val}
nationality: ""
birth_place: ""
current_location: ""
primary_tradition: {yaml_quote(tradition)}
sub_tradition: {yaml_quote(sub_tradition)}
school: ""
lineage_chain: []
teacher: ""
dharma_transmission: false
core_teachings:
  - {yaml_quote(bio[:120])}
approach: ""
teaching_style: []
key_concepts: []
languages_spoken: []
languages_taught_in: []
{website_line}online_teachings: true
tags: [{tag_line}]
era: contemporary
nondual_emphasis: contextual
profile_type: {profile_type}
docusaurus_category: {folder}
profile_completeness: stub
last_updated: "{TODAY}"
sources:
{source_lines}
---

# {name}

{bio}
"""


def main() -> None:
    id_index = build_id_index()
    report = {"created": [], "tagged": [], "skipped": [], "errors": []}

    for entry in ENTRIES:
        slug = entry[0]
        folder = entry[2]
        sources = entry[6]
        profile_type = entry[8]
        category_tag = "new-age" if folder == "new-age" else "spiritual-influencer"

        if slug in id_index:
            path = id_index[slug]
            if add_tags_to_file(path, [category_tag], sources):
                report["tagged"].append({"id": slug, "path": str(path.relative_to(ROOT))})
            else:
                report["skipped"].append({"id": slug, "reason": "already exists"})
            continue

        out_dir = ROOT / folder
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{slug}.md"
        if out_path.exists():
            report["skipped"].append({"id": slug, "reason": "file exists"})
            continue

        out_path.write_text(make_page(entry), encoding="utf-8")
        id_index[slug] = out_path
        report["created"].append({"id": slug, "path": str(out_path.relative_to(ROOT))})

    for slug, tags in TAG_EXISTING.items():
        path = id_index.get(slug)
        if not path:
            report["errors"].append({"id": slug, "error": "not found for tagging"})
            continue
        if add_tags_to_file(path, tags, []):
            report["tagged"].append({"id": slug, "path": str(path.relative_to(ROOT)), "via": "TAG_EXISTING"})

    report_path = ROOT / "scripts" / "curated-lists-import-report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"Created: {len(report['created'])}")
    print(f"Tagged:  {len(report['tagged'])}")
    print(f"Skipped: {len(report['skipped'])}")
    print(f"Errors:  {len(report['errors'])}")
    print(f"Report:  {report_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
