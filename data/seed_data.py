# -*- coding: utf-8 -*-
"""
ArcheoData бастапқы деректері (seed).

Маңызды ескерту:
* Тарихи мәліметтер ашық ғылыми және ресми дереккөздерге (archaeology.kz тізілімі,
  ЮНЕСКО, ғылыми мақалалар) негізделген. Әр нысанның "sources" өрісінде көрсетілген.
* Координаттар әдейі ЖУЫҚТАЛҒАН (елді мекен / аудан деңгейі, ~0.1°).
  Қорғалатын археологиялық орындардың нақты координаттары жарияланбайды.
* Даталау бойынша ғалымдар арасында пікір алшақтығы болса, ол мәтінде белгіленген.
"""

# ---------------------------------------------------------------------------
# Облыстар (әкімшілік орталықтарының координаттары — ойын мен сүзгі үшін)
# ---------------------------------------------------------------------------
REGIONS = {
    "astana":      ("Астана қаласы", "г. Астана", "Astana city", 51.13, 71.43),
    "almaty_city": ("Алматы қаласы", "г. Алматы", "Almaty city", 43.24, 76.89),
    "shymkent":    ("Шымкент қаласы", "г. Шымкент", "Shymkent city", 42.32, 69.59),
    "abai":        ("Абай облысы", "Абайская область", "Abai Region", 50.41, 80.23),
    "akmola":      ("Ақмола облысы", "Акмолинская область", "Akmola Region", 53.28, 69.39),
    "aktobe":      ("Ақтөбе облысы", "Актюбинская область", "Aktobe Region", 50.28, 57.17),
    "almaty":      ("Алматы облысы", "Алматинская область", "Almaty Region", 43.87, 77.07),
    "atyrau":      ("Атырау облысы", "Атырауская область", "Atyrau Region", 47.11, 51.92),
    "wko":         ("Батыс Қазақстан облысы", "Западно-Казахстанская область", "West Kazakhstan Region", 51.23, 51.37),
    "zhambyl":     ("Жамбыл облысы", "Жамбылская область", "Zhambyl Region", 42.90, 71.37),
    "zhetisu":     ("Жетісу облысы", "Область Жетысу", "Zhetisu Region", 45.02, 78.37),
    "karaganda":   ("Қарағанды облысы", "Карагандинская область", "Karaganda Region", 49.80, 73.10),
    "kostanay":    ("Қостанай облысы", "Костанайская область", "Kostanay Region", 53.21, 63.62),
    "kyzylorda":   ("Қызылорда облысы", "Кызылординская область", "Kyzylorda Region", 44.85, 65.51),
    "mangystau":   ("Маңғыстау облысы", "Мангистауская область", "Mangystau Region", 43.65, 51.17),
    "pavlodar":    ("Павлодар облысы", "Павлодарская область", "Pavlodar Region", 52.29, 76.97),
    "nko":         ("Солтүстік Қазақстан облысы", "Северо-Казахстанская область", "North Kazakhstan Region", 54.87, 69.15),
    "turkistan":   ("Түркістан облысы", "Туркестанская область", "Turkistan Region", 43.30, 68.25),
    "ulytau":      ("Ұлытау облысы", "Улытауская область", "Ulytau Region", 47.78, 67.71),
    "eko":         ("Шығыс Қазақстан облысы", "Восточно-Казахстанская область", "East Kazakhstan Region", 49.95, 82.62),
}

# ---------------------------------------------------------------------------
# Нысан түрлері
# ---------------------------------------------------------------------------
SITE_TYPES = {
    "mausoleum":  ("Кесене / мемориал", "Мавзолей / мемориал", "Mausoleum / memorial"),
    "city":       ("Қалашық", "Городище", "Ancient town"),
    "settlement": ("Қоныс", "Поселение", "Settlement"),
    "kurgan":     ("Қорған", "Курган", "Burial mound"),
    "petroglyph": ("Петроглифтер", "Петроглифы", "Petroglyphs"),
    "palace":     ("Сарай кешені", "Дворцовый комплекс", "Palace complex"),
    "necropolis": ("Қорым / некрополь", "Некрополь", "Necropolis"),
}

# ---------------------------------------------------------------------------
# Тарихи кезеңдер
# ---------------------------------------------------------------------------
PERIODS = [
    {
        "key": "stone", "ord": 1,
        "name_kk": "Тас дәуірі", "name_ru": "Каменный век", "name_en": "Stone Age",
        "years_kk": "б.з.д. ~1 млн жыл – б.з.д. III мың жылдық (энеолитті қоса)",
        "years_ru": "~1 млн лет до н.э. – III тыс. до н.э. (включая энеолит)",
        "years_en": "c. 1 million years ago – 3rd millennium BC (incl. Eneolithic)",
        "desc_kk": "Қазақстан аумағындағы ең ерте адам іздері Қаратау жотасындағы палеолит тұрақтарымен байланысты. "
                   "Энеолит кезеңінде (мыс-тас дәуірі) Солтүстік Қазақстандағы Ботай мәдениеті жылқыны шаруашылықта ерте пайдаланудың "
                   "маңызды дәлелдерін берді.",
        "desc_ru": "Древнейшие следы человека на территории Казахстана связаны с палеолитическими стоянками хребта Каратау. "
                   "В энеолите ботайская культура Северного Казахстана дала важные свидетельства раннего использования лошади.",
        "desc_en": "The earliest human traces in Kazakhstan are linked to Palaeolithic sites in the Karatau range. "
                   "In the Eneolithic, the Botai culture of North Kazakhstan provided key evidence of early horse use.",
        "culture_kk": "Тас құралдар, аңшылық, энеолитте — жылқы шаруашылығының алғашқы іздері.",
        "culture_ru": "Каменные орудия, охота, в энеолите — первые следы коневодства.",
        "culture_en": "Stone tools, hunting; in the Eneolithic — first traces of horse husbandry.",
    },
    {
        "key": "bronze", "ord": 2,
        "name_kk": "Қола дәуірі", "name_ru": "Бронзовый век", "name_en": "Bronze Age",
        "years_kk": "б.з.д. III мың жылдықтың соңы – б.з.д. I мың жылдықтың басы",
        "years_ru": "конец III – начало I тыс. до н.э.",
        "years_en": "late 3rd – early 1st millennium BC",
        "desc_kk": "Андронов және Беғазы-Дәндібай мәдениеттері кезеңі. Металлургия, мал шаруашылығы мен егіншілік дамыды. "
                   "Жартастарға салынған суреттер (петроглифтер) кең тарады — олардың ең әйгілісі Таңбалы шатқалында.",
        "desc_ru": "Эпоха андроновской и бегазы-дандыбаевской культур: развитие металлургии, скотоводства и земледелия. "
                   "Широко распространились петроглифы — самые известные в урочище Тамгалы.",
        "desc_en": "The era of the Andronovo and Begazy-Dandybai cultures: metallurgy, herding and farming developed. "
                   "Rock art spread widely — most famously at Tamgaly.",
        "culture_kk": "Қола құралдар, кен өндіру, тас жәшікті қорымдар, петроглифтер.",
        "culture_ru": "Бронзовые орудия, горное дело, могильники с каменными ящиками, петроглифы.",
        "culture_en": "Bronze tools, mining, stone-cist burials, petroglyphs.",
    },
    {
        "key": "saka", "ord": 3,
        "name_kk": "Сақ дәуірі", "name_ru": "Сакская эпоха", "name_en": "Saka era",
        "years_kk": "б.з.д. VIII – III ғғ.", "years_ru": "VIII – III вв. до н.э.", "years_en": "8th – 3rd centuries BC",
        "desc_kk": "Ерте көшпелілер — сақтар дәуірі. Патшалық қорғандар, «аң стиліндегі» өнер, алтын бұйымдар. "
                   "Есік қорғанындағы «Алтын адам» және Алтайдағы Берел қорғандары — осы кезеңнің ең белгілі ескерткіштері.",
        "desc_ru": "Эпоха ранних кочевников — саков: царские курганы, искусство «звериного стиля», золотые изделия. "
                   "«Золотой человек» из кургана Иссык и Берельские курганы на Алтае — самые известные памятники.",
        "desc_en": "The era of early nomads — the Saka: royal kurgans, 'animal style' art, gold work. "
                   "The 'Golden Man' of Issyk and the Berel kurgans in Altai are its best-known monuments.",
        "culture_kk": "Аң стилі, алтын әшекейлер, қола қазандар, патшалық қорғандар.",
        "culture_ru": "Звериный стиль, золотые украшения, бронзовые котлы, царские курганы.",
        "culture_en": "Animal style, gold ornaments, bronze cauldrons, royal kurgans.",
    },
    {
        "key": "hun", "ord": 4,
        "name_kk": "Ғұн дәуірі", "name_ru": "Гуннская эпоха", "name_en": "Hun era",
        "years_kk": "б.з.д. III ғ. – б.з. V ғ.", "years_ru": "III в. до н.э. – V в. н.э.", "years_en": "3rd c. BC – 5th c. AD",
        "desc_kk": "Ғұндар, үйсіндер және қаңлылар бірлестіктерінің кезеңі. Оңтүстік Қазақстанда Сырдария бойында "
                   "отырықшы қоныстар мен алғашқы қалалық мекендер (оның ішінде Отырар алқабындағы) пайда бола бастады.",
        "desc_ru": "Период объединений хунну, усуней и канглы. На юге Казахстана, по Сырдарье, возникали оседлые "
                   "поселения и первые городские центры, в том числе в Отырарском оазисе.",
        "desc_en": "The period of the Xiongnu, Wusun and Kangju unions. In southern Kazakhstan along the Syr Darya, "
                   "settled communities and early urban centres emerged, including in the Otrar oasis.",
        "culture_kk": "Үйсін қорғандары, қаңлы қоныстары, отырықшы және көшпелі мәдениеттердің өзара байланысы.",
        "culture_ru": "Усуньские курганы, поселения канглы, взаимодействие оседлой и кочевой культур.",
        "culture_en": "Wusun kurgans, Kangju settlements, interaction of settled and nomadic cultures.",
    },
    {
        "key": "turk", "ord": 5,
        "name_kk": "Түркі дәуірі", "name_ru": "Тюркская эпоха", "name_en": "Turkic era",
        "years_kk": "VI – X ғғ.", "years_ru": "VI – X вв.", "years_en": "6th – 10th centuries",
        "desc_kk": "552 жылы Түрік қағанаты құрылды. Кейін Батыс Түрік, Түргеш, Қарлұқ мемлекеттері өмір сүрді. "
                   "Руникалық жазу, балбал тастар, Жібек жолы бойындағы қалалар өркендеді. 751 жылы Талас шайқасы болды.",
        "desc_ru": "В 552 г. возник Тюркский каганат, затем Западнотюркский, Тюргешский и Карлукский. "
                   "Руническая письменность, каменные изваяния, рост городов на Шёлковом пути; в 751 г. — Таласская битва.",
        "desc_en": "The Turkic Khaganate arose in 552, followed by the Western Turkic, Turgesh and Karluk states. "
                   "Runic script, stone statues and Silk Road towns flourished; the Battle of Talas took place in 751.",
        "culture_kk": "Руникалық жазба, балбал тастар, керуен жолдары, қалалық мәдениет.",
        "culture_ru": "Руника, балбалы, караванные пути, городская культура.",
        "culture_en": "Runic inscriptions, balbal stones, caravan routes, urban culture.",
    },
    {
        "key": "medieval", "ord": 6,
        "name_kk": "Орта ғасырлар", "name_ru": "Средневековье", "name_en": "Middle Ages",
        "years_kk": "X – XV ғғ.", "years_ru": "X – XV вв.", "years_en": "10th – 15th centuries",
        "desc_kk": "Қарахандар, оғыздар, қыпшақтар кезеңі; XIII ғасырдағы моңғол жорықтары және Алтын Орда (Жошы ұлысы). "
                   "Отырар, Сауран, Сарайшық сияқты қалалар, Айша бибі мен Қожа Ахмет Ясауи кесенелері — осы дәуірдің мұрасы.",
        "desc_ru": "Эпоха Караханидов, огузов и кыпчаков; монгольские походы XIII в. и Золотая Орда (Улус Джучи). "
                   "Города Отрар, Сауран, Сарайшык, мавзолеи Айша-биби и Ходжи Ахмеда Ясави — наследие этой эпохи.",
        "desc_en": "The era of the Karakhanids, Oghuz and Kipchaks; the 13th-century Mongol campaigns and the Golden Horde. "
                   "Otrar, Sauran, Saraishyk and the mausoleums of Aisha Bibi and Khoja Ahmed Yasawi are its legacy.",
        "culture_kk": "Қалалық сәулет, күйдірілген кірпіш, ою-өрнекті терракота, ғылым мен ислам мәдениеті.",
        "culture_ru": "Городская архитектура, жжёный кирпич, резная терракота, наука и исламская культура.",
        "culture_en": "Urban architecture, fired brick, carved terracotta, science and Islamic culture.",
    },
    {
        "key": "khanate", "ord": 7,
        "name_kk": "Қазақ хандығы", "name_ru": "Казахское ханство", "name_en": "Kazakh Khanate",
        "years_kk": "XV ғ. ортасы – XIX ғ. бірінші жартысы", "years_ru": "сер. XV – первая пол. XIX в.",
        "years_en": "mid-15th – first half of 19th century",
        "desc_kk": "Дәстүрлі дата бойынша 1465 жылы Керей мен Жәнібек хандар Қазақ хандығын құрды. "
                   "Тәуке ханның «Жеті жарғысы», жоңғар шапқыншылығына қарсы күрес, батырлар мен билердің тарихи рөлі — осы кезеңнің белгілері.",
        "desc_ru": "По традиционной дате в 1465 г. Керей и Жанибек основали Казахское ханство. "
                   "«Жеті жарғы» хана Тауке, борьба с джунгарами, роль батыров и биев — черты эпохи.",
        "desc_en": "By the traditional date of 1465, Kerei and Zhanibek founded the Kazakh Khanate. "
                   "Tauke Khan's 'Zheti Zhargy' code, the struggle against the Dzungars and the role of batyrs and biys mark the era.",
        "culture_kk": "Көшпелі мәдениет, жырау поэзиясы, кесенелер мен құлпытастар, тамғалар.",
        "culture_ru": "Кочевая культура, поэзия жырау, мавзолеи и надгробия-кулпытасы, тамги.",
        "culture_en": "Nomadic culture, zhyrau poetry, mausoleums and kulpytas tombstones, tamgas.",
    },
]

