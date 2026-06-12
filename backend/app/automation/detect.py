def detect_ats(url: str) -> str:
    url_l = url.lower()
    if "linkedin.com" in url_l:
        return "linkedin"
    if "indeed.com" in url_l:
        return "indeed"
    if "greenhouse.io" in url_l:
        return "greenhouse"
    if "myworkdayjobs.com" in url_l or "workday" in url_l:
        return "workday"
    if "lever.co" in url_l:
        return "lever"
    return "generic"
