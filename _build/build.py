#!/usr/bin/env python3
"""Generates the static HTML pages for the Japan trip planner.

Run from anywhere:  python3 _build/build.py
Edit CONFIG below (affiliate ids, Buy Me a Coffee, AdSense), then push to main. GitHub Actions rebuilds the site.
Folders starting with "_" are not published.
"""
import json
import os
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CONFIG = {
    # Full public URL with trailing slash, used for canonical links and the sitemap.
    "site_url": "https://someone7414.github.io/japan-trip-planner/",
    # Buy Me a Coffee page id (buymeacoffee.com/<id>). Leave "" to hide the floating widget.
    "bmc_id": "oscarkuo",
    # AdSense publisher id like "ca-pub-1234567890123456". Leave "" until approved.
    "adsense_client": "",
    "contact_email": "",
    # Used only if the live exchange rate can't be loaded (1 JPY in TWD).
    "fallback_rate": 0.205,
    # Sister site, linked in the footer.
    "sister_url": "https://someone7414.github.io/taiwan-calculators/",
    # Affiliate settings. Leave "" for plain links. Three accepted forms:
    #   "aid=12345"                       -> appended as a query parameter (Klook aid, KKday cid, Agoda cid, Booking aid)
    #   "https://tp.media/r?...&u={url}"  -> deep-link template; {url} is replaced by the URL-encoded target
    #   "https://example.com/go?to={raw}" -> same, but the target is inserted unencoded
    # See README.md for where to get each one.
    "affiliates": {
        "trip": "",        # Trip.com flights + hotels (Travelpayouts or Trip.com Affiliate deep link template)
        "skyscanner": "",  # Skyscanner (Travelpayouts or Impact deep link template)
        "agoda": "",       # Agoda: "cid=YOUR_CID" from partners.agoda.com, or a template
        "booking": "",     # Booking.com: "aid=YOUR_AID", or a template
        "klook": "",       # Klook: "aid=YOUR_AID" from affiliate.klook.com, or a template
        "kkday": "",       # KKday: "cid=YOUR_CID" from KKday affiliate, or a template
        "airalo": "",      # Airalo eSIM (Travelpayouts template, or Airalo partner link)
    },
}

SITE_ZH = "日本旅遊預算規劃"
SITE_EN = "Japan Trip Planner"


def Z(zh, en, tag="span"):
    return f'<{tag} lang="zh-Hant">{zh}</{tag}><{tag} lang="en">{en}</{tag}>'


DISCLOSURE = Z(
    "部分連結為聯盟行銷連結：你透過連結訂購時，本站可能獲得少量佣金，你付的價格不變。價格以各網站顯示為準。",
    "Some links are affiliate links: if you book through them this site may earn a small commission at no extra cost to you. Prices are set by each site.",
    "p class=\"disclosure\"",
).replace('</p class="disclosure">', "</p>")

# Region data shared by several pages (also injected into JS).
CITIES = {
    "tokyo":    {"zh": "東京", "en": "Tokyo", "air": "TYO", "sky": "tyoa", "agoda": "tokyo-jp", "ss": "Tokyo", "hotel": 1.15, "flight": 10000},
    "osaka":    {"zh": "大阪", "en": "Osaka", "air": "OSA", "sky": "osaa", "agoda": "osaka-jp", "ss": "Osaka", "hotel": 1.0, "flight": 9000},
    "kyoto":    {"zh": "京都", "en": "Kyoto", "air": "OSA", "sky": "osaa", "agoda": "kyoto-jp", "ss": "Kyoto", "hotel": 1.2, "flight": 9000},
    "hokkaido": {"zh": "北海道（札幌）", "en": "Hokkaido (Sapporo)", "air": "CTS", "sky": "cts", "agoda": "sapporo-jp", "ss": "Sapporo", "hotel": 1.0, "flight": 12000},
    "okinawa":  {"zh": "沖繩（那霸）", "en": "Okinawa (Naha)", "air": "OKA", "sky": "oka", "agoda": "naha-jp", "ss": "Naha", "hotel": 1.05, "flight": 7000},
    "fukuoka":  {"zh": "福岡", "en": "Fukuoka", "air": "FUK", "sky": "fuk", "agoda": "fukuoka-jp", "ss": "Fukuoka", "hotel": 0.85, "flight": 8500},
    "nagoya":   {"zh": "名古屋", "en": "Nagoya", "air": "NGO", "sky": "ngo", "agoda": "nagoya-jp", "ss": "Nagoya", "hotel": 0.85, "flight": 9500},
    "sendai":   {"zh": "仙台", "en": "Sendai", "air": "SDJ", "sky": "sdj", "agoda": "sendai-jp", "ss": "Sendai", "hotel": 0.8, "flight": 11000},
    "hiroshima": {"zh": "廣島", "en": "Hiroshima", "air": "HIJ", "sky": "hij", "agoda": "hiroshima-jp", "ss": "Hiroshima", "hotel": 0.85, "flight": 11000},
    "kanazawa": {"zh": "金澤", "en": "Kanazawa", "air": "KMQ", "sky": "kmq", "agoda": "kanazawa-jp", "ss": "Kanazawa", "hotel": 0.9, "flight": 12000},
}


def city_options(default="tokyo"):
    return "".join(
        f'<option value="{k}"{" selected" if k == default else ""}>{v["zh"]} {v["en"]}</option>' for k, v in CITIES.items()
    )


def opt_label(zh, en):
    # <option> can't hold spans, so show both languages
    return f"{zh} {en}"


# --------------------------------------------------------------------------- pages
PAGES = []


def page(slug, nav_zh, nav_en, title_zh, title_en, desc_zh, desc_en, body, script="", in_nav=True):
    PAGES.append(dict(slug=slug, nav=(nav_zh, nav_en), title_zh=title_zh, title_en=title_en,
                      desc_zh=desc_zh, desc_en=desc_en, body=body, script=script, in_nav=in_nav))


