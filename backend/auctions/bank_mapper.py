"""
Institutional Bank-to-Portal Mapper & E-Auction Resolution Service
Maps any Indian bank, housing finance institution, or DRT to its official
auction portal, primary authorized e-auction service provider, and recovery desk.
"""

BANK_PORTAL_REGISTRY = {
    "state bank of india": {
        "canonical_name": "State Bank of India",
        "official_portal": "https://sbi.co.in/web/eauctions",
        "portal_label": "SBI Mega E-Auctions Desk",
        "primary_provider": "Baanknet (PSB Alliance) / IBAPI MSTC",
        "provider_search_url": "https://baanknet.com/auction-list",
        "nodal_helpline": "1800-11-2211 / 1800-425-3800",
        "recovery_dept": "Stressed Assets Management Branch (SAMB)",
        "bidder_guide": "Requires SBI E-Auction registration on Baanknet or IBAPI portal with KYC verification."
    },
    "bank of baroda": {
        "canonical_name": "Bank of Baroda",
        "official_portal": "https://www.bankofbaroda.in/eauctions",
        "portal_label": "Bank of Baroda E-Auction Desk",
        "primary_provider": "Baanknet (PSB Alliance) / BidDeal (C1 India)",
        "provider_search_url": "https://www.bankeauctions.com",
        "nodal_helpline": "1800-5700",
        "recovery_dept": "Zonal Stressed Asset Recovery Branch (ZOSARB)",
        "bidder_guide": "Tenders managed through C1 India / Baanknet with EMD via NEFT/RTGS to branch designated account."
    },
    "canara bank": {
        "canonical_name": "Canara Bank",
        "official_portal": "https://canarabank.com/eauctions",
        "portal_label": "Canara Bank E-Auction Portal",
        "primary_provider": "Baanknet (PSB Alliance) / BidDeal (C1 India)",
        "provider_search_url": "https://baanknet.com/auction-list",
        "nodal_helpline": "1800-425-0018",
        "recovery_dept": "Asset Recovery Management Branch (ARM)",
        "bidder_guide": "EMD remittance strictly prior to 5:00 PM on submission deadline date to Canara Bank ARM branch."
    },
    "punjab national bank": {
        "canonical_name": "Punjab National Bank",
        "official_portal": "https://www.pnbindia.in/pnb-eauction.html",
        "portal_label": "PNB E-Auction Portal",
        "primary_provider": "Baanknet (PSB Alliance) / IBAPI MSTC",
        "provider_search_url": "https://baanknet.com/auction-list",
        "nodal_helpline": "1800-180-2222",
        "recovery_dept": "Stressed Asset Management Vertical (SAMVERT)",
        "bidder_guide": "Bid submission on Baanknet/IBAPI. Contact branch Authorized Officer for property physical inspection."
    },
    "union bank of india": {
        "canonical_name": "Union Bank of India",
        "official_portal": "https://www.unionbankofindia.co.in/english/auction.aspx",
        "portal_label": "Union Bank Mega E-Auction Portal",
        "primary_provider": "Baanknet (PSB Alliance) / Auction Tiger",
        "provider_search_url": "https://baanknet.com/auction-list",
        "nodal_helpline": "1800-22-2244",
        "recovery_dept": "Asset Recovery Branch (ARB)",
        "bidder_guide": "Official SARFAESI notices published on Union Bank portal and Auction Tiger platform."
    },
    "bank of india": {
        "canonical_name": "Bank of India",
        "official_portal": "https://www.bankofindia.co.in/e-auction",
        "portal_label": "Bank of India E-Auction Desk",
        "primary_provider": "Baanknet (PSB Alliance) / IBAPI",
        "provider_search_url": "https://baanknet.com/auction-list",
        "nodal_helpline": "1800-103-1906",
        "recovery_dept": "Asset Recovery Branch (ARB)",
        "bidder_guide": "Properties listed on Baanknet with verified property ground media and signed sale notices."
    },
    "indian bank": {
        "canonical_name": "Indian Bank",
        "official_portal": "https://www.indianbank.in/departments/recovery-department/",
        "portal_label": "Indian Bank Recovery Portal",
        "primary_provider": "Baanknet (PSB Alliance) / IBAPI",
        "provider_search_url": "https://baanknet.com/auction-list",
        "nodal_helpline": "1800-425-00-000",
        "recovery_dept": "Specialised Stressed Assets Recovery Branch (SAMB)",
        "bidder_guide": "Registration on IBAPI portal; upload KYC documents and deposit 10% EMD."
    },
    "central bank of india": {
        "canonical_name": "Central Bank of India",
        "official_portal": "https://www.centralbankofindia.co.in/en/eauction",
        "portal_label": "Central Bank E-Auction Portal",
        "primary_provider": "Baanknet (PSB Alliance) / IBAPI",
        "provider_search_url": "https://baanknet.com/auction-list",
        "nodal_helpline": "1800-22-1911",
        "recovery_dept": "Recovery Department",
        "bidder_guide": "Follow central e-auction procedures with digital token signature if required by tender."
    },
    "punjab & sind bank": {
        "canonical_name": "Punjab & Sind Bank",
        "official_portal": "https://punjabandsindbank.co.in/content/eauction",
        "portal_label": "PSB Official E-Auction Desk",
        "primary_provider": "Baanknet (PSB Alliance) / IBAPI",
        "provider_search_url": "https://baanknet.com/auction-list",
        "nodal_helpline": "1800-419-8300",
        "recovery_dept": "SAMVERT Hub",
        "bidder_guide": "Verify property schedule on official notice PDF before RTGS EMD deposit."
    },
    "uco bank": {
        "canonical_name": "UCO Bank",
        "official_portal": "https://www.ucobank.com/english/e-auction.aspx",
        "portal_label": "UCO Bank E-Auction Portal",
        "primary_provider": "Baanknet (PSB Alliance) / IBAPI",
        "provider_search_url": "https://baanknet.com/auction-list",
        "nodal_helpline": "1800-103-0123",
        "recovery_dept": "Recovery & Legal Department",
        "bidder_guide": "Bidding hosted via IBAPI / Baanknet with 15-day balance settlement timeline."
    },
    "icici bank": {
        "canonical_name": "ICICI Bank",
        "official_portal": "https://www.icicibank.com/notice-board/properties-for-auction",
        "portal_label": "ICICI Bank Auction Notice Board",
        "primary_provider": "Auction Tiger (Procure21) / BankeAuctions",
        "provider_search_url": "https://auctiontiger.net",
        "nodal_helpline": "1800-1080",
        "recovery_dept": "Retail Assets Special Operations (RASO)",
        "bidder_guide": "Private bank SARFAESI auctions; physical inspection available on designated Saturdays."
    },
    "hdfc bank": {
        "canonical_name": "HDFC Bank",
        "official_portal": "https://www.hdfc.com/properties-for-sale-under-sarfaesi",
        "portal_label": "HDFC SARFAESI Sale Portal",
        "primary_provider": "BidDeal (C1 India) / BankeAuctions",
        "provider_search_url": "https://www.bankeauctions.com",
        "nodal_helpline": "1800-266-4332",
        "recovery_dept": "Mortgage Recovery Desk",
        "bidder_guide": "Strict 10% EMD by DD or RTGS; balance 15% on confirmation date."
    },
    "axis bank": {
        "canonical_name": "Axis Bank",
        "official_portal": "https://www.axisbank.com/bank-smart/sarfaesi-auction",
        "portal_label": "Axis Bank SARFAESI Auction Desk",
        "primary_provider": "Auction Tiger / BankeAuctions (C1 India)",
        "provider_search_url": "https://auctiontiger.net",
        "nodal_helpline": "1800-419-5577",
        "recovery_dept": "Stressed Assets Recovery Cell",
        "bidder_guide": "Annexures II & III must be submitted physically or digitally with KYC."
    },
    "kotak mahindra bank": {
        "canonical_name": "Kotak Mahindra Bank",
        "official_portal": "https://www.kotak.com/en/reach-us/properties-for-auction.html",
        "portal_label": "Kotak Auction Desk",
        "primary_provider": "BankeAuctions (C1 India)",
        "provider_search_url": "https://www.bankeauctions.com",
        "nodal_helpline": "1860-266-2666",
        "recovery_dept": "Asset Reconstruction & Recovery Cell",
        "bidder_guide": "Online bidding facilitated on C1 India portal."
    },
    "tata capital": {
        "canonical_name": "Tata Capital Ltd.",
        "official_portal": "https://www.tatacapital.com/property-auctions.html",
        "portal_label": "Tata Capital Official Property Auctions",
        "primary_provider": "BidDeal (C1 India) / Auction Tiger",
        "provider_search_url": "https://www.bankeauctions.com",
        "nodal_helpline": "1860-267-6060",
        "recovery_dept": "Housing Finance & SME Recovery Unit",
        "bidder_guide": "Physical possession assets available with clear title certificates."
    },
    "repco home finance": {
        "canonical_name": "Repco Home Finance Limited",
        "official_portal": "https://www.repcohome.com/eauction",
        "portal_label": "Repco Home Finance E-Auction Notice",
        "primary_provider": "C1 India Pvt. Ltd. / BankeAuctions.com",
        "provider_search_url": "https://www.bankeauctions.com",
        "nodal_helpline": "1800-425-6070",
        "recovery_dept": "Recovery Department",
        "bidder_guide": "Tenders submitted via C1 India portal; branch AO coordinates physical site inspections."
    },
    "lic housing finance": {
        "canonical_name": "LIC Housing Finance Limited",
        "official_portal": "https://www.lichousing.com/properties-for-auction",
        "portal_label": "LIC HFL SARFAESI Auction Desk",
        "primary_provider": "Auction Tiger / C1 India (BankeAuctions)",
        "provider_search_url": "https://www.bankeauctions.com",
        "nodal_helpline": "022-22178600 / Regional Recovery Cell",
        "recovery_dept": "Cluster Recovery & Legal Vertical",
        "bidder_guide": "Submit KYC & 10% EMD Demand Draft/NEFT to LIC HFL Regional Office prior to tender closing."
    },
    "pnb housing": {
        "canonical_name": "PNB Housing Finance Limited",
        "official_portal": "https://www.pnbhousing.com/sarfaesi-auction-notices/",
        "portal_label": "PNB Housing SARFAESI Portal",
        "primary_provider": "BidDeal (C1 India) / Auction Tiger",
        "provider_search_url": "https://www.bankeauctions.com",
        "nodal_helpline": "1800-120-8800",
        "recovery_dept": "Retail Collections & SARFAESI Enforcement",
        "bidder_guide": "Physical & Symbolic housing assets auctioned under SARFAESI Rule 8(6)."
    },
    "arcil": {
        "canonical_name": "Asset Reconstruction Company (India) Ltd. (Arcil)",
        "official_portal": "https://www.arcil.co.in/properties-for-sale",
        "portal_label": "Arcil Trust Recovery Portal",
        "primary_provider": "BankeAuctions (C1 India) / Auction Tiger",
        "provider_search_url": "https://www.bankeauctions.com",
        "nodal_helpline": "022-66581300",
        "recovery_dept": "Retail & SME Resolution Group",
        "bidder_guide": "ARC resolution asset; verify assignment deed and statutory 13(4) possession notice."
    },
    "assets care": {
        "canonical_name": "Assets Care & Reconstruction Enterprise Ltd. (ACRE)",
        "official_portal": "https://www.acreindia.in/properties-for-sale/",
        "portal_label": "ACRE India SARFAESI Auctions",
        "primary_provider": "Auction Tiger / BankeAuctions (C1 India)",
        "provider_search_url": "https://auctiontiger.net",
        "nodal_helpline": "011-43115600",
        "recovery_dept": "Trust Asset Resolution Desk",
        "bidder_guide": "Assigned financial asset under Sec 5 of SARFAESI Act; 10% EMD required."
    },
    "india sme": {
        "canonical_name": "India SME Asset Reconstruction Company Ltd. (ISARC)",
        "official_portal": "https://isarc.in/tenders-auctions.php",
        "portal_label": "ISARC Official Auction Portal",
        "primary_provider": "C1 India / Auction Tiger",
        "provider_search_url": "https://www.bankeauctions.com",
        "nodal_helpline": "022-26539890",
        "recovery_dept": "MSME & Retail Recovery Division",
        "bidder_guide": "SIDBI-backed ARC; clear SARFAESI Sale Certificate issued upon 100% settlement."
    },
    "protium": {
        "canonical_name": "Protium Finance Limited",
        "official_portal": "https://protium.co.in/regulatory-disclosures/",
        "portal_label": "Protium SARFAESI Disclosures",
        "primary_provider": "Auction Tiger / C1 India",
        "provider_search_url": "https://auctiontiger.net",
        "nodal_helpline": "022-68870000",
        "recovery_dept": "Secured MSME Recovery Desk",
        "bidder_guide": "Commercial & MSME collateral recovery; inspect title documents with Authorised Officer."
    },
    "piramal": {
        "canonical_name": "Piramal Capital & Housing Finance Ltd.",
        "official_portal": "https://www.piramalfinance.com/e-auction",
        "portal_label": "Piramal Finance E-Auction Portal",
        "primary_provider": "Auction Tiger / BankeAuctions",
        "provider_search_url": "https://auctiontiger.net",
        "nodal_helpline": "1800-266-6444",
        "recovery_dept": "Retail Housing Recovery Cell",
        "bidder_guide": "Online bidding via mandated portal; 25% initial deposit within 24 hours of knockdown."
    },
    "grihum": {
        "canonical_name": "Grihum Housing Finance Limited",
        "official_portal": "https://grihumhousing.com/sarfaesi-auction-notices",
        "portal_label": "Grihum Housing Auction Portal",
        "primary_provider": "BankeAuctions (C1 India) / Auction Tiger",
        "provider_search_url": "https://www.bankeauctions.com",
        "nodal_helpline": "1800-266-3204",
        "recovery_dept": "Secured Housing Recovery Unit",
        "bidder_guide": "Formerly Poonawalla Housing Finance; verify society NOC and municipal tax status."
    },
    "aavas": {
        "canonical_name": "Aavas Financiers Limited",
        "official_portal": "https://www.aavas.in/auction-notice",
        "portal_label": "Aavas Financiers Auction Desk",
        "primary_provider": "Auction Tiger / BankeAuctions",
        "provider_search_url": "https://www.aavas.in/auction-notice",
        "nodal_helpline": "1800-20-888-20",
        "recovery_dept": "SARFAESI Legal & Recovery Cell",
        "bidder_guide": "Direct housing collateral auction; contact local branch AO for key inspection."
    },
    "debts recovery tribunal": {
        "canonical_name": "Debts Recovery Tribunal (DRT)",
        "official_portal": "https://drt.gov.in",
        "portal_label": "e-DRT Judicial Auction Portal",
        "primary_provider": "Baanknet (PSB Alliance) / MSTC / C1 India",
        "provider_search_url": "https://drt.gov.in/front/auction_notices.php",
        "nodal_helpline": "079-26580436 (DRT-II Ahmedabad)",
        "recovery_dept": "Office of the Recovery Officer (RO)",
        "bidder_guide": "Statutory judicial auction conducted under Recovery of Debts and Bankruptcy Act (RDBB Act)."
    }
}