# ---------------------------------------------------------------------------
# Тарихи нысандар (15)
# ---------------------------------------------------------------------------
SITES = [
    {
        "slug": "abat_baitak", "type": "mausoleum", "region": "aktobe",
        "district": "Қобда ауданы, Талдысай ауылының оңтүстігінде",
        "lat": 50.1, "lon": 55.6, "periods": "medieval",
        "dating": "XIV–XV ғғ.", "featured": 1,
        "name_kk": "Абат-Байтақ кесенесі", "name_ru": "Мавзолей Абат-Байтак", "name_en": "Abat-Baitak Mausoleum",
        "desc_kk": "Абат-Байтақ — Ақтөбе облысы Қобда ауданында, Талдысай ауылынан оңтүстікке қарай шамамен 12 км жерде орналасқан "
                   "XIV ғасырдан XX ғасыр басына дейінгі қорым мен оның атымен аталатын кесене. Кесене күйдірілген кірпіштен "
                   "қапталған, шошақ шатырлы қос күмбезді құрылыс; сыртқы өлшемі шамамен 9,5×9,8 м. "
                   "Ол туралы алғашқы жазбаша мәлімет XVIII ғасырға жатады (П.И. Рычков «Байтан» атауымен тіркеген).",
        "desc_ru": "Абат-Байтак — некрополь XIV – начала XX вв. и одноимённый мавзолей в Хобдинском районе Актюбинской области, "
                   "примерно в 12 км южнее села Талдысай. Портально-купольное сооружение с шатровым двойным покрытием, облицованное жжёным кирпичом.",
        "desc_en": "Abat-Baitak is a necropolis (14th – early 20th c.) and the mausoleum that gives it its name, about 12 km south of "
                   "Taldysai in Khobda district, Aktobe Region. It is a portal-domed building with a conical double roof faced with fired brick.",
        "significance_kk": "Батыс Қазақстанда сирек сақталған, күйдірілген кірпіштен салынған шатыр күмбезді ортағасырлық кесенелердің бірі. "
                           "Республикалық маңызы бар тарихи-мәдени ескерткіш; ескерткіштерде араб графикалы эпитафиялар мен тамғалар бар.",
        "significance_ru": "Один из немногих сохранившихся в регионе средневековых мавзолеев из жжёного кирпича с шатровым куполом; памятник республиканского значения.",
        "significance_en": "One of the few surviving medieval fired-brick mausoleums with a conical dome in the region; a monument of national significance.",
        "sources": "Қазақстанның киелі орындарының географиясы / ред. Б.Ә. Байтанаев. – Алматы: Ә.Х. Марғұлан атындағы Археология институты, 2017.\n"
                   "archaeology.kz: Abat-Baitak, the necropolis — https://archaeology.kz/en/heritages/abat-baitaq-qorymy\n"
                   "Бисембаев А. және т.б. Ақтөбе облысы аумағындағы Жошы Ұлысы дәуірінің ескерткіштері // Қазақстан археологиясы. 2022. №3(17).",
    },
    {
        "slug": "kobylandy", "type": "mausoleum", "region": "aktobe",
        "district": "Қобда ауданы, Жиренқопа ауылы",
        "lat": 50.0, "lon": 56.2, "periods": "khanate",
        "dating": "Батыр XV ғ. өмір сүрген (деректер бойынша); кешен 2007 ж. салынған", "featured": 1,
        "name_kk": "Қобыланды батыр мемориалдық кешені", "name_ru": "Мемориальный комплекс Кобланды батыра",
        "name_en": "Kobylandy Batyr Memorial Complex",
        "desc_kk": "Кешен Ақтөбе облысы Қобда ауданындағы Жиренқопа ауылында, аңыз бен халық жадында Қобыланды батырдың жерленген орны "
                   "саналатын жерде 2007 жылы ашылды. Авторы — сәулетші Бек Ибраев. Кесененің биіктігі шамамен 17,5 м, пішіні батырдың "
                   "дулығасы мен қалқанын еске салады. Жанында аңыз бойынша батыр қылышын қайраған «қайрақтас» сақталған.",
        "desc_ru": "Комплекс открыт в 2007 г. в селе Жиренкопа Хобдинского района на месте, почитаемом как могила Кобланды батыра. "
                   "Автор — архитектор Бек Ибраев; высота мавзолея около 17,5 м, форма напоминает шлем и щит батыра.",
        "desc_en": "Opened in 2007 in Zhirenkopa village (Khobda district) at the site revered as Kobylandy Batyr's grave. "
                   "Designed by architect Bek Ibraev; about 17.5 m tall, shaped like a warrior's helmet and shield.",
        "significance_kk": "Қобыланды — қазақ эпосының бас кейіпкері әрі тарихи тұлға ретінде қарастырылатын батыр; деректер бойынша "
                           "XV ғасырда Ноғай Ордасы кезеңінің оқиғаларына қатысқан. Кешен — эпостық мұра мен заманауи сәулетті байланыстыратын "
                           "мәдени-туристік орын.",
        "significance_ru": "Кобланды — герой казахского эпоса и, по историческим данным, участник событий периода Ногайской Орды (XV в.).",
        "significance_en": "Kobylandy is the hero of a Kazakh epic and, according to historical sources, took part in 15th-century Nogai Horde events.",
        "sources": "Kazakhstan.travel: Memorial complex of Kobylandy Batyr — https://kazakhstan.travel/tourist-spot/en/395/memorial-complex-of-kobylandy-batyr\n"
                   "Казинформ: Историческую реконструкцию провели на мемориальном комплексе Кобланды батыра — https://www.inform.kz/ru/istoricheskuyu-rekonstrukciyu-proveli-na-memorial-nom-komplekse-koblandy-batyra_a3935791",
    },
    {
        "slug": "khan_molasy", "type": "necropolis", "region": "aktobe",
        "district": "Әйтеке би ауданы, Өлкейек өзенінің аңғары",
        "lat": 49.4, "lon": 62.0, "periods": "khanate",
        "dating": "XVIII ғ. ортасынан; мемориал 2015 ж.", "featured": 0,
        "name_kk": "Хан моласы", "name_ru": "Хан моласы (некрополь)", "name_en": "Khan Molasy Necropolis",
        "desc_kk": "Хан моласы — Ақтөбе облысы Әйтеке би ауданында, Өлкейек өзенінің аңғарында, Қабырға өзенімен құйылысынан батысқа қарай "
                   "шамамен 4 км жерде орналасқан қорым. Ол 1748 жылы Орта жүз сұлтаны Барақпен қақтығыста қаза тапқан Кіші жүз ханы "
                   "Әбілқайырдың жерленуімен байланысты қалыптасқан. 2015 жылы, Қазақ хандығының 550 жылдығы аясында мұнда мемориалдық кешен тұрғызылды.",
        "desc_ru": "Некрополь в Айтекебийском районе Актюбинской области, в долине реки Улкейек. Сформировался вокруг могилы хана Младшего жуза "
                   "Абулхаира, погибшего в 1748 г.; в 2015 г. здесь возведён мемориальный комплекс.",
        "desc_en": "A necropolis in Aiteke Bi district, Aktobe Region, in the Olkeyek river valley. It formed around the grave of Abulkhair, "
                   "khan of the Junior Zhuz, killed in 1748; a memorial complex was built in 2015.",
        "significance_kk": "Әбілқайыр хан — жоңғар шапқыншылығына қарсы күресте біріккен қазақ жасағын басқарған қолбасшылардың бірі. "
                           "Қорымдағы зерттеулер 1990 жылдардың соңынан жүргізіліп келеді; орын қасиетті зиярат нысаны ретінде құрметтеледі.",
        "significance_ru": "Абулхаир — один из предводителей объединённого казахского войска в борьбе с джунгарами; место почитается как сакральное.",
        "significance_en": "Abulkhair was one of the leaders of the united Kazakh forces against the Dzungars; the site is revered as sacred.",
        "sources": "archaeology.kz: Khan molasy, the memorial complex — https://archaeology.kz/en/heritages/han-molasy-qorymy-memoriadyq-kesheni\n"
                   "Тәжекеев Ә.Ә. және т.б. Әбілқайыр ханның Сыр бойындағы ордасы және Адам ата кешені // Қазақстан археологиясы. 2023. №1(19).\n"
                   "Казинформ: Мемориальный комплекс Абулхаир хана — https://www.inform.kz/ru/v-aktyubinskoy-oblasti-otkrylsya-memorial-nyy-kompleks-abulhair-hana-foto_a2824890",
    },
    {
        "slug": "eset_batyr", "type": "mausoleum", "region": "aktobe",
        "district": "Алға ауданы, Бестамақ ауылының шығысында",
        "lat": 49.9, "lon": 57.3, "periods": "khanate",
        "dating": "Батыр: 1667–1749 жж.", "featured": 0,
        "name_kk": "Есет батыр кесенесі", "name_ru": "Мавзолей Есет батыра", "name_en": "Eset Batyr Mausoleum",
        "desc_kk": "Есет батыр Көкіұлы (1667–1749) кесенесі Ақтөбе облысы Алға ауданындағы Бестамақ ауылынан шығысқа қарай шамамен 2 км жерде "
                   "орналасқан мемориалдық кешеннің басты зиярат орны. Кешенде ерте көшпелілер дәуірінен бастап қазақтардың кейінгі "
                   "жерлеу орындарына дейінгі ескерткіштер бар.",
        "desc_ru": "Мавзолей Есет батыра Кокиулы (1667–1749) — главное место поклонения мемориального комплекса в 2 км к востоку от "
                   "села Бестамак Алгинского района Актюбинской области.",
        "desc_en": "The mausoleum of Eset Batyr Kokiuly (1667–1749) is the main shrine of a memorial complex about 2 km east of "
                   "Bestamak village, Alga district, Aktobe Region.",
        "significance_kk": "Есет Көкіұлы — Кіші жүз жасағын басқарған батыр, Әбілқайыр ханның серіктесі; Батыс Қазақстан даласын "
                           "қалмақ шапқыншылықтарынан қорғауға қатысқан. Ескерту: оны XIX ғасырдағы Есет Көтібарұлымен шатастырмау керек.",
        "significance_ru": "Есет Кокиулы — батыр Младшего жуза, сподвижник хана Абулхаира. Не путать с Есетом Котибарулы (XIX в.).",
        "significance_en": "Eset Kokiuly was a Junior Zhuz batyr and companion of Abulkhair Khan. Not to be confused with Eset Kotibaruly (19th c.).",
        "sources": "archaeology.kz: Eset Batyr Kokiuly, the memorial complex — https://archaeology.kz/en/heritages/eset-batyr-kokiuly-memorialdyq-kesheni\n"
                   "e-history.kz: The mausoleum of Yesset Batyr (PDF).",
    },
    {
        "slug": "otrar", "type": "city", "region": "turkistan",
        "district": "Отырар ауданы, Арыс пен Сырдария құйылысы маңы",
        "lat": 42.85, "lon": 68.3, "periods": "hun,medieval",
        "dating": "Отырар алқабында б.з. алғашқы ғасырларынан; қала XVIII ғ. дейін", "featured": 1,
        "name_kk": "Отырар қалашығы", "name_ru": "Городище Отрар", "name_en": "Otrar Ancient Town",
        "desc_kk": "Отырар — Ұлы Жібек жолындағы ірі ортағасырлық қала, Отырар алқабының орталығы. 1219–1220 жылдары қала Шыңғыс хан "
                   "әскеріне қарсы ұзақ қорғаныс жасап, кейін қиратылды («Отырар апаты»). Кейін қайта қалпына келді; 1405 жылы Әмір Темір "
                   "Отырарда қайтыс болды. Қалашықта ондаған жыл бойы кешенді археологиялық зерттеулер жүргізілген.",
        "desc_ru": "Отрар — крупный средневековый город на Великом шёлковом пути. В 1219–1220 гг. долго оборонялся от войск Чингисхана; "
                   "в 1405 г. здесь умер Амир Тимур. Городище многие десятилетия изучается археологами.",
        "desc_en": "Otrar was a major medieval Silk Road city. In 1219–1220 it resisted Genghis Khan's army in a long siege; "
                   "Timur died here in 1405. The site has been excavated for decades.",
        "significance_kk": "Ұлы ойшыл әл-Фарабидің туған өлкесі (Фараб/Отырар аймағы) ретінде белгілі. Отырар — Қазақстанның "
                           "қалалық өркениеті мен сауда-мәдени байланыстарының символы.",
        "significance_ru": "Отрарская округа (Фараб) известна как родина мыслителя аль-Фараби; символ городской цивилизации Казахстана.",
        "significance_en": "The Otrar (Farab) area is known as the homeland of the thinker al-Farabi; a symbol of Kazakhstan's urban civilisation.",
        "sources": "Акишев К.А., Байпаков К.М., Ерзакович Л.Б. Древний Отрар. – Алма-Ата: Наука, 1972.\n"
                   "Қазақстанның киелі орындарының географиясы / ред. Б.Ә. Байтанаев. – Алматы, 2017.",
    },
    {
        "slug": "saraishyk", "type": "city", "region": "atyrau",
        "district": "Махамбет ауданы, Жайық өзенінің оң жағасы",
        "lat": 47.5, "lon": 51.7, "periods": "medieval,khanate",
        "dating": "XIII–XVI ғғ.", "featured": 0,
        "name_kk": "Сарайшық қалашығы", "name_ru": "Городище Сарайчик", "name_en": "Saraishyk Ancient Town",
        "desc_kk": "Сарайшық — Жайық өзенінің жағасындағы Алтын Орда дәуірінің сауда-қолөнер қаласы. Кейін Ноғай Ордасының "
                   "орталығы болды. XVI ғасырдың соңында қала қиратылды. Өзен арнасының жылжуынан қалашықтың бір бөлігі шайылып кеткен; "
                   "1999 жылы мұнда «Сарайшық» мемориалдық кешені салынды.",
        "desc_ru": "Сарайчик — торгово-ремесленный город эпохи Золотой Орды на р. Жайык (Урал), позже центр Ногайской Орды; разрушен в конце XVI в. "
                   "Часть городища размыта рекой; в 1999 г. открыт мемориальный комплекс.",
        "desc_en": "Saraishyk was a Golden Horde trading and craft town on the Zhaiyk (Ural) river, later a centre of the Nogai Horde; "
                   "destroyed in the late 16th c. Part of the site has been eroded by the river; a memorial was opened in 1999.",
        "significance_kk": "Жазба деректер мен дәстүр бойынша мұнда Алтын Орда мен кейінгі кезеңнің бірнеше билеушісі жерленген "
                           "(дәстүрде Қасым хан да аталады). Еуразиялық сауда жолдарындағы маңызды бекет.",
        "significance_ru": "По источникам и преданию, здесь погребены несколько правителей (в традиции упоминается и хан Касым).",
        "significance_en": "According to sources and tradition, several rulers were buried here (tradition also names Kasym Khan).",
        "sources": "Қазақстанның киелі орындарының географиясы / ред. Б.Ә. Байтанаев. – Алматы: Ә.Х. Марғұлан атындағы Археология институты, 2017.",
    },
    {
        "slug": "botai", "type": "settlement", "region": "nko",
        "district": "Айыртау ауданы, Иман-Бурлук өзенінің бойы",
        "lat": 53.3, "lon": 67.6, "periods": "stone",
        "dating": "Энеолит, б.з.д. IV мың жылдық (шамамен б.з.д. 3700–3100 жж.)", "featured": 1,
        "name_kk": "Ботай қонысы", "name_ru": "Поселение Ботай", "name_en": "Botai Settlement",
        "desc_kk": "Ботай — энеолит дәуірінің ірі қонысы, Ботай мәдениетінің атауын берген ескерткіш. Қазбаларды 1980 жылдан бастап "
                   "В.Ф. Зайберт жүргізген. Қоныстан ондаған шұңқыр-үйлердің орны және жүз мыңдаған жануар сүйектері табылды, "
                   "олардың басым бөлігі жылқы сүйектері.",
        "desc_ru": "Ботай — крупное энеолитическое поселение, давшее имя ботайской культуре; раскопки В.Ф. Зайберта с 1980 г. "
                   "Найдены остатки жилищ-полуземлянок и огромное количество костей, преимущественно лошадиных.",
        "desc_en": "Botai is a large Eneolithic settlement that gave its name to the Botai culture; excavated by V. Zaibert from 1980. "
                   "Remains of pit-houses and huge numbers of animal bones, mostly horse, were found.",
        "significance_kk": "2009 жылғы зерттеу (Outram және т.б., Science) ыдыстардағы бие сүтінің іздері мен тістердегі ауыздық іздерін "
                           "жылқыны ерте пайдаланудың дәлелі ретінде ұсынды. 2018 жылғы генетикалық зерттеу Ботай жылқылары қазіргі "
                           "үйге үйретілген жылқылардың емес, Пржевальский жылқыларының аталары екенін көрсетті — пікірталас жалғасуда.",
        "significance_ru": "Исследование 2009 г. (Science) указало на раннее использование лошади; генетика 2018 г. связала ботайских лошадей "
                           "с лошадью Пржевальского — дискуссия продолжается.",
        "significance_en": "A 2009 study (Science) argued for early horse harnessing and milking; 2018 genetics linked Botai horses to "
                           "Przewalski's horses rather than modern domestic horses — the debate continues.",
        "sources": "Outram A.K. et al. The Earliest Horse Harnessing and Milking // Science. 2009. Vol. 323. P. 1332–1335.\n"
                   "Gaunitz C. et al. Ancient genomes revisit the ancestry of domestic and Przewalski's horses // Science. 2018. Vol. 360. P. 111–114.\n"
                   "Зайберт В.Ф. Энеолит Урало-Иртышского междуречья. – Петропавловск, 1993.",
    },
    {
        "slug": "berel", "type": "kurgan", "region": "eko",
        "district": "Катонқарағай ауданы, Бұқтырма өзенінің аңғары",
        "lat": 49.4, "lon": 86.4, "periods": "saka",
        "dating": "б.з.д. IV–III ғғ. (пазырық мәдениеті)", "featured": 1,
        "name_kk": "Берел қорғандары", "name_ru": "Берельские курганы", "name_en": "Berel Kurgans",
        "desc_kk": "Берел — Алтайдағы ерте көшпелілердің патшалық қорғандар тобы, пазырық мәдениетіне жатады. 1998 жылдан бастап "
                   "З. Самашев басқарған қазақ-француз экспедициясы зерттеді. Мәңгі тоң жағдайында сақталған 11-қорғаннан "
                   "әбзелдері мен бас киім-маскалары бар жылқылар және ағаш, киіз, былғарыдан жасалған бұйымдар табылды.",
        "desc_ru": "Берель — группа царских курганов пазырыкской культуры на Алтае. С 1998 г. исследована казахско-французской "
                   "экспедицией под руководством З. Самашева; в кургане №11 в условиях мерзлоты сохранились кони в сбруе и органика.",
        "desc_en": "Berel is a group of royal kurgans of the Pazyryk culture in Altai, studied from 1998 by a Kazakh-French expedition "
                   "led by Z. Samashev; kurgan 11 preserved horses with harness and organic materials in permafrost.",
        "significance_kk": "Мәңгі тоңның арқасында органикалық материалдар сақталған сирек ескерткіш: ерте көшпелілердің киімі, "
                           "ер-тұрманы, өнері мен жерлеу ғұрпын зерттеуге бірегей мүмкіндік береді.",
        "significance_ru": "Редкий памятник с сохранившейся органикой — уникальный источник по костюму, снаряжению и искусству ранних кочевников.",
        "significance_en": "A rare site with preserved organics — a unique source on early nomads' clothing, gear and art.",
        "sources": "Самашев З. Берел. – Алматы: Таймас, 2011.\n"
                   "Қазақстанның киелі орындарының географиясы / ред. Б.Ә. Байтанаев. – Алматы, 2017.",
    },
    {
        "slug": "tamgaly", "type": "petroglyph", "region": "almaty",
        "district": "Жамбыл ауданы, Таңбалы шатқалы",
        "lat": 43.8, "lon": 75.5, "periods": "bronze",
        "dating": "б.з.д. II мың жылдықтың екінші жартысынан XX ғ. басына дейін", "featured": 1,
        "name_kk": "Таңбалы петроглифтері", "name_ru": "Петроглифы Тамгалы", "name_en": "Tamgaly Petroglyphs",
        "desc_kk": "Таңбалы — Шу-Іле тауларындағы археологиялық ландшафт, шамамен 5000-ға жуық петроглиф шоғырланған. Ең ерте "
                   "суреттер қола дәуіріне жатады; кейінгі бейнелер темір дәуірінен бастап XX ғасыр басына дейін салынған. "
                   "Әсіресе «күн басты» бейнелер кеңінен танымал. 2004 жылы ЮНЕСКО-ның Бүкіләлемдік мұра тізіміне енгізілді.",
        "desc_ru": "Тамгалы — археологический ландшафт в горах Чу-Илийского хребта с около 5000 петроглифов от бронзового века до начала XX в.; "
                   "известны «солнцеголовые» изображения. Объект Всемирного наследия ЮНЕСКО с 2004 г.",
        "desc_en": "Tamgaly is an archaeological landscape in the Chu-Ili mountains with some 5,000 petroglyphs from the Bronze Age to the early 20th c., "
                   "famous for its 'sun-headed' figures. UNESCO World Heritage Site since 2004.",
        "significance_kk": "Қазақстанда ЮНЕСКО тізіміне енген алғашқы нысандардың бірі; ежелгі адамдардың діни нанымдары мен "
                           "шаруашылығын зерттеудің маңызды көзі.",
        "significance_ru": "Один из первых объектов ЮНЕСКО в Казахстане; важнейший источник по верованиям и хозяйству древних людей.",
        "significance_en": "One of Kazakhstan's first UNESCO sites; a key source on ancient beliefs and economy.",
        "sources": "UNESCO World Heritage Centre: Petroglyphs within the Archaeological Landscape of Tanbaly — https://whc.unesco.org/en/list/1145",
    },
    {
        "slug": "yasawi", "type": "mausoleum", "region": "turkistan",
        "district": "Түркістан қаласы",
        "lat": 43.29, "lon": 68.27, "periods": "medieval,khanate",
        "dating": "1389–1405 жж. (аяқталмаған)", "featured": 1,
        "name_kk": "Қожа Ахмет Ясауи кесенесі", "name_ru": "Мавзолей Ходжи Ахмеда Ясави", "name_en": "Mausoleum of Khoja Ahmed Yasawi",
        "desc_kk": "Кесене XII ғасырда өмір сүрген сопы ақын Қожа Ахмет Ясауидің жерленген орнында Әмір Темірдің бұйрығымен 1389 жылдан "
                   "бастап салынды. 1405 жылы Темір қайтыс болғаннан кейін құрылыс толық аяқталмай қалды. Ғимаратта Орталық Азиядағы "
                   "ең ірі күмбездердің бірі бар; 2003 жылы ЮНЕСКО-ның Бүкіләлемдік мұра тізіміне енді.",
        "desc_ru": "Мавзолей построен по приказу Амира Тимура с 1389 г. над могилой суфийского поэта XII в. Ходжи Ахмеда Ясави; "
                   "после смерти Тимура в 1405 г. остался незавершённым. Объект ЮНЕСКО с 2003 г.",
        "desc_en": "Built on Timur's orders from 1389 over the grave of the 12th-century Sufi poet Khoja Ahmed Yasawi; left unfinished "
                   "after Timur's death in 1405. UNESCO World Heritage Site since 2003.",
        "significance_kk": "Темір дәуірі сәулетінің озық үлгісі, кейінгі Орталық Азия сәулетіне ықпал еткен. Мұнда Қазақ хандығының "
                           "бірқатар хандары мен белгілі тұлғалары жерленген; рухани зиярат орталығы.",
        "significance_ru": "Выдающийся образец тимуридской архитектуры; здесь похоронены многие казахские ханы и деятели.",
        "significance_en": "An outstanding example of Timurid architecture; many Kazakh khans and notable figures are buried here.",
        "sources": "UNESCO World Heritage Centre: Mausoleum of Khoja Ahmed Yasawi — https://whc.unesco.org/en/list/1103",
    },
    {
        "slug": "issyk", "type": "kurgan", "region": "almaty",
        "district": "Еңбекшіқазақ ауданы, Есік қаласы маңы",
        "lat": 43.35, "lon": 77.45, "periods": "saka",
        "dating": "б.з.д. V–IV ғғ. (зерттеушілер бағалауы әртүрлі)", "featured": 1,
        "name_kk": "Есік қорғаны", "name_ru": "Курган Иссык", "name_en": "Issyk Kurgan",
        "desc_kk": "Есік қорғанын 1969–1970 жылдары К.А. Ақышев басқарған экспедиция қазды. Тоналмаған бүйірлік қабірден "
                   "алтын әшекейлермен безендірілген киім киген жерленген адам — «Алтын адам» табылды; олжада мыңдаған алтын бұйым бар. "
                   "Бірге табылған күміс тостағандағы қысқа жазу ғылымда әлі толық оқылмаған.",
        "desc_ru": "Курган раскопан в 1969–1970 гг. экспедицией К.А. Акишева. В неразграбленной боковой могиле найден «Золотой человек» "
                   "в одежде с тысячами золотых украшений; надпись на серебряной чаше до сих пор не дешифрована окончательно.",
        "desc_en": "Excavated in 1969–1970 by K. Akishev's expedition. An unlooted side grave held the 'Golden Man' in a costume with thousands "
                   "of gold ornaments; the inscription on a silver cup is still not fully deciphered.",
        "significance_kk": "«Алтын адам» тәуелсіз Қазақстанның рәміздерінің біріне айналды. Ескерткіш сақтардың аң стиліндегі өнері "
                           "мен әлеуметтік құрылымын зерттеуде ерекше маңызды.",
        "significance_ru": "«Золотой человек» стал одним из символов независимого Казахстана; ключевой памятник сакского искусства.",
        "significance_en": "The 'Golden Man' became a symbol of independent Kazakhstan; a key monument of Saka art.",
        "sources": "Акишев К.А. Курган Иссык: Искусство саков Казахстана. – М.: Искусство, 1978.",
    },
    {
        "slug": "bozok", "type": "city", "region": "astana",
        "district": "Астана қаласының батыс шеті, Бозойық (Бузукты) көлінің жағасы",
        "lat": 51.1, "lon": 71.3, "periods": "turk,medieval",
        "dating": "VII (VIII) – XVI ғғ.", "featured": 0,
        "name_kk": "Бозоқ қалашығы", "name_ru": "Городище Бозок", "name_en": "Bozok Ancient Town",
        "desc_kk": "Бозоқ — Астананың батыс шетінде, Есіл өзенінің сол жағалауындағы батпақты жайылмада орналасқан қалашық. "
                   "Ғалымдар оны VII (VIII) – XVI ғасырлармен мерзімдейді. Ескерткішті 1998–1999 жылдардан бастап К.А. Ақышев, кейін "
                   "М.Қ. Хабдулина зерттеді. Ең ежелгі бөлігі — қорғанмен және ормен қоршалған үш шаршы алаң.",
        "desc_ru": "Бозок — городище на западной окраине Астаны, в пойме левого берега Ишима; датируется VII (VIII) – XVI вв. "
                   "Исследования начал К.А. Акишев, продолжила М.К. Хабдулина. Древнейшая часть — три квадратные площадки с валами и рвами.",
        "desc_en": "Bozok is a site on the western edge of Astana in the Ishim floodplain, dated to the 7th (8th) – 16th centuries. "
                   "Research began under K. Akishev and continued under M. Khabdulina; its oldest part is three square enclosures with ramparts and ditches.",
        "significance_kk": "Сарыарқа даласындағы бірегей ортағасырлық ескерткіш; Алтын Орда кезеңінде (XIII–XIV ғғ.) ғұрыптық орталық "
                           "және ақсүйектер жерленетін орын болған. Қазіргі астананың тарихи тамырын көрсетеді.",
        "significance_ru": "Уникальный памятник степной Сарыарки; в эпоху Золотой Орды — культовый центр и место погребения знати.",
        "significance_en": "A unique monument of the Saryarka steppe; a cult centre and elite burial site in the Golden Horde period.",
        "sources": "Свиридов А.Н., Тлеугабулов Д.Т. Городище Бозок — уникальный памятник степной Сарыарки // МАИАСП. 2023. №15. С. 542–554.\n"
                   "Хабдулина М.К. // Turkic Studies Journal. 2022. №2. С. 116–129.",
    },
    {
        "slug": "sauran", "type": "city", "region": "turkistan",
        "district": "Түркістан қаласынан солтүстік-батысқа қарай",
        "lat": 43.5, "lon": 67.9, "periods": "medieval,khanate",
        "dating": "X – XVIII ғғ. (гүлденуі XIV–XVI ғғ.)", "featured": 0,
        "name_kk": "Сауран қалашығы", "name_ru": "Городище Сауран", "name_en": "Sauran Ancient Town",
        "desc_kk": "Сауран — Сырдарияның орта ағысындағы ортағасырлық бекініс-қала, X ғасырдан бастап жазба деректерде аталады. "
                   "Қаланың биік қорған қабырғалары жақсы сақталған. Сауран XIV–XVI ғасырларда Ақ Орда мен Қазақ хандығы "
                   "тарихында маңызды рөл атқарды; маңында кәріз (жерасты су құбыры) жүйесінің іздері бар.",
        "desc_ru": "Сауран — средневековый укреплённый город на средней Сырдарье, упоминаемый с X в.; хорошо сохранились стены. "
                   "В XIV–XVI вв. играл важную роль в истории Ак Орды и Казахского ханства; рядом следы кяризов.",
        "desc_en": "Sauran is a medieval fortified town on the middle Syr Darya, mentioned from the 10th c.; its walls are well preserved. "
                   "In the 14th–16th c. it was important for the White Horde and the Kazakh Khanate; traces of karez irrigation survive nearby.",
        "significance_kk": "Отырықшы қала мен көшпелі дала өзара байланысының жарқын мысалы; Ұлы Жібек жолының Сыр бойындағы бекеті.",
        "significance_ru": "Яркий пример взаимодействия оседлого города и кочевой степи; станция Шёлкового пути на Сырдарье.",
        "sources": "Қазақстанның киелі орындарының географиясы / ред. Б.Ә. Байтанаев. – Алматы, 2017.",
        "significance_en": "A vivid example of interaction between settled towns and the nomadic steppe; a Silk Road station on the Syr Darya.",
    },
    {
        "slug": "aisha_bibi", "type": "mausoleum", "region": "zhambyl",
        "district": "Жамбыл ауданы, Айша бибі ауылы (Тараздан батысқа қарай)",
        "lat": 42.85, "lon": 71.1, "periods": "medieval",
        "dating": "XI–XII ғғ. (Қарахандар кезеңі)", "featured": 1,
        "name_kk": "Айша бибі кесенесі", "name_ru": "Мавзолей Айша-биби", "name_en": "Aisha Bibi Mausoleum",
        "desc_kk": "Айша бибі кесенесі — Қарахандар дәуірінің (XI–XII ғғ.) сәулет ескерткіші. Ғимараттың қасбеті ондаған түрлі "
                   "ою-өрнекті терракота қаптама кірпішпен безендірілген, онда куфи жазуының үзінділері бар. Аңыз бойынша кесене "
                   "Қарахан әмірінің сүйіктісі Айша бибіге арналған.",
        "desc_ru": "Мавзолей Айша-биби — памятник караханидской эпохи (XI–XII вв.), облицованный резной терракотой с десятками "
                   "видов орнамента и куфическими надписями. По преданию, посвящён возлюбленной Карахана.",
        "desc_en": "The Aisha Bibi mausoleum is a Karakhanid-era monument (11th–12th c.) faced with carved terracotta in dozens of ornament "
                   "patterns and Kufic inscriptions. Legend links it to the beloved of the Karakhan ruler.",
        "significance_kk": "Ортағасырлық терракота өнерінің бірегей үлгісі; кесенедегі өрнектер қазақ қолөнері мен заманауи дизайнда жиі "
                           "шабыт көзі болады.",
        "significance_ru": "Уникальный образец средневековой терракоты; орнаменты вдохновляют современный дизайн.",
        "significance_en": "A unique example of medieval terracotta art; its ornaments inspire contemporary design.",
        "sources": "Қазақстанның киелі орындарының географиясы / ред. Б.Ә. Байтанаев. – Алматы, 2017.\n"
                   "Тё М. Сакральный Казахстан. Святыни Древнего Тараза. – Тараз.",
    },
    {
        "slug": "akyrtas", "type": "palace", "region": "zhambyl",
        "district": "Байзақ ауданы, Тараздан шығысқа қарай ~40–45 км",
        "lat": 43.0, "lon": 71.9, "periods": "turk",
        "dating": "VIII–IX ғғ. (талқылануда)", "featured": 1,
        "name_kk": "Ақыртас кешені", "name_ru": "Комплекс Акыртас", "name_en": "Akyrtas Complex",
        "desc_kk": "Ақыртас — Талас алқабындағы ірі қызыл тас блоктардан салынған, аяқталмаған монументалды кешен. Ғалымдар оны "
                   "VIII–IX ғасырлармен мерзімдейді, бірақ құрылыстың мақсаты әлі талқылануда: араб әміріне арналған сарай, буддалық "
                   "немесе несториан монастыры, қарлұқ билеушілерінің резиденциясы деген болжамдар бар.",
        "desc_ru": "Акыртас — незавершённый монументальный комплекс из крупных каменных блоков в Таласской долине, датируемый VIII–IX вв. "
                   "Назначение спорно: дворец, буддийский или несторианский монастырь, резиденция карлукских правителей.",
        "desc_en": "Akyrtas is an unfinished monumental complex of large stone blocks in the Talas valley, dated to the 8th–9th c. "
                   "Its purpose is debated: a palace, a Buddhist or Nestorian monastery, or a Karluk residence.",
        "significance_kk": "2014 жылы ЮНЕСКО-ның «Жібек жолы: Чанъань – Тянь-Шань дәліздерінің бағыттар желісі» сериялық нысанының "
                           "құрамында Бүкіләлемдік мұра тізіміне енді.",
        "significance_ru": "С 2014 г. входит в серийный объект ЮНЕСКО «Шёлковый путь: сеть маршрутов коридора Чанъань – Тянь-Шань».",
        "significance_en": "Since 2014 part of the UNESCO serial site 'Silk Roads: the Routes Network of Chang'an–Tianshan Corridor'.",
        "sources": "UNESCO World Heritage Centre: Silk Roads: the Routes Network of Chang'an-Tianshan Corridor — https://whc.unesco.org/en/list/1442\n"
                   "Архитектурно-археологический комплекс Акыртас // Қазақстан археологиясы. 2018. №1–2.",
    },
]