# ---- Budget ---------------------------------------------------------------------
page(
    "budget", "旅費試算", "Budget",
    "日本自由行旅費試算", "Japan trip cost calculator",
    "輸入人數、天數、地區和旅遊風格，估算日本自由行的機票、住宿、餐費、交通、門票與網卡總花費（新台幣）。",
    "Estimate the total cost of a Japan trip from Taiwan in NT$: flights, hotels, food, transport, tickets and eSIM.",
    f"""
<div class="card">
  <div class="grid">
    <div><label for="region">{Z("目的地", "Destination")}</label><select id="region">{city_options()}</select></div>
    <div><label for="style">{Z("旅遊風格", "Travel style")}</label><select id="style">
      <option value="0">{opt_label("省錢（廉航、商旅/青旅）", "Budget")}</option>
      <option value="1" selected>{opt_label("一般（三星飯店）", "Mid-range")}</option>
      <option value="2">{opt_label("享受（傳統航空、四星以上）", "Comfort")}</option></select></div>
    <div><label for="people">{Z("人數", "Travellers")}</label><input id="people" type="number" min="1" value="2" inputmode="numeric"></div>
    <div><label for="nights">{Z("住幾晚", "Nights")}</label><input id="nights" type="number" min="1" value="5" inputmode="numeric"></div>
    <div><label for="rooms">{Z("房間數", "Rooms")}<span class="hint">{Z("預設每 2 人一間", "Default: 1 per 2 people")}</span></label><input id="rooms" type="number" min="1" value="1" inputmode="numeric"></div>
    <div><label for="rate">{Z("匯率（1 日圓 = ? 台幣）", "Rate (NT$ per ¥1)")}<span class="hint" id="rateNote"></span></label><input id="rate" type="number" step="0.0001" inputmode="decimal"></div>
  </div>
  <p class="small">{Z("下方金額會依目的地與風格自動帶入估計值，可自行修改。", "The figures below are filled in from the destination and style. Change any of them.")}</p>
  <div class="grid">
    <div><label for="flight">{Z("來回機票（台幣／人）", "Return flight (NT$ / person)")}</label><input id="flight" type="number" inputmode="numeric"></div>
    <div><label for="hotel">{Z("住宿（日圓／每房每晚）", "Hotel (¥ / room / night)")}</label><input id="hotel" type="number" inputmode="numeric"></div>
    <div><label for="food">{Z("餐費（日圓／人／天）", "Food (¥ / person / day)")}</label><input id="food" type="number" inputmode="numeric"></div>
    <div><label for="transport">{Z("市區交通（日圓／人／天）", "Local transport (¥ / person / day)")}</label><input id="transport" type="number" inputmode="numeric"></div>
    <div><label for="rail">{Z("JR Pass／新幹線（日圓／人）", "JR Pass / shinkansen (¥ / person)")}</label><input id="rail" type="number" inputmode="numeric"></div>
    <div><label for="tickets">{Z("景點門票（日圓／人）", "Attractions (¥ / person)")}</label><input id="tickets" type="number" inputmode="numeric"></div>
    <div><label for="esim">{Z("網卡 eSIM（台幣／人）", "eSIM (NT$ / person)")}</label><input id="esim" type="number" inputmode="numeric"></div>
    <div><label for="insurance">{Z("旅平險（台幣／人）", "Travel insurance (NT$ / person)")}</label><input id="insurance" type="number" inputmode="numeric"></div>
    <div><label for="shopping">{Z("購物預算（台幣／人）", "Shopping (NT$ / person)")}</label><input id="shopping" type="number" value="0" inputmode="numeric"></div>
  </div>
  <div class="result" id="out"></div>
  <div class="btns"><button class="btn ghost" type="button" id="share">{Z("複製分享連結", "Copy share link")}</button><button class="btn ghost" type="button" id="reset">{Z("重新帶入估計值", "Reset estimates")}</button></div>
</div>
<div class="card">
  <h2>{Z("找便宜機票與住宿", "Find flights and hotels")}</h2>
  <div class="btns" id="bookBtns"></div>
  {DISCLOSURE}
</div>
<div class="card explain">
  <h2>{Z("估計值怎麼來的？", "Where do the estimates come from?")}</h2>
  <ul lang="zh-Hant">
    <li>機票：台灣出發經濟艙來回的常見價格區間，淡旺季差很多，請用「機票比價」查實際價格。</li>
    <li>住宿：一般風格約為三星商務飯店雙人房的價格，東京、京都偏高，福岡、名古屋較便宜。</li>
    <li>餐費：省錢約每天 ¥3,500（便利商店、連鎖店），一般約 ¥6,000，享受約 ¥12,000 以上。</li>
    <li>匯率每天自動更新，也可以改成你換匯的實際匯率。</li>
  </ul>
  <ul lang="en">
    <li>Flights: typical economy return fares from Taiwan. Prices swing a lot by season, so check live fares on the flight search page.</li>
    <li>Hotels: mid-range is roughly a 3-star business hotel double room. Tokyo and Kyoto cost more, Fukuoka and Nagoya less.</li>
    <li>Food: budget about ¥3,500 a day (convenience stores, chains), mid-range ¥6,000, comfort ¥12,000+.</li>
    <li>The exchange rate updates daily. You can type in the rate you actually got.</li>
  </ul>
</div>
""",
    script="""
var CITIES = __CITIES__;
var FIELDS = ["region","style","people","nights","rooms","rate","flight","hotel","food","transport","rail","tickets","esim","insurance","shopping"];
var EST = {
  hotel: [9000, 16000, 32000], food: [3500, 6000, 12000], transport: [1000, 1500, 3000],
  tickets: [5000, 12000, 25000], esim: [300, 400, 600], insurance: [500, 800, 1300], flightMult: [1, 1.5, 2.3]
};
function el(id){ return document.getElementById(id); }
function fillEstimates(){
  var c = CITIES[el("region").value], s = +el("style").value;
  el("flight").value = Math.round(c.flight * EST.flightMult[s] / 100) * 100;
  el("hotel").value = Math.round(EST.hotel[s] * c.hotel / 500) * 500;
  el("food").value = EST.food[s];
  el("transport").value = EST.transport[s];
  el("rail").value = 0;
  el("tickets").value = EST.tickets[s];
  el("esim").value = EST.esim[s];
  el("insurance").value = EST.insurance[s];
}
function fromHash(){
  if (location.hash.length < 2) return false;
  var p = new URLSearchParams(location.hash.slice(1)), any = false;
  FIELDS.forEach(function(f){ if (p.has(f)) { el(f).value = p.get(f); any = true; } });
  return any;
}
function rateNote(){
  el("rateNote").textContent = JP.fx.live ? JP.t("今日匯率 " + JP.fx.updated, "Today's rate " + JP.fx.updated) : JP.t("預設匯率", "Default rate");
}
var lastRegion, lastStyle;
function calc(e){
  if (e && e.target && (e.target.id === "region" || e.target.id === "style") && e.type === "change") fillEstimates();
  if (e && e.target && e.target.id === "people") el("rooms").value = Math.max(1, Math.ceil(JP.val("people") / 2));
  var n = JP.val("people"), nights = JP.val("nights"), rooms = JP.val("rooms"), r = JP.val("rate");
  var days = nights + 1;
  var rows = [
    [JP.t("機票","Flights"), JP.val("flight") * n, "../flights/"],
    [JP.t("住宿","Hotels"), JP.val("hotel") * rooms * nights * r, "../hotels/"],
    [JP.t("餐費","Food"), JP.val("food") * n * days * r, ""],
    [JP.t("市區交通","Local transport"), JP.val("transport") * n * days * r, "../tickets/"],
    [JP.t("JR Pass／新幹線","JR Pass / shinkansen"), JP.val("rail") * n * r, "../jr-pass/"],
    [JP.t("景點門票","Attractions"), JP.val("tickets") * n * r, "../tickets/"],
    [JP.t("網卡 eSIM","eSIM"), JP.val("esim") * n, "../esim/"],
    [JP.t("旅平險","Insurance"), JP.val("insurance") * n, ""],
    [JP.t("購物","Shopping"), JP.val("shopping") * n, ""]
  ];
  var total = rows.reduce(function(a, x){ return a + (isFinite(x[1]) ? x[1] : 0); }, 0);
  var go = JP.t("查價 →", "Search →");
  var body = rows.map(function(x){
    var pct = total > 0 && isFinite(x[1]) ? x[1] / total * 100 : 0;
    return "<tr><td>" + x[0] + "</td><td style='width:35%'><div class='bar'><i style='width:" + pct.toFixed(1) + "%'></i></div></td><td>" +
      JP.money(x[1]) + "</td><td class='go'>" + (x[2] ? "<a href='" + x[2] + "'>" + go + "</a>" : "") + "</td></tr>";
  }).join("");
  el("out").innerHTML =
    "<div>" + JP.t("總花費約", "Estimated total") + "</div><div class='big'>" + JP.money(total) + "</div>" +
    "<dl><dt>" + JP.t("每人", "Per person") + "</dt><dd>" + JP.money(total / n) + "</dd>" +
    "<dt>" + JP.t("每人每天", "Per person per day") + "</dt><dd>" + JP.money(total / n / days) + "</dd>" +
    "<dt>" + JP.t("天數", "Days") + "</dt><dd>" + days + JP.t(" 天 " + nights + " 夜", " days, " + nights + " nights") + "</dd></dl>" +
    "<table class='breakdown' style='margin-top:12px'><tbody>" + body + "</tbody></table>";
  var c = CITIES[el("region").value];
  var cityName = JP.t(c.zh, c.en);
  el("bookBtns").innerHTML =
    JP.link("trip", "https://tw.trip.com/flights/showfarefirst?dcity=tpe&acity=" + c.air.toLowerCase() + "&triptype=rt&class=y&quantity=" + n + "&locale=zh-TW&curr=TWD", "" + JP.t("Trip.com 台北→" + cityName + " 機票", "Trip.com flights to " + cityName)) +
    JP.link("skyscanner", "https://www.skyscanner.com.tw/transport/flights/tpe/" + c.sky + "/?adultsv2=" + n + "&cabinclass=economy", "Skyscanner", "btn ghost") +
    JP.link("agoda", "https://www.agoda.com/zh-tw/city/" + c.agoda + ".html", "" + JP.t("Agoda " + cityName + "住宿", "Agoda hotels in " + cityName)) +
    JP.link("booking", "https://www.booking.com/searchresults.zh-tw.html?ss=" + encodeURIComponent(c.ss) + "&group_adults=" + n + "&no_rooms=" + rooms + "&selected_currency=TWD", "Booking.com", "btn ghost");
  rateNote();
  var p = new URLSearchParams();
  FIELDS.forEach(function(f){ p.set(f, el(f).value); });
  history.replaceState(null, "", "#" + p.toString());
}
document.addEventListener("DOMContentLoaded", function(){
  var loaded = fromHash();
  if (!loaded) { fillEstimates(); el("rate").value = JP.fx.rate; }
  el("share").addEventListener("click", function(){
    var b = this;
    (navigator.clipboard ? navigator.clipboard.writeText(location.href) : Promise.reject()).then(function(){
      b.textContent = JP.t("已複製", "Copied");
    }, function(){ prompt("URL", location.href); });
  });
  el("reset").addEventListener("click", function(){ fillEstimates(); el("rate").value = JP.fx.rate.toFixed(4); calc(); });
  JP.loadRate(function(){ if (!loaded) el("rate").value = JP.fx.rate.toFixed(4); calc(); });
});
JP.bind(calc);
""",
)