DEFAULT_BANK_INFO = {
    "canonical_name": "Scheduled Commercial Bank",
    "official_portal": "https://ibapi.in",
    "portal_label": "IBAPI Government Portal",
    "primary_provider": "IBAPI / MSTC e-Auction",
    "provider_search_url": "https://ibapi.in",
    "nodal_helpline": "1800-102-5000",
    "recovery_dept": "Authorized Officer Recovery Desk",
    "bidder_guide": "Please verify property boundaries and outstanding municipal dues before submitting EMD."
}


def resolve_bank_info(bank_str: str) -> dict:
    """
    Given an arbitrary bank string (e.g. 'Canara Bank / AHMEDABAD SPECIALISED ARM BRANCH'),
    resolves the canonical institution, its official web portal, and authorized auction provider.
    """
    if not bank_str:
        return DEFAULT_BANK_INFO

    low = bank_str.lower().strip()
    
    # Priority keyword matching
    for key, data in BANK_PORTAL_REGISTRY.items():
        if key in low:
            return data
            
    # Substring checks for special abbreviations
    if 'sbi' in low:
        return BANK_PORTAL_REGISTRY['state bank of india']
    if 'bob' in low or 'baroda' in low:
        return BANK_PORTAL_REGISTRY['bank of baroda']
    if 'pnb' in low or 'punjab national' in low:
        return BANK_PORTAL_REGISTRY['punjab national bank']
    if 'ubi' in low or 'union bank' in low:
        return BANK_PORTAL_REGISTRY['union bank of india']
    if 'drt' in low or 'tribunal' in low:
        return BANK_PORTAL_REGISTRY['debts recovery tribunal']
    if 'tata' in low:
        return BANK_PORTAL_REGISTRY['tata capital']
    if 'repco' in low:
        return BANK_PORTAL_REGISTRY['repco home finance']

    return DEFAULT_BANK_INFO