# ---------------------------------------------------------------------------
# Виртуалды музей жәдігерлері — барлығы ЖАЛПЫЛАНҒАН 3D РЕКОНСТРУКЦИЯ
# ---------------------------------------------------------------------------
ARTIFACTS = [
    {"slug": "vessel", "kind": "vase", "period": "medieval", "category": "ceramics", "site": "otrar",
     "name_kk": "Ортағасырлық қыш құмыра", "name_ru": "Средневековый керамический кувшин", "name_en": "Medieval ceramic jug",
     "material_kk": "Күйдірілген саз", "material_ru": "Обожжённая глина", "material_en": "Fired clay",
     "desc_kk": "Отырар, Сауран сияқты ортағасырлық қалаларда қыш ыдыстар ең көп табылатын олжалардың бірі. Бұл — нақты бір жәдігердің көшірмесі емес, жалпыланған демонстрациялық модель.",
     "desc_ru": "Керамика — одна из самых массовых находок в средневековых городах. Это обобщённая демонстрационная модель, а не копия конкретной находки.",
     "desc_en": "Pottery is among the most common finds in medieval towns. This is a generalised demo model, not a copy of a specific find."},
    {"slug": "torque", "kind": "gold", "period": "saka", "category": "gold", "site": "issyk",
     "name_kk": "Сақ алтын әшекейі (алқа)", "name_ru": "Сакское золотое украшение (гривна)", "name_en": "Saka gold ornament (torque)",
     "material_kk": "Алтын", "material_ru": "Золото", "material_en": "Gold",
     "desc_kk": "Есік қорғанындағы «Алтын адам» киімі мыңдаған алтын бұйыммен безендірілген. Модель сақ әшекейлерінің жалпы пішінін көрсететін реконструкция.",
     "desc_ru": "Костюм «Золотого человека» украшен тысячами золотых изделий. Модель — обобщённая реконструкция сакского украшения.",
     "desc_en": "The 'Golden Man' costume bore thousands of gold items. This model is a generalised reconstruction of a Saka ornament."},
    {"slug": "coin", "kind": "coin", "period": "medieval", "category": "coins", "site": "otrar",
     "name_kk": "Ортағасырлық мыс тиын", "name_ru": "Средневековая медная монета", "name_en": "Medieval copper coin",
     "material_kk": "Мыс", "material_ru": "Медь", "material_en": "Copper",
     "desc_kk": "Оңтүстік Қазақстанның ортағасырлық қалаларында өз ақша сарайлары болған. Модельдегі жазу — шартты безендіру, нақты монета мәтіні емес.",
     "desc_ru": "В средневековых городах юга Казахстана работали монетные дворы. Надпись на модели условная.",
     "desc_en": "Medieval towns in southern Kazakhstan had their own mints. The inscription on the model is decorative."},
    {"slug": "petroglyph", "kind": "stone", "period": "bronze", "category": "petroglyphs", "site": "tamgaly",
     "name_kk": "Тасқа қашалған бейне", "name_ru": "Изображение, выбитое на камне", "name_en": "Rock-carved image",
     "material_kk": "Тас (құмтас)", "material_ru": "Камень (песчаник)", "material_en": "Stone (sandstone)",
     "desc_kk": "Таңбалыдағы «күн басты» бейнелерден шабыт алған шартты кескін. Түпнұсқа петроглифтің көшірмесі емес.",
     "desc_ru": "Условное изображение по мотивам «солнцеголовых» фигур Тамгалы, не копия оригинала.",
     "desc_en": "A stylised image inspired by Tamgaly's 'sun-headed' figures, not a copy of an original."},
    {"slug": "cauldron", "kind": "cauldron", "period": "saka", "category": "household", "site": "issyk",
     "name_kk": "Сақ қола қазаны", "name_ru": "Сакский бронзовый котёл", "name_en": "Saka bronze cauldron",
     "material_kk": "Қола", "material_ru": "Бронза", "material_en": "Bronze",
     "desc_kk": "Жетісуда сақ дәуірінің конус тәрізді аяқты қола қазандары табылған. Модель — тұрмыстық/ғұрыптық бұйымның жалпыланған реконструкциясы.",
     "desc_ru": "В Жетысу найдены сакские бронзовые котлы на конической подставке. Модель — обобщённая реконструкция.",
     "desc_en": "Saka bronze cauldrons on conical stands are known from Zhetisu. The model is a generalised reconstruction."},
    {"slug": "balbal", "kind": "stele", "period": "turk", "category": "stone", "site": "akyrtas",
     "name_kk": "Түркі балбал тасы", "name_ru": "Тюркское каменное изваяние (балбал)", "name_en": "Turkic stone statue (balbal)",
     "material_kk": "Тас", "material_ru": "Камень", "material_en": "Stone",
     "desc_kk": "Түркі дәуірінде ескерткіш қоршаулар жанына тас мүсіндер қойылған. Модель шартты, нақты мүсіннің көшірмесі емес.",
     "desc_ru": "В тюркскую эпоху у поминальных оградок ставили каменные изваяния. Модель условная.",
     "desc_en": "Stone statues were placed by memorial enclosures in the Turkic era. The model is stylised."},
    {"slug": "tool", "kind": "tool", "period": "stone", "category": "household", "site": "botai",
     "name_kk": "Тас құрал (жебе ұшы)", "name_ru": "Каменное орудие (наконечник)", "name_en": "Stone tool (point)",
     "material_kk": "Шақпақ тас / кремний", "material_ru": "Кремень", "material_en": "Flint",
     "desc_kk": "Ботай қонысынан тас құралдар көп табылған. Модель — жалпы пішінді көрсететін демонстрация.",
     "desc_ru": "На Ботае найдено много каменных орудий. Модель демонстрационная.",
     "desc_en": "Many stone tools were found at Botai. The model is a demonstration."},
    {"slug": "mausoleum_model", "kind": "mausoleum", "period": "medieval", "category": "architecture", "site": "yasawi",
     "name_kk": "Кесененің схемалық 3D моделі", "name_ru": "Схематическая 3D-модель мавзолея", "name_en": "Schematic 3D mausoleum model",
     "material_kk": "Күйдірілген кірпіш, глазурь (түпнұсқада)", "material_ru": "Жжёный кирпич, глазурь (в оригинале)", "material_en": "Fired brick, glaze (original)",
     "desc_kk": "Портал-күмбезді кесене құрылымын түсіндіруге арналған жеңілдетілген модель. Пропорциялары дәл емес.",
     "desc_ru": "Упрощённая модель портально-купольного мавзолея; пропорции не точны.",
     "desc_en": "A simplified model of a portal-domed mausoleum; proportions are not exact."},
]

