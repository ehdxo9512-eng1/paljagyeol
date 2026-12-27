# -*- coding: utf-8 -*-
"""도시 표(0~141) — 2026-12-27 overseas_server_v1 (해외 신년 v3.1 서버 호환 사본).

화면(`v31_ja.html` / `v31_en.html`)의 CITY 표 `b`(0~141, 142행)와 #nyC 선택지(111곳: 0~41 + 73~141)
그리고 클로드 `new_cities_69.json`(id 73~141: send/ja/tz/lon)을 그대로 옮긴 표다.
각 행: (id, name, en_label, ja_label, tz, lon)
  · name = 화면이 보내는 이름(data-c). 0~41 은 한국어 이름, 73~141 은 영어 send 이름.
  · 42~72 (한국 73곳 중 나머지 31곳)은 #nyC 에 없으므로 en/ja 이름은 한국어 이름 그대로.
  · tz·lon 은 화면 계산(chartOf)이 쓰는 값과 같다.
"""
import re
import unicodedata

CITY_TABLE = [
    (0, "서울", "Seoul", "ソウル", "Asia/Seoul", 126.98),
    (1, "인천", "Incheon", "仁川", "Asia/Seoul", 126.7),
    (2, "대전", "Daejeon", "大田", "Asia/Seoul", 127.38),
    (3, "광주", "Gwangju", "光州", "Asia/Seoul", 126.85),
    (4, "대구", "Daegu", "大邱", "Asia/Seoul", 128.6),
    (5, "부산", "Busan", "釜山", "Asia/Seoul", 129.08),
    (6, "강릉", "Gangneung", "江陵", "Asia/Seoul", 128.9),
    (7, "제주", "Jeju", "済州", "Asia/Seoul", 126.53),
    (8, "도쿄", "Tokyo", "東京", "Asia/Tokyo", 139.69),
    (9, "베이징", "Beijing", "北京", "Asia/Shanghai", 116.4),
    (10, "상하이", "Shanghai", "上海", "Asia/Shanghai", 121.47),
    (11, "홍콩", "Hong Kong", "香港", "Asia/Hong_Kong", 114.17),
    (12, "타이베이", "Taipei", "台北", "Asia/Taipei", 121.56),
    (13, "하노이", "Hanoi", "ハノイ", "Asia/Bangkok", 105.85),
    (14, "호찌민", "Ho Chi Minh City", "ホーチミン", "Asia/Ho_Chi_Minh", 106.7),
    (15, "방콕", "Bangkok", "バンコク", "Asia/Bangkok", 100.5),
    (16, "마닐라", "Manila", "マニラ", "Asia/Manila", 120.98),
    (17, "싱가포르", "Singapore", "シンガポール", "Asia/Singapore", 103.82),
    (18, "자카르타", "Jakarta", "ジャカルタ", "Asia/Jakarta", 106.85),
    (19, "뭄바이", "Mumbai", "ムンバイ", "Asia/Kolkata", 72.88),
    (20, "델리", "Delhi", "デリー", "Asia/Kolkata", 77.21),
    (21, "두바이", "Dubai", "ドバイ", "Asia/Dubai", 55.27),
    (22, "모스크바", "Moscow", "モスクワ", "Europe/Moscow", 37.62),
    (23, "이스탄불", "Istanbul", "イスタンブール", "Europe/Istanbul", 28.98),
    (24, "베를린", "Berlin", "ベルリン", "Europe/Berlin", 13.4),
    (25, "파리", "Paris", "パリ", "Europe/Paris", 2.35),
    (26, "마드리드", "Madrid", "マドリード", "Europe/Madrid", -3.7),
    (27, "런던", "London", "ロンドン", "Europe/London", -0.13),
    (28, "라고스", "Lagos", "ラゴス", "Africa/Lagos", 3.38),
    (29, "요하네스버그", "Johannesburg", "ヨハネスブルグ", "Africa/Johannesburg", 28.05),
    (30, "상파울루", "Sao Paulo", "サンパウロ", "America/Sao_Paulo", -46.63),
    (31, "멕시코시티", "Mexico City", "メキシコシティ", "America/Mexico_City", -99.13),
    (32, "뉴욕", "New York", "ニューヨーク", "America/New_York", -74.0),
    (33, "토론토", "Toronto", "トロント", "America/Toronto", -79.38),
    (34, "시카고", "Chicago", "シカゴ", "America/Chicago", -87.63),
    (35, "댈러스", "Dallas", "ダラス", "America/Chicago", -96.8),
    (36, "덴버", "Denver", "デンバー", "America/Denver", -104.99),
    (37, "로스앤젤레스", "Los Angeles", "ロサンゼルス", "America/Los_Angeles", -118.24),
    (38, "밴쿠버", "Vancouver", "バンクーバー", "America/Vancouver", -123.12),
    (39, "호놀룰루", "Honolulu", "ホノルル", "Pacific/Honolulu", -157.86),
    (40, "시드니", "Sydney", "シドニー", "Australia/Sydney", 151.21),
    (41, "오클랜드", "Auckland", "オークランド", "Pacific/Auckland", 174.76),
    (42, "수원", "수원", "수원", "Asia/Seoul", 127.03),
    (43, "성남", "성남", "성남", "Asia/Seoul", 127.14),
    (44, "고양", "고양", "고양", "Asia/Seoul", 126.83),
    (45, "파주", "파주", "파주", "Asia/Seoul", 126.78),
    (46, "의정부", "의정부", "의정부", "Asia/Seoul", 127.05),
    (47, "남양주", "남양주", "남양주", "Asia/Seoul", 127.22),
    (48, "부천", "부천", "부천", "Asia/Seoul", 126.77),
    (49, "용인", "용인", "용인", "Asia/Seoul", 127.18),
    (50, "안산", "안산", "안산", "Asia/Seoul", 126.83),
    (51, "평택", "평택", "평택", "Asia/Seoul", 127.11),
    (52, "춘천", "춘천", "춘천", "Asia/Seoul", 127.73),
    (53, "원주", "원주", "원주", "Asia/Seoul", 127.92),
    (54, "속초", "속초", "속초", "Asia/Seoul", 128.59),
    (55, "청주", "청주", "청주", "Asia/Seoul", 127.49),
    (56, "충주", "충주", "충주", "Asia/Seoul", 127.93),
    (57, "천안", "천안", "천안", "Asia/Seoul", 127.15),
    (58, "서산", "서산", "서산", "Asia/Seoul", 126.45),
    (59, "세종", "세종", "세종", "Asia/Seoul", 127.29),
    (60, "전주", "전주", "전주", "Asia/Seoul", 127.15),
    (61, "군산", "군산", "군산", "Asia/Seoul", 126.74),
    (62, "목포", "목포", "목포", "Asia/Seoul", 126.39),
    (63, "여수", "여수", "여수", "Asia/Seoul", 127.66),
    (64, "순천", "순천", "순천", "Asia/Seoul", 127.49),
    (65, "구미", "구미", "구미", "Asia/Seoul", 128.34),
    (66, "안동", "안동", "안동", "Asia/Seoul", 128.73),
    (67, "포항", "포항", "포항", "Asia/Seoul", 129.36),
    (68, "경주", "경주", "경주", "Asia/Seoul", 129.22),
    (69, "울산", "울산", "울산", "Asia/Seoul", 129.31),
    (70, "창원", "창원", "창원", "Asia/Seoul", 128.68),
    (71, "진주", "진주", "진주", "Asia/Seoul", 128.11),
    (72, "거제", "거제", "거제", "Asia/Seoul", 128.62),
    (73, "Sapporo", "Sapporo", "札幌", "Asia/Tokyo", 141.35),
    (74, "Akita", "Akita", "秋田", "Asia/Tokyo", 140.1),
    (75, "Sendai", "Sendai", "仙台", "Asia/Tokyo", 140.87),
    (76, "Niigata", "Niigata", "新潟", "Asia/Tokyo", 139.02),
    (77, "Utsunomiya", "Utsunomiya", "宇都宮", "Asia/Tokyo", 139.88),
    (78, "Saitama", "Saitama", "さいたま", "Asia/Tokyo", 139.65),
    (79, "Chiba", "Chiba", "千葉", "Asia/Tokyo", 140.11),
    (80, "Yokohama", "Yokohama", "横浜", "Asia/Tokyo", 139.64),
    (81, "Nagano", "Nagano", "長野", "Asia/Tokyo", 138.18),
    (82, "Shizuoka", "Shizuoka", "静岡", "Asia/Tokyo", 138.38),
    (83, "Nagoya", "Nagoya", "名古屋", "Asia/Tokyo", 136.91),
    (84, "Kanazawa", "Kanazawa", "金沢", "Asia/Tokyo", 136.66),
    (85, "Kyoto", "Kyoto", "京都", "Asia/Tokyo", 135.77),
    (86, "Osaka", "Osaka", "大阪", "Asia/Tokyo", 135.5),
    (87, "Kobe", "Kobe", "神戸", "Asia/Tokyo", 135.2),
    (88, "Okayama", "Okayama", "岡山", "Asia/Tokyo", 133.93),
    (89, "Hiroshima", "Hiroshima", "広島", "Asia/Tokyo", 132.46),
    (90, "Matsue", "Matsue", "松江", "Asia/Tokyo", 133.05),
    (91, "Takamatsu", "Takamatsu", "高松", "Asia/Tokyo", 134.04),
    (92, "Matsuyama", "Matsuyama", "松山", "Asia/Tokyo", 132.77),
    (93, "Kochi", "Kochi", "高知", "Asia/Tokyo", 133.53),
    (94, "Fukuoka", "Fukuoka", "福岡", "Asia/Tokyo", 130.4),
    (95, "Nagasaki", "Nagasaki", "長崎", "Asia/Tokyo", 129.87),
    (96, "Kumamoto", "Kumamoto", "熊本", "Asia/Tokyo", 130.71),
    (97, "Oita", "Oita", "大分", "Asia/Tokyo", 131.61),
    (98, "Miyazaki", "Miyazaki", "宮崎", "Asia/Tokyo", 131.42),
    (99, "Kagoshima", "Kagoshima", "鹿児島", "Asia/Tokyo", 130.56),
    (100, "Naha", "Naha", "那覇", "Asia/Tokyo", 127.68),
    (101, "Boston", "Boston", "ボストン", "America/New_York", -71.06),
    (102, "Washington, D.C.", "Washington, D.C.", "ワシントンD.C.", "America/New_York", -77.04),
    (103, "Philadelphia", "Philadelphia", "フィラデルフィア", "America/New_York", -75.17),
    (104, "Atlanta", "Atlanta", "アトランタ", "America/New_York", -84.39),
    (105, "Miami", "Miami", "マイアミ", "America/New_York", -80.19),
    (106, "Detroit", "Detroit", "デトロイト", "America/Detroit", -83.05),
    (107, "Houston", "Houston", "ヒューストン", "America/Chicago", -95.37),
    (108, "Minneapolis", "Minneapolis", "ミネアポリス", "America/Chicago", -93.27),
    (109, "New Orleans", "New Orleans", "ニューオーリンズ", "America/Chicago", -90.07),
    (110, "Phoenix", "Phoenix", "フェニックス", "America/Phoenix", -112.07),
    (111, "Salt Lake City", "Salt Lake City", "ソルトレイクシティ", "America/Denver", -111.89),
    (112, "Seattle", "Seattle", "シアトル", "America/Los_Angeles", -122.33),
    (113, "San Francisco", "San Francisco", "サンフランシスコ", "America/Los_Angeles", -122.42),
    (114, "San Diego", "San Diego", "サンディエゴ", "America/Los_Angeles", -117.16),
    (115, "Las Vegas", "Las Vegas", "ラスベガス", "America/Los_Angeles", -115.14),
    (116, "Anchorage", "Anchorage", "アンカレッジ", "America/Anchorage", -149.9),
    (117, "Montreal", "Montreal", "モントリオール", "America/Toronto", -73.57),
    (118, "Calgary", "Calgary", "カルガリー", "America/Edmonton", -114.07),
    (119, "Winnipeg", "Winnipeg", "ウィニペグ", "America/Winnipeg", -97.14),
    (120, "Halifax", "Halifax", "ハリファックス", "America/Halifax", -63.57),
    (121, "Manchester", "Manchester", "マンチェスター", "Europe/London", -2.24),
    (122, "Edinburgh", "Edinburgh", "エディンバラ", "Europe/London", -3.19),
    (123, "Dublin", "Dublin", "ダブリン", "Europe/Dublin", -6.26),
    (124, "Amsterdam", "Amsterdam", "アムステルダム", "Europe/Amsterdam", 4.9),
    (125, "Rome", "Rome", "ローマ", "Europe/Rome", 12.5),
    (126, "Stockholm", "Stockholm", "ストックホルム", "Europe/Stockholm", 18.07),
    (127, "Athens", "Athens", "アテネ", "Europe/Athens", 23.73),
    (128, "Melbourne", "Melbourne", "メルボルン", "Australia/Melbourne", 144.96),
    (129, "Brisbane", "Brisbane", "ブリスベン", "Australia/Brisbane", 153.03),
    (130, "Adelaide", "Adelaide", "アデレード", "Australia/Adelaide", 138.6),
    (131, "Perth", "Perth", "パース", "Australia/Perth", 115.86),
    (132, "Kuala Lumpur", "Kuala Lumpur", "クアラルンプール", "Asia/Kuala_Lumpur", 101.69),
    (133, "Dhaka", "Dhaka", "ダッカ", "Asia/Dhaka", 90.41),
    (134, "Karachi", "Karachi", "カラチ", "Asia/Karachi", 67.01),
    (135, "Cairo", "Cairo", "カイロ", "Africa/Cairo", 31.24),
    (136, "Nairobi", "Nairobi", "ナイロビ", "Africa/Nairobi", 36.82),
    (137, "Cape Town", "Cape Town", "ケープタウン", "Africa/Johannesburg", 18.42),
    (138, "Buenos Aires", "Buenos Aires", "ブエノスアイレス", "America/Argentina/Buenos_Aires", -58.38),
    (139, "Santiago", "Santiago", "サンティアゴ", "America/Santiago", -70.67),
    (140, "Lima", "Lima", "リマ", "America/Lima", -77.04),
    (141, "Bogota", "Bogota", "ボゴタ", "America/Bogota", -74.07),
]

