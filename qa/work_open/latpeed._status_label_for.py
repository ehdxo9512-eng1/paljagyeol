def _status_label_for(topic: str, raw):
    """설문의 '지금 상황/주수' 답을 topic_maker 상태 라벨로 (없으면 None → 첫 상태)."""
    if topic not in config.TOPICS or not raw:
        return None
    t = _s(raw)
    if not t:
        return None
    statuses = config.TOPICS[topic]["statuses"]
    for s in statuses:
        if _s(s) == t or _s(s).replace(" ", "") == t.replace(" ", ""):
            return s
    if topic == "baby":
        if re.search(r"시험관|인공수정|배아|이식", t):
            return "시험관이나 인공수정을 준비해요"
        if re.search(r"\d+\s*주|임신\s*중|임신\s*\d", t):
            return "지금 임신 중이에요"
        if re.search(r"자연|기다", t):
            return "자연스럽게 기다리고 있어요"
        if re.search(r"갖고\s*싶|계획", t):
            return "언젠가 아이를 갖고 싶어요"
    for s in statuses:
        if t and (t in s or s in t):
            return s
    return None