# ---------------------------------------------------------------------------
# Туристік маршруттар
# ---------------------------------------------------------------------------
ROUTES = [
    {"slug": "aktobe", "sites": "abat_baitak,kobylandy,eset_batyr,khan_molasy",
     "name_kk": "Ақтөбенің тарихи мұралары", "name_ru": "Историческое наследие Актобе", "name_en": "Historical heritage of Aktobe",
     "desc_kk": "Ақтөбе облысындағы ортағасырлық кесенеден Қазақ хандығы дәуірінің батырлары мен хандарының зиярат орындарына дейін.",
     "desc_ru": "От средневекового мавзолея до мест памяти батыров и ханов Казахского ханства в Актюбинской области.",
     "desc_en": "From a medieval mausoleum to memorials of Kazakh Khanate batyrs and khans in Aktobe Region."},
    {"slug": "silk", "sites": "akyrtas,aisha_bibi,otrar,yasawi,sauran",
     "name_kk": "Ұлы Жібек жолы", "name_ru": "Великий Шёлковый путь", "name_en": "The Great Silk Road",
     "desc_kk": "Талас алқабынан Сыр бойына дейін керуен жолдарындағы қалалар мен кесенелер.",
     "desc_ru": "Города и мавзолеи на караванных путях от Таласской долины до Сырдарьи.",
     "desc_en": "Towns and mausoleums along caravan routes from the Talas valley to the Syr Darya."},
    {"slug": "saka", "sites": "botai,tamgaly,issyk,berel",
     "name_kk": "Сақтар өркениеті және оның бастаулары", "name_ru": "Цивилизация саков и её истоки", "name_en": "Saka civilisation and its roots",
     "desc_kk": "Ботайдың жылқышыларынан Таңбалы суреттеріне, одан сақтардың патшалық қорғандарына дейін.",
     "desc_ru": "От ботайских коневодов к петроглифам Тамгалы и царским курганам саков.",
     "desc_en": "From Botai horse herders to Tamgaly rock art and Saka royal kurgans."},
    {"slug": "turk", "sites": "akyrtas,bozok,otrar,aisha_bibi",
     "name_kk": "Түркі әлемі", "name_ru": "Тюркский мир", "name_en": "The Turkic world",
     "desc_kk": "Түркі және қарахан дәуірлерінің ескерткіштері: Ақыртастан Бозоққа дейін.",
     "desc_ru": "Памятники тюркской и караханидской эпох: от Акыртаса до Бозока.",
     "desc_en": "Monuments of the Turkic and Karakhanid eras: from Akyrtas to Bozok."},
    {"slug": "khanate", "sites": "sauran,yasawi,saraishyk,kobylandy,eset_batyr,khan_molasy",
     "name_kk": "Қазақ хандығының мұралары", "name_ru": "Наследие Казахского ханства", "name_en": "Heritage of the Kazakh Khanate",
     "desc_kk": "Қазақ хандығы тарихымен байланысты қалалар, кесенелер мен мемориалдар.",
     "desc_ru": "Города, мавзолеи и мемориалы, связанные с историей Казахского ханства.",
     "desc_en": "Towns, mausoleums and memorials linked to the history of the Kazakh Khanate."},
]

