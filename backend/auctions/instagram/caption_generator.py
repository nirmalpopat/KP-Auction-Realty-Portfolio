def format_inr(amount):
    try:
        val = float(amount)
        if val >= 10000000:
            return f"₹ {val / 10000000:.2f} Cr"
        elif val >= 100000:
            return f"₹ {val / 100000:.2f} Lakhs"
        elif val > 0:
            return f"₹ {val:,.0f}"
        return "Price on Request"
    except Exception:
        return str(amount)

def generate_caption(property_data, website_base_url="https://kp-auction-realty.vercel.app"):
    title = property_data.get('asset_title') or property_data.get('title', 'Residential Property')
    city = property_data.get('city', 'Ahmedabad')
    location = property_data.get('caption_location') or property_data.get('location') or city
    bank = property_data.get('bank', 'Nationalised Bank')
    reserve_price = format_inr(property_data.get('reserve_price', 0))
    emd_amount = format_inr(property_data.get('emd_amount', 0))
    auction_date = property_data.get('auction_date', 'Upcoming')
    possession = property_data.get('possession_type', 'Physical Possession')
    property_id = property_data.get('property_id', '')

    campaign = property_data.get('campaign') or property_data.get('campaign_type')
    spotlight_area = property_data.get('spotlight_area')
    disc_pct = property_data.get('discount_pct')

    if campaign == 'area_spotlight' and spotlight_area:
        save_str = f" (SAVE {disc_pct}% BELOW MARKET)" if disc_pct else ""
        header_block = f"""📍 BEST AUCTION DEAL IN {spotlight_area.upper()}{save_str} 📍
✨ Micro-Market Spotlight: Verified bank auction property in {spotlight_area.title()}, {city} with top equity upside!"""
    elif campaign == 'top_discount' or (disc_pct and disc_pct >= 25):
        pct_display = f"{disc_pct}%" if disc_pct else "30%+"
        header_block = f"""🔥 TOP DISCOUNT DEAL — SAVE {pct_display} BELOW MARKET VALUE 🔥
⚡ Maximum Equity Upside: One of the highest discount auction deals active in {city} right now!"""
    else:
        header_block = "🚨 UPCOMING BANK AUCTION DEAL 🚨"

    area_tag = f"#{spotlight_area.replace(' ', '')}RealEstate #{spotlight_area.replace(' ', '')}Properties " if spotlight_area else ""

    prop_link_id = property_data.get('auction_id') or property_id
    detail_link = f"{website_base_url.rstrip('/')}/#/property/{prop_link_id}" if prop_link_id else website_base_url

    caption = f"""{header_block}

📍 Location: {location}
🏢 Asset: {title}
🏦 Bank: {bank}
💰 Reserve Price: {reserve_price} (Estimated 20-30% below market value!)
💵 EMD (10%): {emd_amount}
📅 Auction Date: {auction_date}
🔑 Possession: {possession}

────────────────────
🔗 View Full Property, 360° Street View & Notice:
👉 {detail_link}

⚡ HOW TO GET FULL NOTICE & TENDER KIT:
💬 Comment "DEAL" or "NOTICE" below, and our automated system will immediately DM you:
📄 Statutory SARFAESI Auction Notice PDF
🗺️ Verified Google Maps Coordinates & Street View
📞 Authorized Bank Recovery Officer Contact
────────────────────

⚠️ Disclaimer: Properties sold under SARFAESI Act on 'As Is Where Is & As Is What Is' basis. Check all legal encumbrances before bidding.

{area_tag}#BankAuction #{city}RealEstate #AhmedabadProperties #RealEstateIndia #DistressedProperties #SBIProperty #BankOfBaroda #PropertyInvestment #AffordableHousing #RealEstateDeals #AuctionNotice #SARFAESI
"""
    return caption.strip()