# ---- Flights --------------------------------------------------------------------
ORIGINS = [("TPE", "桃園", "Taoyuan"), ("TSA", "台北松山", "Taipei Songshan"), ("KHH", "高雄", "Kaohsiung"), ("RMQ", "台中", "Taichung")]
DESTS = [
    ("TYO", "tyoa", "東京（成田＋羽田）", "Tokyo (all)"), ("NRT", "nrt", "東京成田", "Tokyo Narita"), ("HND", "hnd", "東京羽田", "Tokyo Haneda"),
    ("OSA", "osaa", "大阪關西", "Osaka Kansai"), ("NGO", "ngo", "名古屋", "Nagoya"), ("FUK", "fuk", "福岡", "Fukuoka"),
    ("CTS", "cts", "札幌新千歲", "Sapporo"), ("OKA", "oka", "沖繩那霸", "Okinawa"), ("SDJ", "sdj", "仙台", "Sendai"),
    ("HKD", "hkd", "函館", "Hakodate"), ("KOJ", "koj", "鹿兒島", "Kagoshima"), ("KMJ", "kmj", "熊本", "Kumamoto"),
    ("OKJ", "okj", "岡山", "Okayama"), ("TAK", "tak", "高松", "Takamatsu"), ("HIJ", "hij", "廣島", "Hiroshima"),
    ("KMQ", "kmq", "小松（金澤）", "Komatsu (Kanazawa)"), ("AOJ", "aoj", "青森", "Aomori"), ("MYJ", "myj", "松山（愛媛）", "Matsuyama"),
]
page(
    "flights", "機票比價", "Flights",
    "台灣飛日本機票比價", "Taiwan to Japan flight search",
    "選出發機場、日本目的地與日期，一鍵到 Trip.com、Skyscanner、Google 航班比價，找台灣飛日本便宜機票。",
    "Pick your Taiwan airport, Japan destination and dates, then compare fares on Trip.com, Skyscanner and Google Flights in one click.",
    f"""
<div class="card">
  <div class="grid">
    <div><label for="from">{Z("出發", "From")}</label><select id="from">{"".join(f'<option value="{c}">{zh} {en} ({c})</option>' for c, zh, en in ORIGINS)}</select></div>
    <div><label for="to">{Z("目的地", "To")}</label><select id="to">{"".join(f'<option value="{c}" data-sky="{s}">{zh} {en} ({c})</option>' for c, s, zh, en in DESTS)}</select></div>
    <div><label for="depart">{Z("去程日期", "Depart")}</label><input id="depart" type="date"></div>
    <div><label for="ret">{Z("回程日期", "Return")}</label><input id="ret" type="date"></div>
    <div><label for="adults">{Z("大人", "Adults")}</label><input id="adults" type="number" min="1" max="9" value="1" inputmode="numeric"></div>
    <div><label>{Z("行程", "Trip")}</label><div class="row-radio"><label><input type="radio" name="tt" value="rt" checked> {Z("來回", "Return")}</label><label><input type="radio" name="tt" value="ow"> {Z("單程", "One way")}</label></div></div>
  </div>
  <div class="btns" id="flightBtns"></div>
  {DISCLOSURE}
</div>
<div class="card explain">
  <h2>{Z("台灣飛日本的航空公司", "Airlines flying Taiwan to Japan")}</h2>
  <p lang="zh-Hant">傳統航空有中華航空、長榮航空、星宇航空、日本航空、全日空等，票價通常含 23 公斤託運行李與餐點。廉價航空有台灣虎航、樂桃、捷星日本、酷航等，票價便宜，但行李、選位、餐點都要另外加購，比價時記得把這些加進去。</p>
  <p lang="en">Full-service airlines include China Airlines, EVA Air, STARLUX, JAL and ANA; fares usually include a 23 kg checked bag and meals. Low-cost carriers such as Tigerair Taiwan, Peach, Jetstar Japan and Scoot are cheaper, but bags, seats and meals cost extra, so add those in when you compare.</p>
  <h2>{Z("買便宜機票的小技巧", "Tips for cheaper flights")}</h2>
  <ul lang="zh-Hant">
    <li>避開農曆春節、清明、暑假、國慶連假與日本黃金週（4 月底到 5 月初）、盂蘭盆節（8 月中）。</li>
    <li>週二、週三出發通常比週五、週六便宜。</li>
    <li>東京選「成田＋羽田」一起搜，大阪選關西，可看到全部航班。</li>
    <li>廉航常有促銷，可先在比價網站看行情，再到航空公司官網比較。</li>
  </ul>
  <ul lang="en">
    <li>Avoid Lunar New Year, Qingming, summer holidays and Taiwan's National Day weekend, plus Japan's Golden Week (late April to early May) and Obon (mid-August).</li>
    <li>Tuesday and Wednesday departures are usually cheaper than Friday and Saturday.</li>
    <li>For Tokyo, search Narita and Haneda together to see every flight.</li>
    <li>Low-cost carriers run frequent sales: check prices here, then compare on the airline's own site.</li>
  </ul>
</div>
""",
    script="""
function el(id){ return document.getElementById(id); }
function yymmdd(iso){ return iso ? iso.slice(2,4) + iso.slice(5,7) + iso.slice(8,10) : ""; }
function calc(){
  var from = el("from").value, toSel = el("to"), to = toSel.value, sky = toSel.options[toSel.selectedIndex].getAttribute("data-sky");
  var d = el("depart").value, r = el("ret").value, n = Math.max(1, JP.val("adults") || 1);
  var ow = document.querySelector("input[name=tt]:checked").value === "ow";
  el("ret").disabled = ow;
  var trip = "https://tw.trip.com/flights/showfarefirst?dcity=" + from.toLowerCase() + "&acity=" + to.toLowerCase() +
    "&ddate=" + d + (ow ? "" : "&rdate=" + r) + "&triptype=" + (ow ? "ow" : "rt") + "&class=y&quantity=" + n + "&locale=zh-TW&curr=TWD";
  var ss = "https://www.skyscanner.com.tw/transport/flights/" + from.toLowerCase() + "/" + sky + "/" + yymmdd(d) + "/" + (ow ? "" : yymmdd(r) + "/") +
    "?adultsv2=" + n + "&cabinclass=economy";
  var g = "https://www.google.com/travel/flights?hl=" + JP.t("zh-TW","en") + "&curr=TWD&q=" + encodeURIComponent(
    (ow ? "One way flights" : "Flights") + " to " + to + " from " + from + " on " + d + (ow ? "" : " through " + r) + " " + n + " adults");
  el("flightBtns").innerHTML =
    JP.link("trip", trip, "" + JP.t("Trip.com 搜尋", "Search Trip.com")) +
    JP.link("skyscanner", ss, "" + JP.t("Skyscanner 比價", "Search Skyscanner")) +
    "<a class='btn ghost' target='_blank' rel='noopener' href='" + g + "'>Google " + JP.t("航班", "Flights") + "</a>";
}
document.addEventListener("DOMContentLoaded", function(){ JP.defaultDates("depart", "ret", 5); calc(); });
document.addEventListener("change", function(e){ if (e.target.id === "depart" && el("ret").value <= el("depart").value) el("ret").value = JP.addDays(el("depart").value, 5); });
JP.bind(calc);
""",
)