# ---------------------------------------------------------------------------
# Хронологиялық оқиғалар (уақыт машинасы және «Уақыт саяхатшысы» ойыны)
# year < 0 — б.з.д.; кейбір даталар шамамен (approx=1)
# ---------------------------------------------------------------------------
EVENTS = [
    (-3500, 1, "stone", "Ботай мәдениеті: жылқыны ерте пайдаланудың іздері", "Ботайская культура: следы раннего использования лошади", "Botai culture: traces of early horse use"),
    (-1400, 1, "bronze", "Таңбалыдағы ең ерте петроглифтер (қола дәуірі)", "Древнейшие петроглифы Тамгалы (бронзовый век)", "Earliest Tamgaly petroglyphs (Bronze Age)"),
    (-450, 1, "saka", "Есік қорғанындағы «Алтын адам» жерленуі", "Погребение «Золотого человека» в кургане Иссык", "Burial of the 'Golden Man' at Issyk"),
    (-300, 1, "saka", "Берел патшалық қорғандары (пазырық мәдениеті)", "Берельские царские курганы (пазырыкская культура)", "Berel royal kurgans (Pazyryk culture)"),
    (552, 0, "turk", "Түрік қағанатының құрылуы", "Образование Тюркского каганата", "Founding of the Turkic Khaganate"),
    (751, 0, "turk", "Талас шайқасы", "Таласская битва", "Battle of Talas"),
    (1100, 1, "medieval", "Айша бибі кесенесінің салынуы (XI–XII ғғ.)", "Строительство мавзолея Айша-биби (XI–XII вв.)", "Construction of Aisha Bibi mausoleum (11th–12th c.)"),
    (1219, 0, "medieval", "Отырардың Шыңғыс хан әскеріне қарсы қорғанысы", "Оборона Отрара от войск Чингисхана", "Defence of Otrar against Genghis Khan"),
    (1389, 0, "medieval", "Ясауи кесенесінің құрылысы басталды", "Начало строительства мавзолея Ясави", "Construction of Yasawi mausoleum begins"),
    (1465, 0, "khanate", "Қазақ хандығының құрылуы (дәстүрлі дата)", "Образование Казахского ханства (традиционная дата)", "Founding of the Kazakh Khanate (traditional date)"),
    (1748, 0, "khanate", "Әбілқайыр ханның қаза табуы", "Гибель хана Абулхаира", "Death of Abulkhair Khan"),
    (1969, 0, "saka", "Есік қорғанынан «Алтын адамның» табылуы", "Находка «Золотого человека» в кургане Иссык", "Discovery of the 'Golden Man' at Issyk"),
    (2003, 0, "medieval", "Ясауи кесенесі ЮНЕСКО тізіміне енді", "Мавзолей Ясави включён в список ЮНЕСКО", "Yasawi mausoleum inscribed by UNESCO"),
    (2004, 0, "bronze", "Таңбалы ЮНЕСКО тізіміне енді", "Тамгалы включены в список ЮНЕСКО", "Tamgaly inscribed by UNESCO"),
    (2007, 0, "khanate", "Қобыланды батыр мемориалдық кешенінің ашылуы", "Открытие мемориала Кобланды батыра", "Opening of Kobylandy Batyr memorial"),
    (2014, 0, "turk", "Ақыртас «Жібек жолы» сериялық нысаны құрамында ЮНЕСКО тізіміне енді", "Акыртас в составе объекта ЮНЕСКО «Шёлковый путь»", "Akyrtas inscribed within UNESCO 'Silk Roads'"),
    (2015, 0, "khanate", "Хан моласында мемориалдық кешен тұрғызылды", "Мемориальный комплекс на Хан моласы", "Memorial complex built at Khan Molasy"),
]