CITY_NAMES = [c[1] for c in CITY_TABLE]          # 142개 (id 순)
CITY_TZ = [c[4] for c in CITY_TABLE]
CITY_LON = [c[5] for c in CITY_TABLE]
CITY_BY_ID = {c[0]: c for c in CITY_TABLE}
CITY_BY_NAME = {c[1]: c for c in CITY_TABLE}
NYC_IDS = tuple(list(range(0, 42)) + list(range(73, 142)))   # 화면 #nyC 111곳

_PUNCT_RE = re.compile(r"[\s\-.,'’·・_/()（）]+")


def city_key(text):
    """도시 이름 비교용 키 — NFKC·소문자·공백과 구두점(쉼표·마침표 등) 제거.

    Washington, D.C. → washingtondc / Washington DC → washingtondc (같은 키).
    쉼표가 들어 있어도 쪼개지 않고 그대로 매칭한다."""
    s = unicodedata.normalize("NFKC", str(text or "")).lower()
    return _PUNCT_RE.sub("", s)


def _build_aliases():
    """화면 표시 이름(en·ja) + 한국어 통용 이름 → 정본 name (키는 city_key 값)."""
    alias = {}
    for c in CITY_TABLE:
        name, en, ja = c[1], c[2], c[3]
        for lab in (en, ja):
            if lab and lab != name:
                alias.setdefault(city_key(lab), name)
    for ko, canon in KO_ALIASES.items():
        alias.setdefault(city_key(ko), canon)
    return alias