# ---- Hotels ---------------------------------------------------------------------
page(
    "hotels", "訂房比價", "Hotels",
    "日本訂房比價與住宿區域推薦", "Japan hotel search and where to stay",
    "選城市與日期，到 Agoda、Booking.com、Trip.com 比較日本飯店價格，並看東京、大阪、京都等城市推薦住哪一區。",
    "Compare Japan hotel prices on Agoda, Booking.com and Trip.com, and see which area to stay in for Tokyo, Osaka, Kyoto and more.",
    f"""
<div class="card">
  <div class="grid">
    <div><label for="city">{Z("城市", "City")}</label><select id="city">{city_options()}</select></div>
    <div><label for="cin">{Z("入住", "Check-in")}</label><input id="cin" type="date"></div>
    <div><label for="cout">{Z("退房", "Check-out")}</label><input id="cout" type="date"></div>
    <div><label for="adults">{Z("大人", "Adults")}</label><input id="adults" type="number" min="1" value="2" inputmode="numeric"></div>
    <div><label for="rooms">{Z("房間", "Rooms")}</label><input id="rooms" type="number" min="1" value="1" inputmode="numeric"></div>
  </div>
  <div class="btns" id="hotelBtns"></div>
  <p class="small">{Z("Agoda 會開啟城市頁面，請在頁面上再選一次日期。", "Agoda opens the city page; pick your dates again there.")}</p>
  {DISCLOSURE}
</div>
<div class="card explain">
  <h2>{Z("第一次去住哪一區？", "Where to stay on a first trip")}</h2>
  <table><thead><tr><th>{Z("城市", "City")}</th><th style="text-align:left">{Z("推薦區域", "Areas")}</th></tr></thead><tbody>
  <tr><td>{Z("東京", "Tokyo")}</td><td style="text-align:left;white-space:normal">{Z("新宿（交通最方便）、上野／淺草（較便宜，成田機場直達）、銀座／東京車站（搭新幹線方便）、澀谷", "Shinjuku (best connections), Ueno/Asakusa (cheaper, direct to Narita), Ginza/Tokyo Station (for the shinkansen), Shibuya")}</td></tr>
  <tr><td>{Z("大阪", "Osaka")}</td><td style="text-align:left;white-space:normal">{Z("難波／心齋橋（美食購物，南海電鐵到關西機場）、梅田（JR 交通樞紐，去京都、神戶方便）", "Namba/Shinsaibashi (food and shopping, Nankai line to Kansai Airport), Umeda (JR hub for Kyoto and Kobe)")}</td></tr>
  <tr><td>{Z("京都", "Kyoto")}</td><td style="text-align:left;white-space:normal">{Z("京都車站（交通方便）、四條河原町／祇園（逛街與古蹟）", "Kyoto Station (transport), Shijo-Kawaramachi/Gion (shopping and old town)")}</td></tr>
  <tr><td>{Z("札幌", "Sapporo")}</td><td style="text-align:left;white-space:normal">{Z("札幌車站、大通、薄野", "Sapporo Station, Odori, Susukino")}</td></tr>
  <tr><td>{Z("福岡", "Fukuoka")}</td><td style="text-align:left;white-space:normal">{Z("博多車站、天神、中洲（離機場很近）", "Hakata Station, Tenjin, Nakasu (very close to the airport)")}</td></tr>
  <tr><td>{Z("沖繩", "Okinawa")}</td><td style="text-align:left;white-space:normal">{Z("那霸國際通附近（不租車）、北谷或恩納村海邊飯店（租車）", "Near Kokusai-dori in Naha (no car), Chatan or Onna beach resorts (with a car)")}</td></tr>
  </tbody></table>
  <p lang="zh-Hant">日本飯店房間普遍較小，兩人住建議選「雙床房」或 15 平方公尺以上的房型。多數飯店另收住宿稅，東京、大阪、京都、福岡、北海道部分地區都有，入住時現場付。</p>
  <p lang="en">Japanese hotel rooms are small; for two people look for a twin room or 15 m² and up. Many cities, including Tokyo, Osaka, Kyoto, Fukuoka and parts of Hokkaido, add an accommodation tax paid at check-in.</p>
</div>
""",
    script="""
var CITIES = __CITIES__;
function el(id){ return document.getElementById(id); }
function calc(){
  var c = CITIES[el("city").value], ci = el("cin").value, co = el("cout").value;
  var a = Math.max(1, JP.val("adults") || 1), r = Math.max(1, JP.val("rooms") || 1);
  var name = JP.t(c.zh, c.en);
  el("hotelBtns").innerHTML =
    JP.link("agoda", "https://www.agoda.com/zh-tw/city/" + c.agoda + ".html", "Agoda " + name) +
    JP.link("booking", "https://www.booking.com/searchresults.zh-tw.html?ss=" + encodeURIComponent(c.ss) + "&checkin=" + ci + "&checkout=" + co +
      "&group_adults=" + a + "&no_rooms=" + r + "&selected_currency=TWD", "Booking.com") +
    JP.link("trip", "https://tw.trip.com/hotels/list?keyword=" + encodeURIComponent(c.ss) + "&checkin=" + ci + "&checkout=" + co +
      "&adult=" + a + "&crn=" + r + "&locale=zh-TW&curr=TWD", "Trip.com", "btn ghost");
}
document.addEventListener("DOMContentLoaded", function(){ JP.defaultDates("cin", "cout", 5); calc(); });
document.addEventListener("change", function(e){ if (e.target.id === "cin" && el("cout").value <= el("cin").value) el("cout").value = JP.addDays(el("cin").value, 1); });
JP.bind(calc);
""",
)