# ---------------------------------------------------------------------------
# Археологиялық терминдер сөздігі
# ---------------------------------------------------------------------------
GLOSSARY = [
    ("артефакт", "артефакт", "artifact",
     "Адам қолымен жасалған немесе өңделген, археологиялық зерттеу кезінде табылған зат.",
     "Предмет, созданный или обработанный человеком, найденный при археологических исследованиях.",
     "An object made or modified by people and recovered through archaeological work."),
    ("қорған", "курган", "kurgan",
     "Қабірдің үстіне үйілген топырақ немесе тас үйінді. Ерте көшпелілердің кең тараған жерлеу құрылысы.",
     "Земляная или каменная насыпь над погребением; распространённое сооружение ранних кочевников.",
     "An earth or stone mound over a burial, typical of early nomads."),
    ("қалашық", "городище", "ancient town site",
     "Ежелгі немесе ортағасырлық қаланың (бекіністің) қалдықтары сақталған орын.",
     "Остатки древнего или средневекового города (укрепления).",
     "The remains of an ancient or medieval town or fortress."),
    ("петроглиф", "петроглиф", "petroglyph",
     "Жартасқа қашалған, ойылған немесе сызылған сурет.",
     "Изображение, выбитое, вырезанное или процарапанное на скале.",
     "An image pecked, carved or scratched into rock."),
    ("стратиграфия", "стратиграфия", "stratigraphy",
     "Мәдени қабаттардың орналасу ретін зерттеу; төменгі қабат, әдетте, ертерек қалыптасқан.",
     "Изучение последовательности культурных слоёв; нижний слой, как правило, древнее.",
     "The study of layer sequences; lower layers are usually older."),
    ("мәдени қабат", "культурный слой", "cultural layer",
     "Адам қызметінің іздері (күл, сынықтар, құрылыс қалдықтары) жиналған топырақ қабаты.",
     "Слой почвы с остатками деятельности человека.",
     "A soil layer containing traces of human activity."),
    ("радиокөміртекті талдау", "радиоуглеродный анализ", "radiocarbon dating",
     "Органикалық заттағы көміртек-14 изотопының ыдырауына негізделген жас анықтау әдісі.",
     "Метод датирования по распаду изотопа углерода-14 в органике.",
     "Dating method based on the decay of carbon-14 in organic material."),
    ("кесене", "мавзолей", "mausoleum",
     "Қабір үстіне салынған монументалды ғимарат.",
     "Монументальное сооружение над могилой.",
     "A monumental building over a grave."),
    ("энеолит", "энеолит", "Eneolithic",
     "Мыс-тас дәуірі: тас құралдармен қатар алғашқы мыс бұйымдар пайда болған кезең.",
     "Медно-каменный век: наряду с каменными орудиями появляются первые медные изделия.",
     "Copper-Stone Age: first copper items appear alongside stone tools."),
    ("аң стилі", "звериный стиль", "animal style",
     "Ерте көшпелілер өнеріндегі жануарларды стильдендіріп бейнелеу дәстүрі.",
     "Стилизованное изображение животных в искусстве ранних кочевников.",
     "Stylised depiction of animals in early nomadic art."),
    ("тамға", "тамга", "tamga",
     "Ру немесе отбасына тиесілікті білдіретін белгі; малға, тасқа, бұйымдарға салынған.",
     "Родовой знак собственности на скоте, камнях, предметах.",
     "A clan or family mark of ownership on livestock, stones or objects."),
    ("шахристан", "шахристан", "shahristan",
     "Ортағасырлық қаланың қамалмен қоршалған негізгі бөлігі.",
     "Укреплённая основная часть средневекового города.",
     "The fortified core of a medieval town."),
    ("рабад", "рабад", "rabad",
     "Шахристаннан тыс орналасқан қала маңы, қолөнершілер мен саудагерлер мекені.",
     "Пригород за пределами шахристана — район ремесленников и торговцев.",
     "The suburb outside the shahristan, home to craftsmen and traders."),
    ("балбал", "балбал", "balbal",
     "Түркі дәуіріндегі ескерткіш құрылыстар жанына қойылған тас мүсін немесе тас.",
     "Каменное изваяние или камень у тюркских поминальных сооружений.",
     "A stone statue or stone set by Turkic memorial structures."),
]