KO_ALIASES = {
    "삿포로": "Sapporo",
    "아키타": "Akita",
    "센다이": "Sendai",
    "니가타": "Niigata",
    "우쓰노미야": "Utsunomiya",
    "사이타마": "Saitama",
    "지바": "Chiba",
    "요코하마": "Yokohama",
    "나가노": "Nagano",
    "시즈오카": "Shizuoka",
    "나고야": "Nagoya",
    "가나자와": "Kanazawa",
    "교토": "Kyoto",
    "오사카": "Osaka",
    "고베": "Kobe",
    "오카야마": "Okayama",
    "히로시마": "Hiroshima",
    "마쓰에": "Matsue",
    "다카마쓰": "Takamatsu",
    "마쓰야마": "Matsuyama",
    "고치": "Kochi",
    "후쿠오카": "Fukuoka",
    "나가사키": "Nagasaki",
    "구마모토": "Kumamoto",
    "오이타": "Oita",
    "미야자키": "Miyazaki",
    "가고시마": "Kagoshima",
    "나하": "Naha",
    "오키나와": "Naha",
    "보스턴": "Boston",
    "워싱턴": "Washington, D.C.",
    "워싱턴DC": "Washington, D.C.",
    "필라델피아": "Philadelphia",
    "애틀랜타": "Atlanta",
    "마이애미": "Miami",
    "디트로이트": "Detroit",
    "휴스턴": "Houston",
    "미니애폴리스": "Minneapolis",
    "뉴올리언스": "New Orleans",
    "피닉스": "Phoenix",
    "솔트레이크시티": "Salt Lake City",
    "시애틀": "Seattle",
    "샌프란시스코": "San Francisco",
    "샌디에이고": "San Diego",
    "라스베이거스": "Las Vegas",
    "앵커리지": "Anchorage",
    "몬트리올": "Montreal",
    "캘거리": "Calgary",
    "위니펙": "Winnipeg",
    "핼리팩스": "Halifax",
    "맨체스터": "Manchester",
    "에든버러": "Edinburgh",
    "더블린": "Dublin",
    "암스테르담": "Amsterdam",
    "로마": "Rome",
    "스톡홀름": "Stockholm",
    "아테네": "Athens",
    "멜버른": "Melbourne",
    "브리즈번": "Brisbane",
    "애들레이드": "Adelaide",
    "퍼스": "Perth",
    "쿠알라룸푸르": "Kuala Lumpur",
    "다카": "Dhaka",
    "카라치": "Karachi",
    "카이로": "Cairo",
    "나이로비": "Nairobi",
    "케이프타운": "Cape Town",
    "부에노스아이레스": "Buenos Aires",
    "산티아고": "Santiago",
    "리마": "Lima",
    "보고타": "Bogota",
}

CITY_ALIASES_BY_KEY = _build_aliases()