# ---- JR Pass --------------------------------------------------------------------
# Approximate one-way reserved-seat fares in yen (Hikari/Kodama where the pass can't use Nozomi). Users can edit them.
ROUTES = [
    ("東京 → 新大阪（光號）", "Tokyo → Shin-Osaka (Hikari)", 14400),
    ("東京 → 京都（光號）", "Tokyo → Kyoto (Hikari)", 13850),
    ("東京 → 名古屋（光號）", "Tokyo → Nagoya (Hikari)", 11090),
    ("東京 → 廣島", "Tokyo → Hiroshima", 18910),
    ("東京 → 博多", "Tokyo → Hakata", 22750),
    ("東京 → 金澤（北陸新幹線）", "Tokyo → Kanazawa (Hokuriku)", 14400),
    ("東京 → 仙台（東北新幹線）", "Tokyo → Sendai (Tohoku)", 11500),
    ("東京 → 新青森", "Tokyo → Shin-Aomori", 17500),
    ("新大阪 → 廣島", "Shin-Osaka → Hiroshima", 10500),
    ("新大阪 → 博多", "Shin-Osaka → Hakata", 15500),
    ("成田機場 → 東京（N'EX）", "Narita Airport → Tokyo (N'EX)", 3070),
    ("關西機場 → 京都（HARUKA）", "Kansai Airport → Kyoto (Haruka)", 3640),
    ("京都 → 大阪（JR）", "Kyoto → Osaka (JR)", 580),
    ("京都 → 奈良（JR）", "Kyoto → Nara (JR)", 720),
]
JR_ROWS = "".join(
    f'<tr><td>{Z(zh, en)}</td><td><input class="fare" type="number" value="{fare}" inputmode="numeric" aria-label="fare"></td>'
    f'<td><input class="cnt" type="number" min="0" value="0" inputmode="numeric" aria-label="times"></td></tr>'
    for zh, en, fare in ROUTES
)
page(
    "jr-pass", "JR Pass", "JR Pass",
    "JR Pass 划算嗎？全國版試算", "Is the Japan Rail Pass worth it?",
    "填入你要搭的新幹線與 JR 路線，和 2026 年 10 月調漲後的 JR Pass 全國版票價比較，馬上知道買 JR Pass 划不划算。",
    "Add up the shinkansen and JR trips you plan to take and compare them with the nationwide Japan Rail Pass price from October 2026.",
    f"""
<div class="card">
  <div class="grid">
    <div><label for="pass">{Z("JR Pass 種類（成人）", "Pass type (adult)")}</label><select id="pass">
      <option value="53000">{opt_label("普通車 7 日 ¥53,000", "Ordinary 7-day")}</option>
      <option value="84000">{opt_label("普通車 14 日 ¥84,000", "Ordinary 14-day")}</option>
      <option value="105000">{opt_label("普通車 21 日 ¥105,000", "Ordinary 21-day")}</option></select></div>
    <div><label for="rate">{Z("匯率（1 日圓 = ? 台幣）", "Rate (NT$ per ¥1)")}</label><input id="rate" type="number" step="0.0001" inputmode="decimal"></div>
  </div>
  <p class="small">{Z("在「次數」填入每段要搭幾次（來回請填 2）。票價為單程指定席參考價，可自行修改。", "Enter how many times you'll ride each leg (a return trip is 2). Fares are approximate one-way reserved-seat prices; edit them if needed.")}</p>
  <div class="table-scroll" style="max-height:none"><table class="jr"><thead><tr><th>{Z("路線", "Route")}</th><th>{Z("單程（日圓）", "One way (¥)")}</th><th>{Z("次數", "Times")}</th></tr></thead><tbody id="routes">{JR_ROWS}
  <tr><td>{Z("其他 JR 車資合計", "Other JR fares (total)")}</td><td><input class="fare" type="number" value="0" inputmode="numeric" aria-label="other"></td><td><input class="cnt" type="number" value="1" inputmode="numeric" aria-label="times"></td></tr>
  </tbody></table></div>
  <div class="result" id="out"></div>
  <div class="btns">
    <a class="btn" data-m="klook" data-u="https://www.klook.com/zh-TW/search/result/?query=JR%20Pass">{Z("Klook 買 JR Pass", "Buy on Klook")}</a>
    <a class="btn" data-m="kkday" data-u="https://www.kkday.com/zh-tw/product/productlist?keyword=JR%20Pass">{Z("KKday 買 JR Pass", "Buy on KKday")}</a>
    <a class="btn ghost" href="https://japanrailpass.net/" target="_blank" rel="noopener">{Z("JR Pass 官網", "Official site")}</a>
  </div>
  {DISCLOSURE}
</div>
<div class="card">
  <h2>{Z("只玩一個地區？看看地區版周遊券", "Staying in one region? Try a regional pass")}</h2>
  <div class="tickets">
    {"".join(f'''<div class="ticket"><strong>{Z(zh, en)}</strong><p>{Z(dzh, den)}</p><div class="btns">
      <a class="btn" data-m="klook" data-u="https://www.klook.com/zh-TW/search/result/?query={q}">Klook</a>
      <a class="btn ghost" data-m="kkday" data-u="https://www.kkday.com/zh-tw/product/productlist?keyword={q}">KKday</a></div></div>'''
      for zh, en, dzh, den, q in [
        ("JR 關西地區周遊券", "JR Kansai Area Pass", "大阪、京都、神戶、奈良、關西機場 HARUKA。", "Osaka, Kyoto, Kobe, Nara and the Haruka airport train.", "JR%20Kansai%20Pass"),
        ("JR 關西廣域周遊券", "JR Kansai Wide Area Pass", "再加上岡山、姬路、城崎溫泉、白濱。", "Adds Okayama, Himeji, Kinosaki Onsen and Shirahama.", "Kansai%20Wide%20Area%20Pass"),
        ("JR 東日本周遊券", "JR East Pass", "東北或長野、新潟方向，含東京出發的新幹線。", "Tohoku or Nagano/Niigata, with shinkansen from Tokyo.", "JR%20East%20Pass"),
        ("JR 九州周遊券", "JR Kyushu Rail Pass", "福岡、熊本、鹿兒島、由布院，適合福岡進出。", "Fukuoka, Kumamoto, Kagoshima and Yufuin.", "JR%20Kyushu%20Pass"),
        ("JR 北海道周遊券", "Hokkaido Rail Pass", "札幌、小樽、函館、旭川、富良野。", "Sapporo, Otaru, Hakodate, Asahikawa, Furano.", "Hokkaido%20Rail%20Pass"),
        ("北陸拱型鐵路周遊券", "Hokuriku Arch Pass", "東京經金澤到大阪的北陸路線。", "Tokyo to Osaka via Kanazawa.", "Hokuriku%20Arch%20Pass"),
      ])}
  </div>
  {DISCLOSURE}
</div>
<div class="card explain">
  <h2>{Z("買之前要知道", "Before you buy")}</h2>
  <ul lang="zh-Hant">
    <li>全國版 JR Pass 於 2026 年 10 月 1 日調漲：普通車 7 日 ¥53,000、14 日 ¥84,000、21 日 ¥105,000；綠色車廂 7 日 ¥74,000。兒童（6–11 歲）約半價。</li>
    <li>JR Pass 搭希望號（Nozomi）和瑞穗號（Mizuho）要另外買加價券，所以本頁用光號（Hikari）票價比較。</li>
    <li>只在東京或只在關西玩，通常單買車票或買地區版周遊券比較划算。</li>
    <li>票價為參考值，實際以 JR 官方公告為準。</li>
  </ul>
  <ul lang="en">
    <li>Nationwide JR Pass prices rose on 1 October 2026: ordinary 7-day ¥53,000, 14-day ¥84,000, 21-day ¥105,000; Green Car 7-day ¥74,000. Children (6–11) pay about half.</li>
    <li>Nozomi and Mizuho trains need an extra supplement with the pass, so this page compares against Hikari fares.</li>
    <li>If you only visit Tokyo or only Kansai, single tickets or a regional pass usually cost less.</li>
    <li>Fares are approximate; check JR for current prices.</li>
  </ul>
</div>
""",
    script="""
function el(id){ return document.getElementById(id); }
function calc(){
  var rows = document.querySelectorAll("#routes tr"), sum = 0;
  rows.forEach(function(tr){
    var f = parseFloat(tr.querySelector(".fare").value) || 0, c = parseFloat(tr.querySelector(".cnt").value) || 0;
    sum += f * c;
  });
  var pass = +el("pass").value, r = JP.val("rate"), diff = sum - pass;
  var worth = diff > 0;
  el("out").innerHTML =
    "<div class='big " + (worth ? "verdict-yes" : "verdict-no") + "'>" +
      (sum === 0 ? JP.t("請在上表填入搭乘次數", "Enter how often you'll ride each leg") :
       worth ? JP.t("買 JR Pass 划算！", "The pass is worth it") : JP.t("單買車票比較便宜", "Single tickets are cheaper")) + "</div>" +
    "<dl><dt>" + JP.t("單買車票合計", "Single tickets total") + "</dt><dd>" + JP.yen(sum) + "（" + JP.money(sum * r) + "）</dd>" +
    "<dt>" + JP.t("JR Pass 價格", "JR Pass price") + "</dt><dd>" + JP.yen(pass) + "（" + JP.money(pass * r) + "）</dd>" +
    "<dt>" + (worth ? JP.t("省下", "You save") : JP.t("多花", "Extra cost")) + "</dt><dd>" + JP.yen(Math.abs(diff)) + "（" + JP.money(Math.abs(diff) * r) + "）</dd></dl>";
}
document.addEventListener("DOMContentLoaded", function(){
  el("rate").value = JP.fx.rate;
  JP.loadRate(function(){ el("rate").value = JP.fx.rate.toFixed(4); calc(); });
});
JP.bind(calc);
""",
)

