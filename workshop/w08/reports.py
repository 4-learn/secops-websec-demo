# Workshop 08｜讀報告只檢查「有登入」，沒檢查「是不是你的」（只壞一個地方）
REPORTS = {1: {"owner": "acme", "cves": ["CVE-2026-118527"]}, 2: {"owner": "globex", "cves": ["CVE-2026-97229"]}}
def get_report(rid, who):
    r = REPORTS.get(rid)
    if r is None or who is None:
        return 404, "沒有這份報告"
    return 200, r
for who, rid in [("acme", 1), ("globex", 1), ("globex", 2)]:
    print(f"{who} 讀報告 {rid} →", get_report(rid, who))
