from pathlib import Path

p = Path(r"e:\Projects\Bank Auction\repo\frontend\public\index.html")
text = p.read_text(encoding="utf-8").replace("\r\n", "\n")

start_m = "  <!-- ======================================================================= -->\n  <!-- 3. ADMIN DASHBOARD MODAL (VIEW ALL USERS, DETAILS & USER PROPERTIES)    -->"
end_m = "  <script>\n    // =========================================================================\n    // USER AUTHENTICATION"
if start_m in text and end_m in text:
    s_i = text.index(start_m)
    e_i = text.index(end_m)
    text = text[:s_i] + text[e_i:]

text = text.replace(
    "if (catalogSec) catalogSec.classList.add('hidden');",
    "if (catalogSec) catalogSec.classList.add('hidden');\n      const admSec = document.getElementById('adminPortalScreenSection');\n      if (admSec) admSec.classList.add('hidden');",
    1
)

text = text.replace(
    'onclick="if(currentDetailProp) closePropertyDetail();"',
    'onclick="if(currentDetailProp) closePropertyDetail(); closeAdminScreen();"',
    1
)

p.write_text(text, encoding="utf-8")
print("Cleaned up duplicate modal and wired logo & PDP transitions!")