# ---- eSIM -----------------------------------------------------------------------
page(
    "esim", "網卡 eSIM", "eSIM",
    "日本網卡 eSIM 流量試算與比較", "Japan eSIM data calculator",
    "依旅遊天數和上網習慣估算日本需要多少流量，比較 eSIM、實體 SIM 卡、Wi-Fi 分享器和漫遊，並找日本 eSIM 方案。",
    "Work out how much mobile data you need in Japan, compare eSIM, SIM cards, pocket Wi-Fi and roaming, and find a Japan eSIM.",
    f"""
<div class="card">
  <div class="grid">
    <div><label for="days">{Z("旅遊天數", "Trip length (days)")}</label><input id="days" type="number" min="1" value="6" inputmode="numeric"></div>
    <div><label for="use">{Z("上網習慣", "Usage")}</label><select id="use">
      <option value="0.5">{opt_label("輕度：地圖、LINE 文字", "Light: maps, messaging")}</option>
      <option value="1.5" selected>{opt_label("一般：地圖、IG、查資料", "Normal: maps, social, browsing")}</option>
      <option value="3">{opt_label("重度：影片、直播、熱點分享", "Heavy: video, hotspot")}</option></select></div>
  </div>
  <div class="result" id="out"></div>
  <div class="btns">
    <a class="btn" data-m="airalo" data-u="https://www.airalo.com/japan-esim">Airalo {Z("日本 eSIM", "Japan eSIM")}</a>
    <a class="btn" data-m="klook" data-u="https://www.klook.com/zh-TW/search/result/?query=%E6%97%A5%E6%9C%AC%20eSIM">Klook eSIM</a>
    <a class="btn ghost" data-m="kkday" data-u="https://www.kkday.com/zh-tw/product/productlist?keyword=%E6%97%A5%E6%9C%AC%20eSIM">KKday eSIM</a>
  </div>
  {DISCLOSURE}
</div>
<div class="card explain">
  <h2>{Z("四種上網方式比較", "Four ways to get online")}</h2>
  <table><thead><tr><th>{Z("方式", "Option")}</th><th style="text-align:left">{Z("適合誰", "Best for")}</th></tr></thead><tbody>
  <tr><td>eSIM</td><td style="text-align:left;white-space:normal">{Z("手機支援 eSIM 的人。線上買、掃 QR code 就能用，不用換卡，台灣門號還能收簡訊。", "Phones that support eSIM. Buy online, scan a QR code, keep your Taiwan number for SMS.")}</td></tr>
  <tr><td>{Z("實體 SIM 卡", "SIM card")}</td><td style="text-align:left;white-space:normal">{Z("手機不支援 eSIM。要換卡，小心不要弄丟台灣 SIM。", "Phones without eSIM. You swap cards, so don't lose your Taiwan SIM.")}</td></tr>
  <tr><td>{Z("Wi-Fi 分享器", "Pocket Wi-Fi")}</td><td style="text-align:left;white-space:normal">{Z("3 人以上一起行動。要充電、要歸還，分開走就沒網路。", "Groups of 3+ who stay together. Needs charging and returning.")}</td></tr>
  <tr><td>{Z("電信漫遊", "Roaming")}</td><td style="text-align:left;white-space:normal">{Z("最簡單但通常最貴，適合短天數或公司出差。", "Easiest but usually the most expensive; fine for short business trips.")}</td></tr>
  </tbody></table>
  <p lang="zh-Hant">iPhone XS 以後、Google Pixel 3 以後和多數近年三星旗艦機都支援 eSIM。設定前先確認手機沒有被電信商鎖卡。</p>
  <p lang="en">iPhone XS and later, Google Pixel 3 and later, and most recent Samsung flagships support eSIM. Make sure your phone isn't carrier-locked first.</p>
</div>
""",
    script="""
function el(id){ return document.getElementById(id); }
function calc(){
  var d = JP.val("days"), u = +el("use").value, need = d * u * 1.2;
  var plans = [1, 3, 5, 10, 20, 50], pick = plans.find(function(p){ return p >= need; });
  el("out").innerHTML = "<div>" + JP.t("建議流量", "Recommended data") + "</div><div class='big'>" +
    (pick ? pick + " GB" : JP.t("吃到飽方案", "Unlimited plan")) + "</div>" +
    "<dl><dt>" + JP.t("估計用量（含 20% 緩衝）", "Estimated use (incl. 20% buffer)") + "</dt><dd>" + need.toFixed(1) + " GB</dd>" +
    "<dt>" + JP.t("方案天數", "Plan length") + "</dt><dd>" + JP.t("至少 " + d + " 天", "At least " + d + " days") + "</dd></dl>";
}
JP.bind(calc);
""",
)