# ---------------------------------------------------------------------------
# Қолмен жазылған викторина сұрақтары (3 тілде).
# Қосымша сұрақтар нысандар базасынан автоматты түрде құрылады.
# Формат: level, answer_index, {lang: (сұрақ, [нұсқалар], түсіндірме)}
# ---------------------------------------------------------------------------
QUESTIONS = [
    (1, 0, {
        "kk": ("Есік қорғанынан табылған әйгілі олжа қалай аталады?", ["Алтын адам", "Күміс жылқы", "Қола патша", "Тас батыр"], "1969–1970 жж. К.А. Ақышев экспедициясы «Алтын адамды» тапты."),
        "ru": ("Как называется знаменитая находка из кургана Иссык?", ["Золотой человек", "Серебряный конь", "Бронзовый царь", "Каменный воин"], "В 1969–1970 гг. экспедиция К.А. Акишева нашла «Золотого человека»."),
        "en": ("What is the famous find from the Issyk kurgan called?", ["The Golden Man", "The Silver Horse", "The Bronze King", "The Stone Warrior"], "K. Akishev's expedition found the 'Golden Man' in 1969–1970.")}),
    (1, 1, {
        "kk": ("Қожа Ахмет Ясауи кесенесін салуды кім бұйырды?", ["Шыңғыс хан", "Әмір Темір", "Абылай хан", "Тәуке хан"], "Құрылыс 1389 жылы Әмір Темірдің бұйрығымен басталды."),
        "ru": ("Кто приказал построить мавзолей Ходжи Ахмеда Ясави?", ["Чингисхан", "Амир Тимур", "Абылай хан", "Тауке хан"], "Строительство начато в 1389 г. по приказу Амира Тимура."),
        "en": ("Who ordered the construction of the Yasawi mausoleum?", ["Genghis Khan", "Timur", "Ablai Khan", "Tauke Khan"], "Construction began in 1389 on Timur's orders.")}),
    (2, 2, {
        "kk": ("Ботай қонысы ғылымда немен ерекше белгілі?", ["Алтын бұйымдармен", "Руникалық жазумен", "Жылқыны ерте пайдалану іздерімен", "Тас кесенелермен"], "Ботайда жылқы сүйектері басым және жылқыны ерте пайдалану дәлелдері талқыланады."),
        "ru": ("Чем особенно известно поселение Ботай?", ["Золотыми изделиями", "Рунической письменностью", "Следами раннего использования лошади", "Каменными мавзолеями"], "На Ботае преобладают кости лошади; обсуждаются свидетельства раннего коневодства."),
        "en": ("What is the Botai settlement especially known for?", ["Gold items", "Runic script", "Evidence of early horse use", "Stone mausoleums"], "Horse bones dominate at Botai; early horse use is debated.")}),
    (2, 3, {
        "kk": ("Таңбалы петроглифтері ЮНЕСКО тізіміне қай жылы енді?", ["1998", "2001", "2014", "2004"], "Таңбалы 2004 жылы Бүкіләлемдік мұра тізіміне енгізілді."),
        "ru": ("В каком году петроглифы Тамгалы включены в список ЮНЕСКО?", ["1998", "2001", "2014", "2004"], "Тамгалы включены в список в 2004 г."),
        "en": ("When was Tamgaly inscribed on the UNESCO list?", ["1998", "2001", "2014", "2004"], "Tamgaly was inscribed in 2004.")}),
    (2, 0, {
        "kk": ("Әбілқайыр хан қай жылы қаза тапты?", ["1748", "1465", "1731", "1822"], "Әбілқайыр хан 1748 жылы Барақ сұлтанмен қақтығыста қаза тапты."),
        "ru": ("В каком году погиб хан Абулхаир?", ["1748", "1465", "1731", "1822"], "Абулхаир погиб в 1748 г. в столкновении с султаном Бараком."),
        "en": ("In what year was Abulkhair Khan killed?", ["1748", "1465", "1731", "1822"], "Abulkhair was killed in 1748 in a clash with Sultan Barak.")}),
    (1, 1, {
        "kk": ("Отырар өңірінде туған ұлы ойшыл кім?", ["Ибн Сина", "Әл-Фараби", "Ұлықбек", "Махмұд Қашқари"], "Әл-Фараби Фараб (Отырар) өлкесінде туған деп саналады."),
        "ru": ("Какой великий мыслитель родом из Отрарской округи?", ["Ибн Сина", "Аль-Фараби", "Улугбек", "Махмуд Кашгари"], "Аль-Фараби считается уроженцем Фараба (Отрара)."),
        "en": ("Which great thinker came from the Otrar area?", ["Ibn Sina", "Al-Farabi", "Ulugh Beg", "Mahmud al-Kashgari"], "Al-Farabi is considered a native of Farab (Otrar).")}),
    (2, 2, {
        "kk": ("Сарайшық қалашығы қай өзеннің жағасында орналасқан?", ["Сырдария", "Ертіс", "Жайық", "Іле"], "Сарайшық Жайық (Орал) өзенінің жағасында орналасқан."),
        "ru": ("На берегу какой реки находится Сарайчик?", ["Сырдарья", "Иртыш", "Жайык (Урал)", "Или"], "Сарайчик стоит на реке Жайык (Урал)."),
        "en": ("On which river does Saraishyk stand?", ["Syr Darya", "Irtysh", "Zhaiyk (Ural)", "Ili"], "Saraishyk lies on the Zhaiyk (Ural) river.")}),
    (3, 1, {
        "kk": ("Берел қорғандары қай археологиялық мәдениетке жатады?", ["Андронов", "Пазырық", "Ботай", "Беғазы-Дәндібай"], "Берел — Алтайдағы пазырық мәдениетінің ескерткіші."),
        "ru": ("К какой культуре относятся Берельские курганы?", ["Андроновской", "Пазырыкской", "Ботайской", "Бегазы-Дандыбаевской"], "Берель — памятник пазырыкской культуры."),
        "en": ("Which culture do the Berel kurgans belong to?", ["Andronovo", "Pazyryk", "Botai", "Begazy-Dandybai"], "Berel belongs to the Pazyryk culture.")}),
    (3, 0, {
        "kk": ("Есік қорғанын қазған экспедицияны кім басқарды?", ["Кемал Ақышев", "Әлкей Марғұлан", "Зейнолла Самашев", "Виктор Зайберт"], "Экспедиция жетекшісі — К.А. Ақышев."),
        "ru": ("Кто руководил раскопками кургана Иссык?", ["Кемаль Акишев", "Алькей Маргулан", "Зайнолла Самашев", "Виктор Зайберт"], "Руководитель — К.А. Акишев."),
        "en": ("Who led the Issyk kurgan excavation?", ["Kemal Akishev", "Alkey Margulan", "Zainolla Samashev", "Viktor Zaibert"], "It was led by K. Akishev.")}),
    (1, 3, {
        "kk": ("Бозоқ қалашығы қай қаланың маңында орналасқан?", ["Алматы", "Тараз", "Шымкент", "Астана"], "Бозоқ Астананың батыс шетінде орналасқан."),
        "ru": ("Около какого города находится Бозок?", ["Алматы", "Тараз", "Шымкент", "Астана"], "Бозок — на западной окраине Астаны."),
        "en": ("Near which city is Bozok located?", ["Almaty", "Taraz", "Shymkent", "Astana"], "Bozok lies on the western edge of Astana.")}),
    (2, 1, {
        "kk": ("Айша бибі кесенесі немен әйгілі?", ["Көк глазурьлі күмбезімен", "Ою-өрнекті терракота қаптамасымен", "Ағаш бағаналарымен", "Мәрмәр мүсіндерімен"], "Кесене ондаған түрлі өрнекті терракота кірпішпен қапталған."),
        "ru": ("Чем знаменит мавзолей Айша-биби?", ["Голубым куполом", "Резной терракотовой облицовкой", "Деревянными колоннами", "Мраморными статуями"], "Мавзолей облицован резной терракотой."),
        "en": ("What is the Aisha Bibi mausoleum famous for?", ["A blue glazed dome", "Carved terracotta facing", "Wooden columns", "Marble statues"], "It is faced with carved terracotta.")}),
    (3, 2, {
        "kk": ("Ақыртас кешені туралы қай тұжырым дұрыс?", ["Оның мақсаты толық анықталған", "Ол XIX ғ. салынған", "Оның мақсаты ғалымдар арасында талқылануда", "Ол Атырау облысында"], "Ақыртастың мақсаты (сарай, монастырь т.б.) әлі талқылануда."),
        "ru": ("Какое утверждение об Акыртасе верно?", ["Назначение точно установлено", "Построен в XIX в.", "Назначение обсуждается учёными", "Находится в Атырауской области"], "Назначение Акыртаса до сих пор спорно."),
        "en": ("Which statement about Akyrtas is true?", ["Its purpose is settled", "It was built in the 19th c.", "Its purpose is debated", "It is in Atyrau Region"], "Akyrtas's purpose is still debated.")}),
]

