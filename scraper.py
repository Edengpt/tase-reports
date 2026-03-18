import requests
from datetime import datetime, timedelta
from database import report_exists, insert_report, clear_old_reports

MAYA_API_URL = "https://mayaapi.tase.co.il/api/report/filter"

HEADERS = {
    "Content-Type": "application/json;charset=UTF-8",
    "Origin": "https://maya.tase.co.il",
    "Referer": "https://maya.tase.co.il/reports/companies",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "X-Maya-With": "allow",
}

# Search terms to query the Maya API with
SEARCH_TERMS = [
    "זכייה במכרז",
    "זכתה במכרז",
    "זכה במכרז",
    "חתימה על הסכם",
    "חתימת הסכם",
    "התקשרות בהסכם",
    "הסכם הספקה",
    "הסכם אספקה",
    "קבלת הזמנה",
    "קיבלה הזמנה",
    "קבלה הזמנה",
    "חתימה על חוזה",
    "חוזה הספקה",
    "לקוח חדש",
    "הזמנה מחייבת",
    "הזמנת רכש",
    "זכייה בפרויקט",
]

# Exclude reports whose title contains any of these phrases
EXCLUDE_PHRASES = [
    "ביטוח",
    "פוליס",
    "דירקטור",
    "מינוי",
    "אסיפה",
    "תגמול",
    "אופציות",
    "אופציה",
    "כהונ",
    "שכר",
    "גמול",
    "מענק",
    "תנאי העסק",
    "תנאי כהונ",
    "הנפקה פרטית",
    "הנפקת אג\"ח",
    "משיכה חלקית",
    "מו\"מ לא הבשיל",
    "לא התקבלו הודעות זכייה",
    "הצעות רכש",
    "הצעת רכש",
    "דוח כספי",
    "דוח תקופתי",
    "מדיניות תגמול",
    "נושאי משרה",
    "שיפוי",
    "פטור",
    "כתב הצבעה",
    "תוצאות אסיפ",
    "זימון אסיפ",
    "דירקטוריון",
    "פרישת מנכ",
    "ויתור על",
    "מזכר הבנות",
    "דיווח משלים",
    "הסכם ניהול",
    "הסכם פרישה",
    "שירותי ניהול",
]


def is_relevant(title):
    """Check if report title is relevant (not excluded)."""
    title_lower = title.strip()
    for phrase in EXCLUDE_PHRASES:
        if phrase in title_lower:
            return False
    return True


def fetch_reports_by_search(term, date_from, date_to, page=1):
    """Fetch reports from Maya API using search term."""
    payload = {
        "Page": page,
        "GroupData": [],
        "DateFrom": date_from.strftime("%Y-%m-%dT00:00:00.000Z"),
        "DateTo": date_to.strftime("%Y-%m-%dT23:59:59.000Z"),
        "IsBreakingAnnouncement": False,
        "IsForTaseMember": False,
        "IsSpecificFund": False,
        "Q": term,
        "QOpt": 1,
        "ViewPage": 2,
    }

    try:
        resp = requests.post(MAYA_API_URL, json=payload, headers=HEADERS, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"  Error fetching '{term}': {e}")
        return None


def process_reports(days_back=1):
    """Fetch and save matching reports from Maya API."""
    date_from = datetime.now() - timedelta(days=days_back)
    date_to = datetime.now()

    print(f"Fetching reports from {date_from.date()} to {date_to.date()}...")

    total_new = 0
    total_excluded = 0
    seen_ids = set()

    for term in SEARCH_TERMS:
        page = 1
        while True:
            data = fetch_reports_by_search(term, date_from, date_to, page)
            if not data:
                break

            reports = data.get("Reports", [])
            if not reports:
                break

            for report in reports:
                report_id = str(report.get("RptCode", ""))
                if not report_id or report_id in seen_ids:
                    continue
                seen_ids.add(report_id)

                if report_exists(report_id):
                    continue

                company_data = report.get("FormalCompanyData", {})
                company = company_data.get("CompanyName", "")
                title = report.get("Subject", "")

                # Filter out irrelevant reports
                if not is_relevant(title):
                    total_excluded += 1
                    continue

                publish_date = report.get("PubDate", "")
                report_url = f"https://maya.tase.co.il/reports/details/{report_id}"

                insert_report(
                    {
                        "id": report_id,
                        "company_name": company,
                        "title": title,
                        "publish_date": publish_date,
                        "url": report_url,
                        "matched_keywords": term,
                    }
                )
                total_new += 1
                print(f"  [NEW] {company}: {title}")

            total_pages = data.get("TotalPages", 0)
            if page >= total_pages or len(reports) < 30:
                break
            page += 1

    # Cleanup old reports
    clear_old_reports(days=30)

    print(f"Done. {total_new} new, {total_excluded} excluded.")
    return total_new


if __name__ == "__main__":
    from database import init_db

    init_db()
    process_reports(days_back=30)