# ---- Tickets --------------------------------------------------------------------
TICKETS = [
    ("東京迪士尼樂園／海洋", "Tokyo Disney Resort", "門票採日期指定制，熱門日期會售完，早點買。", "Date-specific tickets that sell out on busy days.", "東京迪士尼"),
    ("日本環球影城 USJ", "Universal Studios Japan", "門票與快速通關（Express Pass），任天堂區常需要整理券。", "Tickets and Express Passes; Super Nintendo World often needs timed entry.", "日本環球影城"),
    ("澀谷 SKY 展望台", "Shibuya Sky", "夕陽時段最搶手，建議提前預約。", "Sunset slots sell out first; book ahead.", "Shibuya Sky"),
    ("teamLab Planets 東京", "teamLab Planets Tokyo", "沉浸式數位藝術館，需選入場時段。", "Immersive digital art; timed entry.", "teamLab"),
    ("東京晴空塔", "Tokyo Skytree", "天望甲板與天望迴廊門票。", "Tembo Deck and Tembo Galleria tickets.", "晴空塔"),
    ("吉卜力公園", "Ghibli Park", "位於名古屋近郊，門票每月開賣，很快售完。", "Near Nagoya; tickets go on sale monthly and sell fast.", "吉卜力公園"),
    ("京成 Skyliner（成田機場）", "Keisei Skyliner (Narita)", "成田機場到上野最快約 41 分鐘。", "Fastest link from Narita to Ueno, about 41 minutes.", "Skyliner"),
    ("南海 Rapi:t／HARUKA（關西機場）", "Nankai Rapi:t / Haruka (Kansai)", "關西機場到難波或京都的機場特急。", "Airport express to Namba or Kyoto.", "關西機場 特急"),
    ("東京地鐵 24/48/72 小時券", "Tokyo Subway Ticket", "東京 Metro 與都營地鐵無限搭乘。", "Unlimited Tokyo Metro and Toei subway rides.", "Tokyo Subway Ticket"),
    ("大阪周遊卡", "Osaka Amazing Pass", "大阪市區交通加 40 多個景點免費入場。", "Osaka transport plus free entry to 40+ sights.", "大阪周遊卡"),
    ("箱根周遊券", "Hakone Freepass", "從新宿出發，箱根登山電車、纜車、海盜船都包含。", "From Shinjuku, covers Hakone trains, ropeway and pirate ship.", "箱根周遊券"),
    ("富士山一日遊", "Mt Fuji day tour", "東京出發的河口湖、忍野八海一日遊。", "Day trips from Tokyo to Lake Kawaguchi and Oshino Hakkai.", "富士山一日遊"),
    ("京都和服體驗", "Kimono rental in Kyoto", "清水寺、祇園附近的和服租借。", "Kimono rental near Kiyomizu-dera and Gion.", "京都和服"),
    ("沖繩租車", "Okinawa car rental", "沖繩大眾運輸不方便，多數人會租車。", "Public transport is limited in Okinawa; most people rent a car.", "沖繩租車"),
    ("北海道滑雪", "Hokkaido skiing", "二世谷、富良野、留壽都的滑雪票券與接駁。", "Lift tickets and transfers for Niseko, Furano and Rusutsu.", "北海道滑雪"),
    ("日本交通 IC 卡", "Suica / ICOCA", "可用手機 Apple Pay 加入 Suica／ICOCA，不用買實體卡。", "Add Suica or ICOCA to Apple Pay instead of a plastic card.", "Suica"),
]
TICKET_CARDS = "".join(
    f'''<div class="ticket"><strong>{Z(zh, en)}</strong><p>{Z(dzh, den)}</p><div class="btns">
<a class="btn" data-m="klook" data-u="https://www.klook.com/zh-TW/search/result/?query={q}">Klook</a>
<a class="btn ghost" data-m="kkday" data-u="https://www.kkday.com/zh-tw/product/productlist?keyword={q}">KKday</a></div></div>'''
    for zh, en, dzh, den, q in TICKETS
)
page(
    "tickets", "門票票券", "Tickets",
    "日本景點門票與交通票券", "Japan attraction and transport tickets",
    "東京迪士尼、環球影城、澀谷 SKY、機場快線、地鐵券、周遊卡等熱門日本票券，一次比較 Klook 與 KKday。",
    "Popular Japan tickets in one place: Tokyo Disney, Universal Studios Japan, Shibuya Sky, airport trains, subway passes and more on Klook and KKday.",
    f"""
<div class="card">
  <label for="q">{Z("搜尋任何日本票券或行程", "Search any Japan ticket or tour")}</label>
  <div class="grid"><input id="q" type="search" placeholder="{opt_label("例如：大阪城、奈良一日遊", "e.g. Osaka Castle")}"></div>
  <div class="btns" id="searchBtns"></div>
</div>
<div class="tickets">{TICKET_CARDS}</div>
<div class="card" style="margin-top:20px">{DISCLOSURE}</div>
""",
    script="""
function calc(){
  var q = document.getElementById("q").value.trim() || "日本";
  document.getElementById("searchBtns").innerHTML =
    JP.link("klook", JP.search.klook(q), "Klook") + JP.link("kkday", JP.search.kkday(q), "KKday", "btn ghost");
}
JP.bind(calc);
""",
)

# ---- About & privacy ------------------------------------------------------------
page(
    "about", "關於", "About", "關於本站", "About", "日本旅遊預算規劃的介紹。", "About Japan Trip Planner.",
    f"""
<div class="card explain">
  <p lang="zh-Hant">日本旅遊預算規劃是給台灣旅客的免費工具，幫你估算日本自由行花費、比較機票與住宿、判斷 JR Pass 划不划算。所有試算都在你的瀏覽器中完成。估計值僅供參考，實際價格以各訂購網站為準。</p>
  <p lang="en">Japan Trip Planner is a free tool for travellers from Taiwan: estimate your Japan trip budget, compare flights and hotels, and check whether a JR Pass pays off. Everything runs in your browser. Estimates are for reference; actual prices are set by each booking site.</p>
  <p lang="zh-Hant">本站透過聯盟行銷連結與贊助維持營運。你透過本站連結訂購時，我們可能獲得少量佣金，但不會影響你支付的價格，也不影響我們列出的內容。</p>
  <p lang="en">The site is supported by affiliate links and tips. If you book through a link here we may earn a small commission; it doesn't change your price.</p>
  {"<p>" + Z("聯絡我們：", "Contact: ") + CONFIG["contact_email"] + "</p>" if CONFIG["contact_email"] else ""}
</div>
""", in_nav=False,
)

page(
    "privacy", "隱私權", "Privacy", "隱私權政策", "Privacy policy", "日本旅遊預算規劃的隱私權政策。", "Privacy policy for Japan Trip Planner.",
    f"""
<div class="card explain">
  <h2>{Z("我們收集的資料", "What we collect")}</h2>
  <p lang="zh-Hant">本站所有試算都在你的瀏覽器中執行，你輸入的數字不會傳送給我們。瀏覽器只會儲存你的語言偏好和當日匯率。匯率資料由 <a href="https://www.exchangerate-api.com" rel="noopener">ExchangeRate-API</a> 提供，你的瀏覽器會直接向該服務取得匯率。</p>
  <p lang="en">All calculations run in your browser and the numbers you enter are never sent to us. Your browser stores only your language preference and today's exchange rate. <a href="https://www.exchangerate-api.com" rel="noopener">Rates by ExchangeRate-API</a>; your browser fetches them directly from that service.</p>
  <h2>{Z("聯盟行銷連結", "Affiliate links")}</h2>
  <p lang="zh-Hant">本站的訂票、訂房連結可能是聯盟行銷連結（例如 Klook、KKday、Agoda、Booking.com、Trip.com、Skyscanner、Airalo）。點擊後，這些網站可能使用 Cookie 記錄你是從本站前往，以計算佣金。這些網站有各自的隱私權政策。</p>
  <p lang="en">Booking links on this site may be affiliate links (for example Klook, KKday, Agoda, Booking.com, Trip.com, Skyscanner, Airalo). When you click one, that site may set cookies to record that you came from here. Those sites have their own privacy policies.</p>
  <h2>{Z("廣告與 Cookie", "Advertising and cookies")}</h2>
  <p lang="zh-Hant">本站可能使用 Google AdSense 等第三方廣告服務。Google 等第三方供應商會使用 Cookie，根據使用者先前造訪本站或其他網站的紀錄放送廣告。使用者可前往 <a href="https://www.google.com/settings/ads" rel="noopener">Google 廣告設定</a> 停用個人化廣告，或前往 <a href="https://www.aboutads.info/choices/" rel="noopener">aboutads.info</a> 停用第三方供應商的 Cookie。詳情請參考 <a href="https://policies.google.com/technologies/ads" rel="noopener">Google 廣告政策</a>。</p>
  <p lang="en">This site may show ads from third parties such as Google AdSense. Google and other vendors use cookies to serve ads based on your previous visits to this and other websites. You can opt out of personalised ads in <a href="https://www.google.com/settings/ads" rel="noopener">Google Ads Settings</a> or opt out of third-party vendor cookies at <a href="https://www.aboutads.info/choices/" rel="noopener">aboutads.info</a>. See <a href="https://policies.google.com/technologies/ads" rel="noopener">how Google uses data in ads</a>.</p>
  <h2>{Z("贊助", "Tips")}</h2>
  <p lang="zh-Hant">頁面右下角的 Buy Me a Coffee 按鈕由 Buy Me a Coffee 提供，有其自己的隱私權政策。</p>
  <p lang="en">The Buy Me a Coffee button is provided by Buy Me a Coffee, which has its own privacy policy.</p>
  <p class="hint">{Z("最後更新：", "Last updated: ")}{date.today().isoformat()}</p>
</div>
""", in_nav=False,
)