# ---------------------------------------------------------------------------
# Зерттеу тесті (оқушыларды тестілеу — эксперимент үшін). Тек kk/ru/en.
# ---------------------------------------------------------------------------
EXPERIMENT_TEST = [
    {"kk": ("«Алтын адам» қай қорғаннан табылды?", ["Есік", "Берел", "Бозоқ", "Ботай"]),
     "ru": ("В каком кургане найден «Золотой человек»?", ["Иссык", "Берель", "Бозок", "Ботай"]),
     "en": ("Which kurgan yielded the 'Golden Man'?", ["Issyk", "Berel", "Bozok", "Botai"]), "a": 0},
    {"kk": ("Таңбалы қандай ескерткіш?", ["Қалашық", "Петроглифтер", "Кесене", "Қорған"]),
     "ru": ("Что такое Тамгалы?", ["Городище", "Петроглифы", "Мавзолей", "Курган"]),
     "en": ("What is Tamgaly?", ["Ancient town", "Petroglyphs", "Mausoleum", "Kurgan"]), "a": 1},
    {"kk": ("Ясауи кесенесінің құрылысы қай жылы басталды?", ["1219", "1465", "1389", "1748"]),
     "ru": ("В каком году начато строительство мавзолея Ясави?", ["1219", "1465", "1389", "1748"]),
     "en": ("When did construction of the Yasawi mausoleum start?", ["1219", "1465", "1389", "1748"]), "a": 2},
    {"kk": ("Абат-Байтақ кесенесі қай облыста?", ["Ақтөбе", "Түркістан", "Жамбыл", "Атырау"]),
     "ru": ("В какой области мавзолей Абат-Байтак?", ["Актюбинской", "Туркестанской", "Жамбылской", "Атырауской"]),
     "en": ("In which region is Abat-Baitak?", ["Aktobe", "Turkistan", "Zhambyl", "Atyrau"]), "a": 0},
    {"kk": ("Ботай мәдениеті қай кезеңге жатады?", ["Сақ", "Энеолит", "Түркі", "Қазақ хандығы"]),
     "ru": ("К какому периоду относится ботайская культура?", ["Сакский", "Энеолит", "Тюркский", "Казахское ханство"]),
     "en": ("Which period does the Botai culture belong to?", ["Saka", "Eneolithic", "Turkic", "Kazakh Khanate"]), "a": 1},
    {"kk": ("Отырар қай жылдары Шыңғыс хан әскеріне қарсы қорғанды?", ["1219–1220", "1389–1405", "751–752", "1580–1581"]),
     "ru": ("Когда Отрар оборонялся от войск Чингисхана?", ["1219–1220", "1389–1405", "751–752", "1580–1581"]),
     "en": ("When did Otrar resist Genghis Khan?", ["1219–1220", "1389–1405", "751–752", "1580–1581"]), "a": 0},
    {"kk": ("«Стратиграфия» нені зерттейді?", ["Монеталарды", "Мәдени қабаттардың ретін", "Жұлдыздарды", "Тілдерді"]),
     "ru": ("Что изучает стратиграфия?", ["Монеты", "Последовательность слоёв", "Звёзды", "Языки"]),
     "en": ("What does stratigraphy study?", ["Coins", "Sequence of layers", "Stars", "Languages"]), "a": 1},
    {"kk": ("Берел қорғандарындағы органикалық заттар неге сақталған?", ["Мәңгі тоңның арқасында", "Құмның арқасында", "Судың астында болғандықтан", "Музейде сақталғандықтан"]),
     "ru": ("Почему в Берельских курганах сохранилась органика?", ["Благодаря мерзлоте", "Благодаря песку", "Под водой", "В музее"]),
     "en": ("Why did organics survive in the Berel kurgans?", ["Permafrost", "Sand", "Under water", "In a museum"]), "a": 0},
]

# Бастапқы мәтін материалы (эксперименттің «мәтін» тобы үшін)
EXPERIMENT_TEXT_KK = (
    "Қазақстан аумағында тас дәуірінен бастап адамдар өмір сүрген. Энеолит дәуіріндегі Ботай қонысы (Солтүстік Қазақстан) "
    "жылқыны ерте пайдалану іздерімен белгілі. Қола дәуірінде Таңбалы шатқалында петроглифтер — жартасқа қашалған суреттер салынды. "
    "Сақ дәуірінен Есік қорғаны («Алтын адам», 1969–1970 жж. табылған) және Алтайдағы Берел қорғандары белгілі; Береледе мәңгі тоңның "
    "арқасында органикалық заттар сақталған. Орта ғасырларда Отырар қаласы 1219–1220 жж. Шыңғыс хан әскеріне қарсы қорғанды. "
    "Қожа Ахмет Ясауи кесенесінің құрылысы 1389 жылы басталды. Ақтөбе облысында Абат-Байтақ кесенесі (XIV–XV ғғ.) орналасқан. "
    "Археологтар мәдени қабаттардың ретін зерттейтін әдісті стратиграфия деп атайды."
)