# --------------------------------------------------------------------------- layout
def layout(p, prefix):
    is_home = p["slug"] == ""
    nav = "".join(
        f'<a href="{prefix}{q["slug"]}/"{" aria-current=page" if q["slug"] == p["slug"] else ""}>{Z(*q["nav"])}</a>'
        for q in PAGES if q["in_nav"]
    )
    url = CONFIG["site_url"] + (p["slug"] + "/" if p["slug"] else "")
    title = f'{p["title_zh"]} | {SITE_ZH}' if not is_home else f"{SITE_ZH}：機票、住宿、JR Pass 一次搞定 | {SITE_EN}"
    adsense_head = (
        f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={CONFIG["adsense_client"]}" crossorigin="anonymous"></script>'
        if CONFIG["adsense_client"] else "<!-- AdSense: set adsense_client in _build/build.py once approved -->"
    )
    bmc = (
        f'<script data-name="BMC-Widget" data-cfasync="false" src="https://cdnjs.buymeacoffee.com/1.0.0/widget.prod.min.js" '
        f'data-id="{CONFIG["bmc_id"]}" data-description="Support this site on Buy Me a Coffee" data-message="" '
        f'data-color="#5F7FFF" data-position="Right" data-x_margin="18" data-y_margin="18"></script>'
        if CONFIG["bmc_id"] else ""
    )
    js_cfg = {"fallback_rate": CONFIG["fallback_rate"], "affiliates": CONFIG["affiliates"]}
    ld = {
        "@context": "https://schema.org",
        "@type": "WebApplication" if not is_home else "WebSite",
        "name": p["title_zh"], "alternateName": p["title_en"],
        "url": url, "inLanguage": ["zh-TW", "en"], "description": p["desc_zh"],
    }
    if not is_home:
        ld.update({"applicationCategory": "TravelApplication", "operatingSystem": "Any",
                   "offers": {"@type": "Offer", "price": "0", "priceCurrency": "TWD"}})
    script = p["script"].replace("__CITIES__", json.dumps(CITIES, ensure_ascii=False)) if p["script"] else ""
    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW" data-lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#fbf6ee" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#15110e" media="(prefers-color-scheme: dark)">
<title>{title}</title>
<meta name="description" content="{p["desc_zh"]} {p["desc_en"]}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{p["title_zh"]}">
<meta property="og:description" content="{p["desc_zh"]}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 24 24%22><rect fill=%22%23c2331a%22 width=%2224%22 height=%2224%22 rx=%226%22/><circle cx=%2212%22 cy=%2212%22 r=%225%22 fill=%22%23fff%22/></svg>">
<link rel="stylesheet" href="{prefix}assets/style.css">
<script>window.JP_CONFIG = {json.dumps(js_cfg)};</script>
<script src="{prefix}assets/site.js"></script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{adsense_head}
</head>
<body>
<header class="site"><div class="wrap">
  <a class="brand" href="{prefix or './'}"><svg class="mark" viewBox="0 0 24 24" aria-hidden="true"><rect width="24" height="24" rx="6"/><circle cx="12" cy="12" r="5" fill="#fff"/></svg>{Z("日本旅遊<span>預算規劃</span>", "Japan Trip <span>Planner</span>")}</a>
  <button class="lang-toggle" type="button" aria-label="切換語言 Switch language"><span class="seg-zh">中</span><span class="seg-en">EN</span></button>
</div></header>
<div class="wrap">
<nav class="tools">{nav}</nav>
<main>
<h1>{Z(p["title_zh"], p["title_en"])}</h1>
<p class="lead">{Z(p["desc_zh"], p["desc_en"])}</p>
{p["body"]}
<div class="ad-slot"><!-- ad unit goes here once AdSense is approved --></div>
</main>
</div>
<footer class="site"><div class="wrap">
  <a href="{prefix}about/">{Z("關於本站", "About")}</a> · <a href="{prefix}privacy/">{Z("隱私權政策", "Privacy")}</a> · <a href="{CONFIG["sister_url"]}">{Z("台灣生活計算機", "Taiwan Life Calculators")}</a>
  <p>{Z("估計值僅供參考，實際價格以各訂購網站為準。本站含聯盟行銷連結。", "Estimates are for reference only; actual prices are set by each booking site. This site contains affiliate links.")}</p>
</div></footer>
{"<script>" + script + "</script>" if script else ""}
{bmc}
</body>
</html>
"""


def home():
    cards = "".join(
        f'<a href="{q["slug"]}/"><strong>{Z(q["title_zh"], q["title_en"])}</strong><p>{Z(q["desc_zh"], q["desc_en"])}</p></a>'
        for q in PAGES if q["in_nav"]
    )
    steps = f"""
<div class="card explain" style="margin-top:20px">
  <h2>{Z("日本自由行規劃 5 步驟", "Plan a Japan trip in 5 steps")}</h2>
  <ol lang="zh-Hant">
    <li>用<a href="budget/">旅費試算</a>抓出總預算，決定去哪個城市、住幾晚。</li>
    <li>到<a href="flights/">機票比價</a>查實際票價，淡季、平日出發通常最便宜。</li>
    <li>在<a href="hotels/">訂房比價</a>挑交通方便的區域，選可免費取消的方案。</li>
    <li>要跨城市移動的話，先算 <a href="jr-pass/">JR Pass 划不划算</a>。</li>
    <li>出發前買好<a href="tickets/">熱門門票</a>和<a href="esim/">網卡 eSIM</a>，並填好 Visit Japan Web。</li>
  </ol>
  <ol lang="en">
    <li>Use the <a href="budget/">budget calculator</a> to set a total and pick your city and length of stay.</li>
    <li>Check real fares on <a href="flights/">flight search</a>; off-season weekdays are usually cheapest.</li>
    <li>Find a well-connected area on <a href="hotels/">hotel search</a> and pick a free-cancellation rate.</li>
    <li>If you're moving between cities, check whether a <a href="jr-pass/">JR Pass</a> pays off.</li>
    <li>Before you go, book <a href="tickets/">popular tickets</a> and an <a href="esim/">eSIM</a>, and fill in Visit Japan Web.</li>
  </ol>
</div>"""
    return dict(slug="", nav=("", ""), title_zh=SITE_ZH, title_en=SITE_EN,
                desc_zh="給台灣旅客的免費日本自由行工具：旅費試算、機票比價、訂房比價、JR Pass 划算試算、熱門門票與 eSIM。",
                desc_en="Free Japan trip tools for travellers from Taiwan: budget calculator, flight and hotel search, JR Pass calculator, tickets and eSIM.",
                body=f'<div class="tool-list">{cards}</div>{steps}', script="", in_nav=False)


def main():
    for p in PAGES:
        d = os.path.join(ROOT, p["slug"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(layout(p, "../"))
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(layout(home(), ""))
    today = date.today().isoformat()
    urls = [CONFIG["site_url"]] + [CONFIG["site_url"] + p["slug"] + "/" for p in PAGES]
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        f.writelines(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
        f.write("</urlset>\n")
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {CONFIG['site_url']}sitemap.xml\n")
    print("built", len(PAGES) + 1, "pages")


if __name__ == "__main__":
    main()
