# ─────────────────────────────────────────────
# Powered by Roaroic | Developer Channel: @roaroic0
# https://t.me/roaroic0
# ─────────────────────────────────────────────
from utils import get_size, is_subscribed, is_req_subscribed, group_setting_buttons, get_poster, get_posterx, temp, get_settings, save_group_settings, get_cap, imdb, is_check_admin, extract_request_content, log_error, clean_filename, generate_season_variations, clean_search_text
import tracemalloc
from fuzzywuzzy import process
from roaroicbot.util.file_properties import get_name, get_hash
from urllib.parse import quote_plus
import logging
import html
from database.ia_filterdb import Media, Media2, get_file_details, get_search_results, get_bad_files
from database.config_db import mdb
from pyrogram.errors import FloodWait, UserIsBlocked, MessageNotModified, PeerIdInvalid, ChatAdminRequired, UserNotParticipant
from pyrogram import Client, filters, enums
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, InputMediaPhoto, WebAppInfo
from info import *
from Script import script
from pyrogram.errors.exceptions.bad_request_400 import MediaEmpty, PhotoInvalidDimensions, WebpageMediaEmpty
from database.refer import referdb
from database.users_chats_db import db


async def _user_is_premium(user_id) -> bool:
    """Premium check that never raises (used for ad-free results)."""
    if not user_id:
        return False
    try:
        return await db.has_premium_access(user_id)
    except Exception:
        return False


def _sendall_btn(key, is_prem: bool):
    """'Send All' button. Shows a lock for non-premium users when SENDALL_PREMIUM_ONLY is on."""
    label = "📦 Sᴇɴᴅ Aʟʟ"
    if SENDALL_PREMIUM_ONLY and not is_prem:
        label = "🔒 Sᴇɴᴅ Aʟʟ"
    return InlineKeyboardButton(label, callback_data=f"sendfiles#{key}")


def _ad_btn(is_prem: bool):
    """'Remove Ads' button, hidden for Premium users (ad-free experience)."""
    if is_prem:
        return []
    return [InlineKeyboardButton("🚫 ʀᴇᴍᴏᴠᴇ ᴀᴅs", url=f"https://t.me/{temp.U_NAME}?start=premium")]

import asyncio
import re
import math
import random
import pytz
from datetime import datetime, timedelta
lock = asyncio.Lock()

logger = logging.getLogger(__name__)


# Per-user interface labels. Keep callback data unchanged so existing navigation remains compatible.
_UI_LABELS = {
 "en": {"add":"Aᴅᴅ Mᴇ Tᴏ Yᴏᴜʀ Gʀᴏᴜᴘ","channel":"Cʜᴀɴɴᴇʟ","group":"Gʀᴏᴜᴘ","help":"Hᴇʟᴘ","about":"Aʙᴏᴜᴛ Mᴇ","trending":"Tʀᴇɴᴅɪɴɢ","premium":"Pʀᴇᴍɪᴜᴍ","language":"Lᴀɴɢᴜᴀɢᴇ","admin":"ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ","home":"ʙᴀᴄᴋ ᴛᴏ ʜᴏᴍᴇ","back":"ʙᴀᴄᴋ","chat":"ᴄʜᴀᴛ ᴡɪᴛʜ ᴀᴅᴍɪɴ","disclaimer":"ᴅɪꜱᴄʟᴀɪᴍᴇʀ","source":"sᴏᴜʀᴄᴇ","donation":"ᴅᴏɴᴀᴛɪᴏɴ","buy":"ʙᴜʏ ᴘʀᴇᴍɪᴜᴍ","refer":"ʀᴇꜰᴇʀ ғʀɪᴇɴᴅs","trial":"ꜰʀᴇᴇ ᴛʀɪᴀʟ","quality":"ǫᴜᴀʟɪᴛʏ","audio":"ʟᴀɴɢᴜᴀɢᴇ","season":"sᴇᴀsᴏɴ","files":"ʙᴀᴄᴋ ᴛᴏ ꜰɪʟᴇs","select_quality":"sᴇʟᴇᴄᴛ ǫᴜᴀʟɪᴛʏ","select_language":"sᴇʟᴇᴄᴛ ʟᴀɴɢᴜᴀɢᴇ","select_season":"sᴇʟᴇᴄᴛ sᴇᴀsᴏɴ","sendall":"sᴇɴᴅ ᴀʟʟ","remove_ads":"ʀᴇᴍᴏᴠᴇ ᴀᴅs","page":"ᴘᴀɢᴇ","next":"ɴᴇxᴛ", "star":"sᴛᴀʀ"},
 "hi": {"add":"ग्रुप में जोड़ें","channel":"चैनल","group":"ग्रुप","help":"मदद","about":"मेरे बारे में","trending":"ट्रेंडिंग","premium":"प्रीमियम","language":"भाषा","admin":"एडमिन पैनल","home":"होम पर वापस","back":"वापस","chat":"एडमिन से बात करें","disclaimer":"अस्वीकरण","source":"सोर्स","donation":"दान","buy":"प्रीमियम खरीदें","refer":"दोस्तों को बुलाएं","trial":"फ्री ट्रायल","quality":"क्वालिटी","audio":"भाषा","season":"सीज़न","files":"फाइलों पर वापस","select_quality":"क्वालिटी चुनें","select_language":"भाषा चुनें","select_season":"सीज़न चुनें","sendall":"सभी फाइलें","remove_ads":"विज्ञापन हटाएं","page":"पेज","next":"आगे", "star":"स्टार"},
 "hl": {"add":"GROUP ME ADD KARO","channel":"CHANNEL","group":"GROUP","help":"HELP","about":"ABOUT ME","trending":"TRENDING","premium":"PREMIUM","language":"LANGUAGE","admin":"ADMIN PANEL","home":"HOME PAR WAPAS","back":"BACK","chat":"ADMIN SE CHAT","disclaimer":"DISCLAIMER","source":"SOURCE","donation":"DONATION","buy":"BUY PREMIUM","refer":"FRIENDS KO REFER KARO","trial":"FREE TRIAL","quality":"QUALITY","audio":"LANGUAGE","season":"SEASON","files":"FILES PAR WAPAS","select_quality":"QUALITY CHOOSE KARO","select_language":"LANGUAGE CHOOSE KARO","select_season":"SEASON CHOOSE KARO","sendall":"SEND ALL","remove_ads":"REMOVE ADS","page":"PAGE","next":"NEXT", "star":"STAR"},
 "ta": {"add":"குழுவில் சேர்க்கவும்","channel":"சேனல்","group":"குழு","help":"உதவி","about":"என்னைப் பற்றி","trending":"டிரெண்டிங்","premium":"பிரீமியம்","language":"மொழி","admin":"நிர்வாகம்","home":"முகப்புக்குத் திரும்பு","back":"பின்","chat":"நிர்வாகியுடன் பேசு","disclaimer":"மறுப்பு","source":"மூலம்","donation":"நன்கொடை","buy":"பிரீமியம் வாங்கு","refer":"நண்பர்களை அழை","trial":"இலவச சோதனை","quality":"தரம்","audio":"மொழி","season":"சீசன்","files":"கோப்புகளுக்குத் திரும்பு","select_quality":"தரத்தைத் தேர்வு செய்","select_language":"மொழியைத் தேர்வு செய்","select_season":"சீசனைத் தேர்வு செய்","sendall":"அனைத்தையும் அனுப்பு","remove_ads":"விளம்பரங்களை நீக்கு","page":"பக்கம்","next":"அடுத்து", "star":"நட்சத்திரம்"},
 "te": {"add":"గ్రూప్‌లో చేర్చండి","channel":"ఛానల్","group":"గ్రూప్","help":"సహాయం","about":"నా గురించి","trending":"ట్రెండింగ్","premium":"ప్రీమియం","language":"భాష","admin":"అడ్మిన్ ప్యానెల్","home":"హోమ్‌కు తిరిగి","back":"వెనుకకు","chat":"అడ్మిన్‌తో చాట్","disclaimer":"నిరాకరణ","source":"మూలం","donation":"విరాళం","buy":"ప్రీమియం కొనండి","refer":"స్నేహితులను ఆహ్వానించండి","trial":"ఉచిత ట్రయల్","quality":"నాణ్యత","audio":"భాష","season":"సీజన్","files":"ఫైళ్లకు తిరిగి","select_quality":"నాణ్యత ఎంచుకోండి","select_language":"భాష ఎంచుకోండి","select_season":"సీజన్ ఎంచుకోండి","sendall":"అన్నీ పంపండి","remove_ads":"ప్రకటనలు తొలగించండి","page":"పేజీ","next":"తర్వాత", "star":"స్టార్"},
 "kn": {"add":"ಗುಂಪಿಗೆ ಸೇರಿಸಿ","channel":"ಚಾನೆಲ್","group":"ಗುಂಪು","help":"ಸಹಾಯ","about":"ನನ್ನ ಬಗ್ಗೆ","trending":"ಟ್ರೆಂಡಿಂಗ್","premium":"ಪ್ರೀಮಿಯಂ","language":"ಭಾಷೆ","admin":"ನಿರ್ವಾಹಕ ಫಲಕ","home":"ಮುಖಪುಟಕ್ಕೆ ಹಿಂತಿರುಗಿ","back":"ಹಿಂದೆ","chat":"ನಿರ್ವಾಹಕರೊಂದಿಗೆ ಚಾಟ್","disclaimer":"ಹಕ್ಕು ನಿರಾಕರಣೆ","source":"ಮೂಲ","donation":"ದೇಣಿಗೆ","buy":"ಪ್ರೀಮಿಯಂ ಖರೀದಿಸಿ","refer":"ಸ್ನೇಹಿತರನ್ನು ಆಹ್ವಾನಿಸಿ","trial":"ಉಚಿತ ಪ್ರಯೋಗ","quality":"ಗುಣಮಟ್ಟ","audio":"ಭಾಷೆ","season":"ಸೀಸನ್","files":"ಫೈಲ್‌ಗಳಿಗೆ ಹಿಂತಿರುಗಿ","select_quality":"ಗುಣಮಟ್ಟ ಆಯ್ಕೆಮಾಡಿ","select_language":"ಭಾಷೆ ಆಯ್ಕೆಮಾಡಿ","select_season":"ಸೀಸನ್ ಆಯ್ಕೆಮಾಡಿ","sendall":"ಎಲ್ಲವನ್ನೂ ಕಳುಹಿಸಿ","remove_ads":"ಜಾಹೀರಾತು ತೆಗೆದುಹಾಕಿ","page":"ಪುಟ","next":"ಮುಂದೆ", "star":"ಸ್ಟಾರ್"},
 "ml": {"add":"ഗ്രൂപ്പിൽ ചേർക്കുക","channel":"ചാനൽ","group":"ഗ്രൂപ്പ്","help":"സഹായം","about":"എന്നെക്കുറിച്ച്","trending":"ട്രെൻഡിംഗ്","premium":"പ്രീമിയം","language":"ഭാഷ","admin":"അഡ്മിൻ പാനൽ","home":"ഹോമിലേക്ക് മടങ്ങുക","back":"തിരികെ","chat":"അഡ്മിനുമായി സംസാരിക്കുക","disclaimer":"നിരാകരണം","source":"ഉറവിടം","donation":"സംഭാവന","buy":"പ്രീമിയം വാങ്ങുക","refer":"സുഹൃത്തുക്കളെ ക്ഷണിക്കുക","trial":"സൗജന്യ പരീക്ഷണം","quality":"ഗുണനിലവാരം","audio":"ഭാഷ","season":"സീസൺ","files":"ഫയലുകളിലേക്ക് മടങ്ങുക","select_quality":"ഗുണനിലവാരം തിരഞ്ഞെടുക്കുക","select_language":"ഭാഷ തിരഞ്ഞെടുക്കുക","select_season":"സീസൺ തിരഞ്ഞെടുക്കുക","sendall":"എല്ലാം അയയ്ക്കുക","remove_ads":"പരസ്യങ്ങൾ നീക്കുക","page":"പേജ്","next":"അടുത്തത്", "star":"സ്റ്റാർ"},
 "bn": {"add":"গ্রুপে যোগ করুন","channel":"চ্যানেল","group":"গ্রুপ","help":"সাহায্য","about":"আমার সম্পর্কে","trending":"ট্রেন্ডিং","premium":"প্রিমিয়াম","language":"ভাষা","admin":"অ্যাডমিন প্যানেল","home":"হোমে ফিরে যান","back":"ফিরে যান","chat":"অ্যাডমিনের সাথে কথা বলুন","disclaimer":"দাবিত্যাগ","source":"সোর্স","donation":"অনুদান","buy":"প্রিমিয়াম কিনুন","refer":"বন্ধুদের আমন্ত্রণ","trial":"ফ্রি ট্রায়াল","quality":"কোয়ালিটি","audio":"ভাষা","season":"সিজন","files":"ফাইলে ফিরে যান","select_quality":"কোয়ালিটি নির্বাচন করুন","select_language":"ভাষা নির্বাচন করুন","select_season":"সিজন নির্বাচন করুন","sendall":"সব পাঠান","remove_ads":"বিজ্ঞাপন সরান","page":"পৃষ্ঠা","next":"পরবর্তী", "star":"স্টার"},
 "mr": {"add":"ग्रुपमध्ये जोडा","channel":"चॅनेल","group":"ग्रुप","help":"मदत","about":"माझ्याबद्दल","trending":"ट्रेंडिंग","premium":"प्रीमियम","language":"भाषा","admin":"ॲडमिन पॅनेल","home":"होमवर परत","back":"मागे","chat":"ॲडमिनशी बोला","disclaimer":"अस्वीकरण","source":"सोर्स","donation":"देणगी","buy":"प्रीमियम खरेदी करा","refer":"मित्रांना आमंत्रित करा","trial":"मोफत ट्रायल","quality":"क्वालिटी","audio":"भाषा","season":"सीझन","files":"फाइल्सवर परत","select_quality":"क्वालिटी निवडा","select_language":"भाषा निवडा","select_season":"सीझन निवडा","sendall":"सर्व पाठवा","remove_ads":"जाहिराती काढा","page":"पान","next":"पुढे", "star":"स्टार"},
 "gu": {"add":"ગ્રુપમાં ઉમેરો","channel":"ચેનલ","group":"ગ્રુપ","help":"મદદ","about":"મારા વિશે","trending":"ટ્રેન્ડિંગ","premium":"પ્રીમિયમ","language":"ભાષા","admin":"એડમિન પેનલ","home":"હોમ પર પાછા","back":"પાછા","chat":"એડમિન સાથે વાત કરો","disclaimer":"અસ્વીકરણ","source":"સોર્સ","donation":"દાન","buy":"પ્રીમિયમ ખરીદો","refer":"મિત્રોને આમંત્રિત કરો","trial":"મફત ટ્રાયલ","quality":"ક્વોલિટી","audio":"ભાષા","season":"સીઝન","files":"ફાઇલો પર પાછા","select_quality":"ક્વોલિટી પસંદ કરો","select_language":"ભાષા પસંદ કરો","select_season":"સીઝન પસંદ કરો","sendall":"બધું મોકલો","remove_ads":"જાહેરાતો દૂર કરો","page":"પેજ","next":"આગળ", "star":"સ્ટાર"},
 "pa": {"add":"ਗਰੁੱਪ ਵਿੱਚ ਸ਼ਾਮਲ ਕਰੋ","channel":"ਚੈਨਲ","group":"ਗਰੁੱਪ","help":"ਮਦਦ","about":"ਮੇਰੇ ਬਾਰੇ","trending":"ਟ੍ਰੈਂਡਿੰਗ","premium":"ਪ੍ਰੀਮੀਅਮ","language":"ਭਾਸ਼ਾ","admin":"ਐਡਮਿਨ ਪੈਨਲ","home":"ਹੋਮ ਤੇ ਵਾਪਸ","back":"ਵਾਪਸ","chat":"ਐਡਮਿਨ ਨਾਲ ਗੱਲ ਕਰੋ","disclaimer":"ਬੇਦਾਅਵਾ","source":"ਸਰੋਤ","donation":"ਦਾਨ","buy":"ਪ੍ਰੀਮੀਅਮ ਖਰੀਦੋ","refer":"ਦੋਸਤਾਂ ਨੂੰ ਸੱਦਾ ਦਿਓ","trial":"ਮੁਫ਼ਤ ਟ੍ਰਾਇਲ","quality":"ਕੁਆਲਿਟੀ","audio":"ਭਾਸ਼ਾ","season":"ਸੀਜ਼ਨ","files":"ਫਾਈਲਾਂ ਤੇ ਵਾਪਸ","select_quality":"ਕੁਆਲਿਟੀ ਚੁਣੋ","select_language":"ਭਾਸ਼ਾ ਚੁਣੋ","select_season":"ਸੀਜ਼ਨ ਚੁਣੋ","sendall":"ਸਭ ਭੇਜੋ","remove_ads":"ਇਸ਼ਤਿਹਾਰ ਹਟਾਓ","page":"ਪੰਨਾ","next":"ਅੱਗੇ", "star":"ਸਟਾਰ"},
 "ur": {"add":"گروپ میں شامل کریں","channel":"چینل","group":"گروپ","help":"مدد","about":"میرے بارے میں","trending":"ٹرینڈنگ","premium":"پریمیم","language":"زبان","admin":"ایڈمن پینل","home":"ہوم پر واپس","back":"واپس","chat":"ایڈمن سے بات کریں","disclaimer":"دستبرداری","source":"ماخذ","donation":"عطیہ","buy":"پریمیم خریدیں","refer":"دوستوں کو مدعو کریں","trial":"مفت آزمائش","quality":"کوالٹی","audio":"زبان","season":"سیزن","files":"فائلوں پر واپس","select_quality":"کوالٹی منتخب کریں","select_language":"زبان منتخب کریں","select_season":"سیزن منتخب کریں","sendall":"سب بھیجیں","remove_ads":"اشتہارات ہٹائیں","page":"صفحہ","next":"اگلا", "star":"اسٹار"},
 "as": {"add":"গ্ৰুপত যোগ কৰক","channel":"চেনেল","group":"গ্ৰুপ","help":"সহায়","about":"মোৰ বিষয়ে","trending":"ট্ৰেণ্ডিং","premium":"প্ৰিমিয়াম","language":"ভাষা","admin":"এডমিন পেনেল","home":"হোমলৈ উভতি যাওক","back":"উভতি","chat":"এডমিনৰ সৈতে কথা পাতক","disclaimer":"অস্বীকাৰ","source":"উৎস","donation":"দান","buy":"প্ৰিমিয়াম কিনক","refer":"বন্ধুক আমন্ত্ৰণ","trial":"বিনামূলীয়া ট্ৰায়েল","quality":"গুণগত মান","audio":"ভাষা","season":"ছিজন","files":"ফাইললৈ উভতি","select_quality":"গুণগত মান বাছক","select_language":"ভাষা বাছক","select_season":"ছিজন বাছক","sendall":"সকলো পঠিয়াওক","remove_ads":"বিজ্ঞাপন আঁতৰাওক","page":"পৃষ্ঠা","next":"পৰৱৰ্তী", "star":"ষ্টাৰ"},
 "ne": {"add":"समूहमा थप्नुहोस्","channel":"च्यानल","group":"समूह","help":"मद्दत","about":"मेरो बारेमा","trending":"ट्रेन्डिङ","premium":"प्रिमियम","language":"भाषा","admin":"एडमिन प्यानल","home":"होममा फर्कनुहोस्","back":"पछाडि","chat":"एडमिनसँग कुरा गर्नुहोस्","disclaimer":"अस्वीकरण","source":"स्रोत","donation":"दान","buy":"प्रिमियम किन्नुहोस्","refer":"साथीहरूलाई बोलाउनुहोस्","trial":"निःशुल्क परीक्षण","quality":"गुणस्तर","audio":"भाषा","season":"सिजन","files":"फाइलमा फर्कनुहोस्","select_quality":"गुणस्तर छान्नुहोस्","select_language":"भाषा छान्नुहोस्","select_season":"सिजन छान्नुहोस्","sendall":"सबै पठाउनुहोस्","remove_ads":"विज्ञापन हटाउनुहोस्","page":"पृष्ठ","next":"अर्को", "star":"स्टार"}
}

_EXTRA_UI_LABELS = {
 "en":{"update_channel":"ᴜᴘᴅᴀᴛᴇ ᴄʜᴀɴɴᴇʟ","main_channel":"ᴍᴀɪɴ ᴄʜᴀɴɴᴇʟ","movie_group":"ᴍᴏᴠɪᴇ ɢʀᴏᴜᴘ","search_group":"sᴇᴀʀᴄʜ ɢʀᴏᴜᴘ","upi":"ᴜᴘɪ","send_payment":"sᴇɴᴅ ᴘᴀʏᴍᴇɴᴛ sᴄʀᴇᴇɴsʜᴏᴛ","admin":"ᴀᴅᴍɪɴ"},
 "hi":{"update_channel":"अपडेट चैनल","main_channel":"मुख्य चैनल","movie_group":"मूवी ग्रुप","search_group":"सर्च ग्रुप","upi":"यूपीआई","send_payment":"पेमेंट स्क्रीनशॉट भेजें","admin":"एडमिन"},
 "hl":{"update_channel":"UPDATE CHANNEL","main_channel":"MAIN CHANNEL","movie_group":"MOVIE GROUP","search_group":"SEARCH GROUP","upi":"UPI","send_payment":"PAYMENT SCREENSHOT BHEJO","admin":"ADMIN"},
 "ta":{"update_channel":"புதுப்பிப்பு சேனல்","main_channel":"முக்கிய சேனல்","movie_group":"திரைப்படக் குழு","search_group":"தேடல் குழு","upi":"யூபிஐ","send_payment":"பணம் செலுத்திய ஸ்கிரீன்ஷாட்டை அனுப்பவும்","admin":"நிர்வாகி"},
 "te":{"update_channel":"అప్‌డేట్ ఛానల్","main_channel":"ప్రధాన ఛానల్","movie_group":"సినిమా గ్రూప్","search_group":"సెర్చ్ గ్రూప్","upi":"యూపీఐ","send_payment":"చెల్లింపు స్క్రీన్‌షాట్ పంపండి","admin":"అడ్మిన్"},
 "kn":{"update_channel":"ಅಪ್‌ಡೇಟ್ ಚಾನೆಲ್","main_channel":"ಮುಖ್ಯ ಚಾನೆಲ್","movie_group":"ಚಲನಚಿತ್ರ ಗುಂಪು","search_group":"ಹುಡುಕಾಟ ಗುಂಪು","upi":"ಯುಪಿಐ","send_payment":"ಪಾವತಿ ಸ್ಕ್ರೀನ್‌ಶಾಟ್ ಕಳುಹಿಸಿ","admin":"ನಿರ್ವಾಹಕ"},
 "ml":{"update_channel":"അപ്‌ഡേറ്റ് ചാനൽ","main_channel":"പ്രധാന ചാനൽ","movie_group":"സിനിമാ ഗ്രൂപ്പ്","search_group":"തിരയൽ ഗ്രൂപ്പ്","upi":"യുപിഐ","send_payment":"പേയ്മെന്റ് സ്ക്രീൻഷോട്ട് അയയ്ക്കുക","admin":"അഡ്മിൻ"},
 "bn":{"update_channel":"আপডেট চ্যানেল","main_channel":"মূল চ্যানেল","movie_group":"মুভি গ্রুপ","search_group":"সার্চ গ্রুপ","upi":"ইউপিআই","send_payment":"পেমেন্ট স্ক্রিনশট পাঠান","admin":"অ্যাডমিন"},
 "mr":{"update_channel":"अपडेट चॅनेल","main_channel":"मुख्य चॅनेल","movie_group":"मूव्ही ग्रुप","search_group":"सर्च ग्रुप","upi":"यूपीआय","send_payment":"पेमेंट स्क्रीनशॉट पाठवा","admin":"ॲडमिन"},
 "gu":{"update_channel":"અપડેટ ચેનલ","main_channel":"મુખ્ય ચેનલ","movie_group":"મૂવી ગ્રુપ","search_group":"સર્ચ ગ્રુપ","upi":"યુપીઆઈ","send_payment":"પેમેન્ટ સ્ક્રીનશોટ મોકલો","admin":"એડમિન"},
 "pa":{"update_channel":"ਅੱਪਡੇਟ ਚੈਨਲ","main_channel":"ਮੁੱਖ ਚੈਨਲ","movie_group":"ਮੂਵੀ ਗਰੁੱਪ","search_group":"ਖੋਜ ਗਰੁੱਪ","upi":"ਯੂਪੀਆਈ","send_payment":"ਭੁਗਤਾਨ ਸਕ੍ਰੀਨਸ਼ਾਟ ਭੇਜੋ","admin":"ਐਡਮਿਨ"},
 "ur":{"update_channel":"اپ ڈیٹ چینل","main_channel":"مرکزی چینل","movie_group":"مووی گروپ","search_group":"سرچ گروپ","upi":"یو پی آئی","send_payment":"ادائیگی کا اسکرین شاٹ بھیجیں","admin":"ایڈمن"},
 "as":{"update_channel":"আপডেট চেনেল","main_channel":"মুখ্য চেনেল","movie_group":"চলচ্চিত্ৰ গ্ৰুপ","search_group":"সন্ধান গ্ৰুপ","upi":"ইউপিআই","send_payment":"পেমেণ্টৰ স্ক্ৰীণশ্বট পঠিয়াওক","admin":"এডমিন"},
 "ne":{"update_channel":"अपडेट च्यानल","main_channel":"मुख्य च्यानल","movie_group":"चलचित्र समूह","search_group":"खोज समूह","upi":"यूपीआई","send_payment":"भुक्तानी स्क्रिनसट पठाउनुहोस्","admin":"एडमिन"}
}

async def _ui_label(user_id, key):
    try:
        code = await db.get_language(user_id) or "en"
    except Exception:
        code = "en"
    return _EXTRA_UI_LABELS.get(code, _EXTRA_UI_LABELS["en"]).get(key, _UI_LABELS.get(code, _UI_LABELS["en"]).get(key, key.upper()))

logger.setLevel(logging.ERROR)

tracemalloc.start()


TIMEZONE = "Asia/Kolkata"
BUTTON = {}
BUTTONS = {}
FRESH = {}
BUTTONS0 = {}
BUTTONS1 = {}
BUTTONS2 = {}
SPELL_CHECK = {}


@Client.on_message(filters.group & filters.text & filters.incoming)
async def give_filter(client, message):
    if EMOJI_MODE:
        try:
            await message.react(emoji=random.choice(REACTIONS), big=True)
        except Exception:
            await message.react(emoji="⚡️", big=True)
    await mdb.update_top_messages(message.from_user.id, message.text)
    if message.chat.id != SUPPORT_CHAT_ID:
        settings = await get_settings(message.chat.id)
        try:
            if settings['auto_ffilter']:
                if re.search(r'https?://\S+|www\.\S+|t\.me/\S+', message.text):
                    if await is_check_admin(client, message.chat.id, message.from_user.id):
                        return
                    return await message.delete()
                await auto_filter(client, message)
        except KeyError:
            pass
    else:
        search = message.text
        _, _, total_results = await get_search_results(chat_id=message.chat.id, query=search.lower(), offset=0, filter=True)
        if total_results == 0:
            return
        await message.reply_text(
            f"<b>Hᴇʏ {message.from_user.mention},\n\n"
            f"ʏᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ɪꜱ ᴀʟʀᴇᴀᴅʏ ᴀᴠᴀɪʟᴀʙʟᴇ ✅\n\n"
            f"📂 ꜰɪʟᴇꜱ ꜰᴏᴜɴᴅ : {str(total_results)}\n"
            f"🔍 ꜱᴇᴀʀᴄʜ :</b> <code>{search}</code>\n\n"
            f"<b>‼️ ᴛʜɪs ɪs ᴀ <u>sᴜᴘᴘᴏʀᴛ ɢʀᴏᴜᴘ</u> sᴏ ᴛʜᴀᴛ ʏᴏᴜ ᴄᴀɴ'ᴛ ɢᴇᴛ ғɪʟᴇs ғʀᴏᴍ ʜᴇʀᴇ...\n\n"
            f"📝 ꜱᴇᴀʀᴄʜ ʜᴇʀᴇ : 👇</b>",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("🔍 ᴊᴏɪɴ & sᴇᴀʀᴄʜ ʜᴇʀᴇ", url=GRP_LNK)]])
        )


@Client.on_message(filters.private & filters.text & filters.incoming & ~filters.regex(r"^/"))
async def pm_text(bot, message):
    bot_id = bot.me.id
    content = message.text
    user = message.from_user.first_name
    user_id = message.from_user.id
    if EMOJI_MODE:
        try:
            await message.react(emoji=random.choice(REACTIONS), big=True)
        except Exception:
            await message.react(emoji="⚡️", big=True)
    if content.startswith(("#")):
        return
    try:
        await mdb.update_top_messages(user_id, content)
        pm_search = await db.pm_search_status(bot_id)
        if pm_search:
            await auto_filter(bot, message)
        else:
            await message.reply_text(
                text=(
                    f"<b>🙋 ʜᴇʏ {user} 😍 ,\n\n"
                    "𝒀𝒐𝒖 𝒄𝒂𝒏 𝒔𝒆𝒂𝒓𝒄𝒉 𝒇𝒐𝒓 𝒎𝒐𝒗𝒊𝒆𝒔 𝒐𝒏𝒍𝒚 𝒐𝒏 𝒐𝒖𝒓 𝑴𝒐𝒗𝒊𝒆 𝑮𝒓𝒐𝒖𝒑. 𝒀𝒐𝒖 𝒂𝒓𝒆 𝒏𝒐𝒕 𝒂𝒍𝒍𝒐𝒘𝒆𝒅 𝒕𝒐 𝒔𝒆𝒂𝒓𝒄𝒉 𝒇𝒐𝒓 𝒎𝒐𝒗𝒊𝒆𝒔 𝒐𝒏 𝑫𝒊𝒓𝒆𝒄𝒕 𝑩𝒐𝒕. 𝑷𝒍𝒆𝒂𝒔𝒆 𝒋𝒐𝒊𝒏 𝒐𝒖𝒓 𝒎𝒐𝒗𝒊𝒆 𝒈𝒓𝒐𝒖𝒑 𝒃𝒚 𝒄𝒍𝒊𝒄𝒌𝒊𝒏𝒈 𝒐𝒏 𝒕𝒉𝒆  𝑹𝑬𝑸𝑼𝑬𝑺𝑻 𝑯𝑬𝑹𝑬 𝒃𝒖𝒕𝒕𝒐𝒏 𝒈𝒊𝒗𝒆𝒏 𝒃𝒆𝒍𝒐𝒘 𝒂𝒏𝒅 𝒔𝒆𝒂𝒓𝒄𝒉 𝒚𝒐𝒖𝒓 𝒇𝒂𝒗𝒐𝒓𝒊𝒕𝒆 𝒎𝒐𝒗𝒊𝒆 𝒕𝒉𝒆𝒓𝒆 👇\n\n"
                    "<blockquote>"
                    "आप केवल हमारे 𝑴𝒐𝒗𝒊𝒆 𝑮𝒓𝒐𝒖𝒑 पर ही 𝑴𝒐𝒗𝒊𝒆 𝑺𝒆𝒂𝒓𝒄𝒉 कर सकते हो । "
                    "आपको 𝑫𝒊𝒓𝒆𝒄𝒕 𝑩𝒐𝒕 पर 𝑴𝒐𝒗𝒊𝒆 𝑺𝒆𝒂𝒓𝒄𝒉 करने की 𝑷𝒆𝒓𝒎𝒊𝒔𝒔𝒊𝒐𝒏 नहीं है कृपया नीचे दिए गए 𝑹𝑬𝑸𝑼𝑬𝑺𝑻 𝑯𝑬𝑹𝑬 वाले 𝑩𝒖𝒕𝒕𝒐𝒏 पर क्लिक करके हमारे 𝑴𝒐𝒗𝒊𝒆 𝑮𝒓𝒐𝒖𝒑 को 𝑱𝒐𝒊𝒏 करें और वहां पर अपनी मनपसंद 𝑴𝒐𝒗𝒊𝒆 𝑺𝒆𝒂𝒓𝒄𝒉 सर्च करें ।"
                    "</blockquote></b>"
                ), reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📝 ʀᴇǫᴜᴇsᴛ ʜᴇʀᴇ", url=GRP_LNK)]]))
            await bot.send_message(chat_id=LOG_CHANNEL,
                                   text=(
                                       f"<b>#𝐏𝐌_𝐌𝐒𝐆\n\n"
                                       f"👤 Nᴀᴍᴇ : {user}\n"
                                       f"🆔 ID : {user_id}\n"
                                       f"💬 Mᴇssᴀɢᴇ : {content}</b>"
                                   )
                                   )
    except Exception:
        pass


@Client.on_callback_query(filters.regex(r"^reffff"))
async def refercall(bot, query):
    btn = [[
        InlineKeyboardButton(
            await _ui_label(query.from_user.id, 'refer'), url=f'https://telegram.me/share/url?url=https://t.me/{bot.me.username}?start=reff_{query.from_user.id}&text=Hello%21%20Experience%20a%20bot%20that%20offers%20a%20vast%20library%20of%20unlimited%20movies%20and%20series.%20%F0%9F%98%83'),
        InlineKeyboardButton(
            f'⏳ {referdb.get_refer_points(query.from_user.id)}', callback_data='ref_point'),
        InlineKeyboardButton('⇋ ' + await _ui_label(query.from_user.id, 'back') + ' ⇋', callback_data='premium_info')
    ]]
    reply_markup = InlineKeyboardMarkup(btn)
    try:
        await bot.edit_message_media(
            query.message.chat.id,
            query.message.id,
            InputMediaPhoto("https://graph.org/file/1a2e64aee3d4d10edd930.jpg")
        )
    except Exception as e:    
        pass
    await query.message.edit_text(
        text=f'Hay Your refer link:\n\nhttps://t.me/{bot.me.username}?start=reff_{query.from_user.id}\n\nShare this link with your friends, Each time they join,  you will get 10 refferal points and after 100 points you will get 1 month premium subscription.',
        reply_markup=reply_markup,
        parse_mode=enums.ParseMode.HTML
    )
    await query.answer()

@Client.on_callback_query(filters.regex(r"^next"))
async def next_page(bot, query):
    is_prem = await _user_is_premium(query.from_user.id)
    ident, req, key, offset = query.data.split("_")
    curr_time = datetime.now(pytz.timezone('Asia/Kolkata')).time()
    if int(req) not in [query.from_user.id, 0]:
        return await query.answer(script.ALRT_TXT.format(query.from_user.first_name), show_alert=True)
    try:
        offset = int(offset)
    except:
        offset = 0
    if BUTTONS.get(key) != None:
        search = BUTTONS.get(key)
    else:
        search = FRESH.get(key)
    if not search:
        await query.answer(script.OLD_ALRT_TXT.format(query.from_user.first_name), show_alert=True)
        return
    files, n_offset, total = await get_search_results(query.message.chat.id, search, offset=offset, filter=True)
    try:
        n_offset = int(n_offset)
    except:
        n_offset = 0

    if not files:
        return
    temp.GETALL[key] = files
    temp.SHORT[query.from_user.id] = query.message.chat.id
    settings = await get_settings(query.message.chat.id)
    if settings.get('button'):
        btn = [
            [
                InlineKeyboardButton(text=f"🎬 [{get_size(file.file_size)}] " + clean_filename(
                    file.file_name), callback_data=f'file#{file.file_id}'),
            ]
            for file in files
        ]
        btn.insert(0,
                   [
                       InlineKeyboardButton(
                           f"🎬 {await _ui_label(message.from_user.id, 'quality')}", callback_data=f"qualities#{key}"),
                       InlineKeyboardButton(
                           f"🌐 {await _ui_label(message.from_user.id, 'audio')}", callback_data=f"languages#{key}"),
                       InlineKeyboardButton(
                           f"📺 {await _ui_label(message.from_user.id, 'season')}",  callback_data=f"seasons#{key}")
                   ]
                   )
        btn.insert(0,
                   [
                       *_ad_btn(is_prem),
                       _sendall_btn(key, is_prem)

                   ]
                   )

    else:
        btn = []
        btn.insert(0,
                   [
                       InlineKeyboardButton(
                           f"🎬 {await _ui_label(message.from_user.id, 'quality')}", callback_data=f"qualities#{key}"),
                       InlineKeyboardButton(
                           f"🌐 {await _ui_label(message.from_user.id, 'audio')}", callback_data=f"languages#{key}"),
                       InlineKeyboardButton(
                           f"📺 {await _ui_label(message.from_user.id, 'season')}",  callback_data=f"seasons#{key}")
                   ]
                   )
        btn.insert(0, [
            *_ad_btn(is_prem),
            _sendall_btn(key, is_prem)
        ])
    if ULTRA_FAST_MODE:
        if 0 < offset <= 10:
            off_set = 0
        elif offset == 0:
            off_set = None
        else:
            off_set = offset - 10
        if n_offset == 0:
            btn.append(
                [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ", callback_data=f"next_{req}_{key}_{off_set}"), InlineKeyboardButton(f"📑 {math.ceil(int(offset)/10)+1} / {max(math.ceil(int(total)/10), 1)}", callback_data="pages")]
            )
        elif off_set is None:
            btn.append([InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(f"📑 {math.ceil(int(offset)/10)+1} / {max(math.ceil(int(total)/10), 1)}", callback_data="pages"), InlineKeyboardButton(f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{n_offset}")])
        else:
            btn.append(
                [
                    InlineKeyboardButton("⬅️ ʙᴀᴄᴋ", callback_data=f"next_{req}_{key}_{off_set}"),
                    InlineKeyboardButton(f"📑 {math.ceil(int(offset)/10)+1} / {max(math.ceil(int(total)/10), 1)}", callback_data="pages"),
                    InlineKeyboardButton(f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{n_offset}")
                ],
            )
    else:
        try:
            if settings['max_btn']:
                if 0 < offset <= 10:
                    off_set = 0
                elif offset == 0:
                    off_set = None
                else:
                    off_set = offset - 10
                if n_offset == 0:
                    btn.append([InlineKeyboardButton("⬅️ ʙᴀᴄᴋ", callback_data=f"next_{req}_{key}_{off_set}"), InlineKeyboardButton(
                        f"📑 {math.ceil(int(offset)/10)+1} / {math.ceil(total/10)}", callback_data="pages")])
                elif off_set is None:
                    btn.append([InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                        f"📑 {math.ceil(int(offset)/10)+1} / {math.ceil(total/10)}", callback_data="pages"), InlineKeyboardButton(f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{n_offset}")])
                else:
                    btn.append(
                        [
                            InlineKeyboardButton(
                                "⬅️ ʙᴀᴄᴋ", callback_data=f"next_{req}_{key}_{off_set}"),
                            InlineKeyboardButton(
                                f"📑 {math.ceil(int(offset)/10)+1} / {math.ceil(total/10)}", callback_data="pages"),
                            InlineKeyboardButton(
                                f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{n_offset}")
                        ],
                    )
            else:
                if 0 < offset <= int(MAX_B_TN):
                    off_set = 0
                elif offset == 0:
                    off_set = None
                else:
                    off_set = offset - int(MAX_B_TN)
                if n_offset == 0:
                    btn.append([InlineKeyboardButton("⬅️ ʙᴀᴄᴋ", callback_data=f"next_{req}_{key}_{off_set}"), InlineKeyboardButton(
                        f"📑 {math.ceil(int(offset)/int(MAX_B_TN))+1} / {math.ceil(total/int(MAX_B_TN))}", callback_data="pages")])
                elif off_set is None:
                    btn.append([InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                        f"📑 {math.ceil(int(offset)/int(MAX_B_TN))+1} / {math.ceil(total/int(MAX_B_TN))}", callback_data="pages"), InlineKeyboardButton(f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{n_offset}")])
                else:
                    btn.append(
                        [
                            InlineKeyboardButton(
                                "⬅️ ʙᴀᴄᴋ", callback_data=f"next_{req}_{key}_{off_set}"),
                            InlineKeyboardButton(
                                f"📑 {math.ceil(int(offset)/int(MAX_B_TN))+1} / {math.ceil(total/int(MAX_B_TN))}", callback_data="pages"),
                            InlineKeyboardButton(
                                f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{n_offset}")
                        ],
                    )
        except KeyError:
            await save_group_settings(query.message.chat.id, 'max_btn', True)
            if 0 < offset <= 10:
                off_set = 0
            elif offset == 0:
                off_set = None
            else:
                off_set = offset - 10
            if n_offset == 0:
                btn.append(
                    [InlineKeyboardButton("⬅️ ʙᴀᴄᴋ", callback_data=f"next_{req}_{key}_{off_set}"), InlineKeyboardButton(
                        f"📑 {math.ceil(int(offset)/10)+1} / {math.ceil(total/10)}", callback_data="pages")]
                )
            elif off_set is None:
                btn.append([InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                    f"📑 {math.ceil(int(offset)/10)+1} / {math.ceil(total/10)}", callback_data="pages"), InlineKeyboardButton(f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{n_offset}")])
            else:
                btn.append(
                    [
                        InlineKeyboardButton(
                            "⬅️ ʙᴀᴄᴋ", callback_data=f"next_{req}_{key}_{off_set}"),
                        InlineKeyboardButton(
                            f"📑 {math.ceil(int(offset)/10)+1} / {math.ceil(total/10)}", callback_data="pages"),
                        InlineKeyboardButton(
                            f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{n_offset}")
                    ],
                )
    if not settings["button"]:
        cur_time = datetime.now(pytz.timezone('Asia/Kolkata')).time()
        time_difference = timedelta(hours=cur_time.hour, minutes=cur_time.minute, seconds=(cur_time.second+(cur_time.microsecond/1000000))) - \
            timedelta(hours=curr_time.hour, minutes=curr_time.minute, seconds=(
                curr_time.second+(curr_time.microsecond/1000000)))
        remaining_seconds = "{:.2f}".format(time_difference.total_seconds())
        roaroicbot_title = clean_search_text(search)
        cap = None
        try:
            if settings['imdb']:
                cap = await get_cap(settings, remaining_seconds, files, query, total, roaroicbot_title, offset)
                if query.message.caption:
                    try:
                        await query.message.edit_caption(caption=cap, reply_markup=InlineKeyboardMarkup(btn), parse_mode=enums.ParseMode.HTML)
                    except Exception as e:
                        logger.exception(e)
                        await query.message.edit_text(text=cap, reply_markup=InlineKeyboardMarkup(btn), disable_web_page_preview=True, parse_mode=enums.ParseMode.HTML)
                else:
                    await query.message.edit_text(text=cap, reply_markup=InlineKeyboardMarkup(btn), disable_web_page_preview=True, parse_mode=enums.ParseMode.HTML)
            else:
                cap = await get_cap(settings, remaining_seconds, files, query, total, roaroicbot_title, offset+1)
                await query.message.edit_text(text=cap, reply_markup=InlineKeyboardMarkup(btn), disable_web_page_preview=True, parse_mode=enums.ParseMode.HTML)
        except Exception as e:

            logger.exception("Failed to send result: %s", e)
        except MessageNotModified:
            pass
        # try:
        #     await query.message.edit_text(text=cap, reply_markup=InlineKeyboardMarkup(btn), disable_web_page_preview=True, parse_mode=enums.ParseMode.HTML)
        # except MessageNotModified:
        #     pass
    else:
        try:
            await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(btn))
        except MessageNotModified:
            pass
    await query.answer()


@Client.on_callback_query(filters.regex(r"^spol"))
async def advantage_spoll_choker(bot, query):
    _, id, user = query.data.split('#')
    if int(user) != 0 and query.from_user.id != int(user):
        return await query.answer(script.ALRT_TXT.format(query.from_user.first_name), show_alert=True)
    movies = await get_posterx(id, id=True) if TMDB_ON_SEARCH else await get_poster(id, id=True)
    movie = movies.get('title')
    movie = re.sub(r"[:-]", " ", movie)
    movie = re.sub(r"\s+", " ", movie).strip()
    await query.answer(script.TOP_ALRT_MSG)
    files, offset, total_results = await get_search_results(query.message.chat.id, movie, offset=0, filter=True)
    if files:
        k = (movie, files, offset, total_results)
        await auto_filter(bot, query, k)
    else:
        reqstr1 = query.from_user.id if query.from_user else 0
        reqstr = await bot.get_users(reqstr1)
        if NO_RESULTS_MSG:
            try:
                await bot.send_message(chat_id=BIN_CHANNEL, text=script.NORSLTS.format(reqstr.id, reqstr.mention, movie))
            except Exception as e:
                print(f"Error In Spol - {e}   Make Sure Bot Admin BIN CHANNEL")
        btn = InlineKeyboardMarkup(
            [[InlineKeyboardButton("📩 ʀᴇǫᴜᴇsᴛ ᴛᴏ ᴀᴅᴍɪɴ", url=OWNER_LNK)]])
        k = await query.message.edit(script.MVE_NT_FND, reply_markup=btn)
        await asyncio.sleep(10)
        await k.delete()

# Qualities
@Client.on_callback_query(filters.regex(r"^qualities#"))
async def qualities_cb_handler(client: Client, query: CallbackQuery):
    try:
        if int(query.from_user.id) not in [query.message.reply_to_message.from_user.id, 0]:
            return await query.answer(
                f"⚠️ ʜᴇʟʟᴏ {query.from_user.first_name},\n"
                f"ᴛʜɪꜱ ɪꜱ ɴᴏᴛ ʏᴏᴜʀ ᴍᴏᴠɪᴇ ʀᴇǫᴜᴇꜱᴛ,\nʀᴇǫᴜᴇꜱᴛ ʏᴏᴜʀ'ꜱ...",
                show_alert=True,
            )
    except:
        pass

    _, key = query.data.split("#")
    search = FRESH.get(key)
    search = search.replace(' ', '_')

    btn = []
    for i in range(0, len(QUALITIES), 2):
        q1 = QUALITIES[i]
        row = [InlineKeyboardButton(
            text=q1, callback_data=f"fq#{q1.lower()}#{key}")]
        if i + 1 < len(QUALITIES):
            q2 = QUALITIES[i + 1]
            row.append(InlineKeyboardButton(
                text=q2, callback_data=f"fq#{q2.lower()}#{key}"))
        btn.append(row)

    btn.insert(0, [
        InlineKeyboardButton(text="✨ ꜱᴇʟᴇᴄᴛ ǫᴜᴀʟɪᴛʏ ✨", callback_data="ident")
    ])
    btn.append([
        InlineKeyboardButton(text=f"🔙 {await _ui_label(query.from_user.id, 'files')}",
                             callback_data=f"fq#homepage#{key}")
    ])

    await query.edit_message_reply_markup(InlineKeyboardMarkup(btn))


@Client.on_callback_query(filters.regex(r"^fq#"))
async def filter_qualities_cb_handler(client: Client, query: CallbackQuery):
    is_prem = await _user_is_premium(query.from_user.id)
    _, qual, key = query.data.split("#")
    curr_time = datetime.now(pytz.timezone('Asia/Kolkata')).time()
    search = FRESH.get(key)
    search = search.replace("_", " ")
    baal = qual in search
    if baal:
        search = search.replace(qual, "")
    else:
        search = search
    req = query.from_user.id
    chat_id = query.message.chat.id
    message = query.message
    try:
        if int(query.from_user.id) not in [query.message.reply_to_message.from_user.id, 0]:
            return await query.answer(f"⚠️ ʜᴇʟʟᴏ {query.from_user.first_name},\nᴛʜɪꜱ ɪꜱ ɴᴏᴛ ʏᴏᴜʀ ᴍᴏᴠɪᴇ ʀᴇǫᴜᴇꜱᴛ,\nʀᴇǫᴜᴇꜱᴛ ʏᴏᴜʀ'ꜱ...", show_alert=True,)
    except:
        pass
    if qual != "homepage":
        search = f"{search} {qual}"
    BUTTONS[key] = search
    files, offset, total_results = await get_search_results(chat_id, search, offset=0, filter=True)
    if not files:
        await query.answer("🚫 ɴᴏ ꜰɪʟᴇꜱ ᴡᴇʀᴇ ꜰᴏᴜɴᴅ 🚫", show_alert=1)
        return
    temp.GETALL[key] = files
    settings = await get_settings(message.chat.id)
    if settings.get('button'):
        btn = [
            [
                InlineKeyboardButton(text=f"🎬 [{get_size(file.file_size)}] " + clean_filename(
                    file.file_name), callback_data=f'file#{file.file_id}'),
            ]
            for file in files
        ]
        btn.insert(0,
                   [
                       InlineKeyboardButton(
                           f"🎬 {await _ui_label(message.from_user.id, 'quality')}", callback_data=f"qualities#{key}"),
                       InlineKeyboardButton(
                           f"🌐 {await _ui_label(message.from_user.id, 'audio')}", callback_data=f"languages#{key}"),
                       InlineKeyboardButton(
                           f"📺 {await _ui_label(message.from_user.id, 'season')}",  callback_data=f"seasons#{key}")
                   ]
                   )
        btn.insert(0,
                   [
                       *_ad_btn(is_prem),
                       _sendall_btn(key, is_prem)
                   ])
    else:
        btn = []
        btn.insert(0,
                   [
                       InlineKeyboardButton(
                           f"🎬 {await _ui_label(message.from_user.id, 'quality')}", callback_data=f"qualities#{key}"),
                       InlineKeyboardButton(
                           f"🌐 {await _ui_label(message.from_user.id, 'audio')}", callback_data=f"languages#{key}"),
                       InlineKeyboardButton(
                           f"📺 {await _ui_label(message.from_user.id, 'season')}",  callback_data=f"seasons#{key}")
                   ]
                   )
        btn.insert(0,
                   [
                       *_ad_btn(is_prem),
                       _sendall_btn(key, is_prem)

                   ])
    if offset != "":
        try:
            if settings['max_btn']:
                btn.append(

                    [InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                        text=f"📑 1 / {math.ceil(int(total_results)/10)}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{offset}")]
                )
            else:
                btn.append(

                    [InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                        text=f"📑 1 / {math.ceil(int(total_results)/int(MAX_B_TN))}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{offset}")]
                )
        except KeyError:
            await save_group_settings(query.message.chat.id, 'max_btn', True)
            btn.append(

                [InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                    text=f"📑 1 / {math.ceil(int(total_results)/10)}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{offset}")]
            )
    else:
        btn.append(

            [InlineKeyboardButton(
                text=f"↭ {await _ui_label(query.from_user.id, 'next')} ↭", callback_data="pages")]
        )
    if not settings["button"]:
        cur_time = datetime.now(pytz.timezone('Asia/Kolkata')).time()
        time_difference = timedelta(hours=cur_time.hour, minutes=cur_time.minute, seconds=(cur_time.second+(cur_time.microsecond/1000000))) - \
            timedelta(hours=curr_time.hour, minutes=curr_time.minute, seconds=(
                curr_time.second+(curr_time.microsecond/1000000)))
        remaining_seconds = "{:.2f}".format(time_difference.total_seconds())
        roaroicbot_title = clean_search_text(search)
        cap = await get_cap(settings, remaining_seconds, files, query, total_results, roaroicbot_title, offset=1)
        try:
            await query.message.edit_text(text=cap, reply_markup=InlineKeyboardMarkup(btn), disable_web_page_preview=True, parse_mode=enums.ParseMode.HTML)
        except MessageNotModified:
            pass
    else:
        try:
            await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(btn))
        except MessageNotModified:
            pass
    await query.answer()

# languages


@Client.on_callback_query(filters.regex(r"^languages#"))
async def languages_cb_handler(client: Client, query: CallbackQuery):
    try:
        if int(query.from_user.id) not in [query.message.reply_to_message.from_user.id, 0]:
            return await query.answer(
                f"⚠️ ʜᴇʟʟᴏ {query.from_user.first_name},\n"
                f"ᴛʜɪꜱ ɪꜱ ɴᴏᴛ ʏᴏᴜʀ ᴍᴏᴠɪᴇ ʀᴇǫᴜᴇꜱᴛ,\nʀᴇǫᴜᴇꜱᴛ ʏᴏᴜʀ'ꜱ...",
                show_alert=True,
            )
    except:
        pass

    _, key = query.data.split("#")
    search = FRESH.get(key)
    search = search.replace(' ', '_')

    items = list(LANGUAGES.items())
    btn = []

    for i in range(0, len(items), 2):
        name1, code1 = items[i]
        row = [InlineKeyboardButton(
            text=name1, callback_data=f"fl#{code1}#{key}")]
        if i + 1 < len(items):
            name2, code2 = items[i + 1]
            row.append(InlineKeyboardButton(
                text=name2, callback_data=f"fl#{code2}#{key}"))
        btn.append(row)

    btn.insert(0, [InlineKeyboardButton(
        text=f"⇊ {await _ui_label(query.from_user.id, 'select_language')} ⇊", callback_data="ident")])
    btn.append([InlineKeyboardButton(text=f"🔙 {await _ui_label(query.from_user.id, 'files')}",
               callback_data=f"fl#homepage#{key}")])

    await query.edit_message_reply_markup(InlineKeyboardMarkup(btn))


@Client.on_callback_query(filters.regex(r"^fl#"))
async def filter_languages_cb_handler(client: Client, query: CallbackQuery):
    is_prem = await _user_is_premium(query.from_user.id)
    _, lang, key = query.data.split("#")
    curr_time = datetime.now(pytz.timezone('Asia/Kolkata')).time()
    search = FRESH.get(key)
    search = search.replace("_", " ")
    baal = lang in search
    if baal:
        search = search.replace(lang, "")
    else:
        search = search
    req = query.from_user.id
    chat_id = query.message.chat.id
    message = query.message
    try:
        if int(query.from_user.id) not in [query.message.reply_to_message.from_user.id, 0]:
            return await query.answer(f"⚠️ ʜᴇʟʟᴏ {query.from_user.first_name},\nᴛʜɪꜱ ɪꜱ ɴᴏᴛ ʏᴏᴜʀ ᴍᴏᴠɪᴇ ʀᴇǫᴜᴇꜱᴛ,\nʀᴇǫᴜᴇꜱᴛ ʏᴏᴜʀ'ꜱ...", show_alert=True,)
    except:
        pass
    if lang != "homepage":
        search = f"{search} {lang}"
    BUTTONS[key] = search
    files, offset, total_results = await get_search_results(chat_id, search, offset=0, filter=True)
    if not files:
        await query.answer("🚫 ɴᴏ ꜰɪʟᴇꜱ ᴡᴇʀᴇ ꜰᴏᴜɴᴅ 🚫", show_alert=1)
        return
    temp.GETALL[key] = files
    settings = await get_settings(message.chat.id)
    if settings.get('button'):
        btn = [
            [
                InlineKeyboardButton(text=f"🎬 [{get_size(file.file_size)}] " + clean_filename(
                    file.file_name), callback_data=f'file#{file.file_id}'),
            ]
            for file in files
        ]
        btn.insert(0,
                   [
                       InlineKeyboardButton(
                           f"🎬 {await _ui_label(message.from_user.id, 'quality')}", callback_data=f"qualities#{key}"),
                       InlineKeyboardButton(
                           f"🌐 {await _ui_label(message.from_user.id, 'audio')}", callback_data=f"languages#{key}"),
                       InlineKeyboardButton(
                           f"📺 {await _ui_label(message.from_user.id, 'season')}",  callback_data=f"seasons#{key}")
                   ]
                   )
        btn.insert(0,
                   [
                       *_ad_btn(is_prem),
                       _sendall_btn(key, is_prem)
                   ]
                   )
    else:
        btn = []
        btn.insert(0,
                   [
                       InlineKeyboardButton(
                           f"🎬 {await _ui_label(message.from_user.id, 'quality')}", callback_data=f"qualities#{key}"),
                       InlineKeyboardButton(
                           f"🌐 {await _ui_label(message.from_user.id, 'audio')}", callback_data=f"languages#{key}"),
                       InlineKeyboardButton(
                           f"📺 {await _ui_label(message.from_user.id, 'season')}",  callback_data=f"seasons#{key}")
                   ])
        btn.insert(0,
                   [
                       *_ad_btn(is_prem),
                       _sendall_btn(key, is_prem)
                   ])
    if offset != "":
        try:
            if settings['max_btn']:
                btn.append(
                    [
                        InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                            text=f"📑 1 / {math.ceil(int(total_results)/10)}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{offset}")
                    ])
            else:
                btn.append(
                    [
                        InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                            text=f"📑 1 / {math.ceil(int(total_results)/int(MAX_B_TN))}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{offset}")
                    ])
        except KeyError:
            await save_group_settings(query.message.chat.id, 'max_btn', True)
            btn.append(
                [
                    InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                        text=f"📑 1 / {math.ceil(int(total_results)/10)}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{offset}")
                ])
    else:
        btn.append([InlineKeyboardButton(
            text=f"↭ {await _ui_label(query.from_user.id, 'next')} ↭", callback_data="pages")])
    if not settings["button"]:
        cur_time = datetime.now(pytz.timezone('Asia/Kolkata')).time()
        time_difference = timedelta(hours=cur_time.hour, minutes=cur_time.minute, seconds=(cur_time.second+(cur_time.microsecond/1000000))) - \
            timedelta(hours=curr_time.hour, minutes=curr_time.minute, seconds=(
                curr_time.second+(curr_time.microsecond/1000000)))
        remaining_seconds = "{:.2f}".format(time_difference.total_seconds())
        roaroicbot_title = clean_search_text(search)
        cap = await get_cap(settings, remaining_seconds, files, query, total_results, roaroicbot_title, offset=1)
        try:
            await query.message.edit_text(text=cap, reply_markup=InlineKeyboardMarkup(btn), disable_web_page_preview=True, parse_mode=enums.ParseMode.HTML)
        except MessageNotModified:
            pass
    else:
        try:
            await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(btn))
        except MessageNotModified:
            pass
    await query.answer()


@Client.on_callback_query(filters.regex(r"^seasons#"))
async def seasons_cb_handler(client: Client, query: CallbackQuery):
    try:
        if int(query.from_user.id) not in [query.message.reply_to_message.from_user.id, 0]:
            return await query.answer(
                f"⚠️ ʜᴇʟʟᴏ {query.from_user.first_name},\nᴛʜɪꜱ ɪꜱ ɴᴏᴛ ʏᴏᴜʀ ᴍᴏᴠɪᴇ ʀᴇǫᴜᴇꜱᴛ,\nʀᴇǫᴜᴇꜱᴛ ʏᴏᴜʀ'ꜱ…",
                show_alert=True,
            )
    except Exception:
        pass
    _, key = query.data.split("#")
    search = FRESH.get(key).replace(" ", "_")
    req = query.from_user.id
    offset = 0
    btn: list[list[InlineKeyboardButton]] = []
    for i in range(0, len(SEASONS) - 1, 2):
        btn.append([
            InlineKeyboardButton(
                f"Sᴇᴀꜱᴏɴ {SEASONS[i][1:]}", callback_data=f"fs#{SEASONS[i].lower()}#{key}"),
            InlineKeyboardButton(
                f"Sᴇᴀꜱᴏɴ {SEASONS[i+1][1:]}", callback_data=f"fs#{SEASONS[i+1].lower()}#{key}")
        ])

    btn.insert(
        0,
        [InlineKeyboardButton("⇊ ꜱᴇʟᴇᴄᴛ ꜱᴇᴀꜱᴏɴ ⇊", callback_data="ident")],
    )
    btn.append([InlineKeyboardButton(text=f"🔙 {await _ui_label(query.from_user.id, 'files')}",
               callback_data=f"next_{req}_{key}_{offset}")])
    await query.edit_message_reply_markup(InlineKeyboardMarkup(btn))
    await query.answer()


@Client.on_callback_query(filters.regex(r"^fs#"))
async def filter_seasons_cb_handler(client: Client, query: CallbackQuery):
    is_prem = await _user_is_premium(query.from_user.id)
    _, season_tag, key = query.data.split("#")
    search = FRESH.get(key).replace("_", " ")
    season_tag = season_tag.lower()
    if season_tag == "homepage":
        search_final = search
        query_input = search_final
    else:
        season_number = int(season_tag[1:])
        query_input = generate_season_variations(search, season_number)
        search_final = query_input[0] if query_input else search

    BUTTONS[key] = search_final
    try:
        if int(query.from_user.id) not in [query.message.reply_to_message.from_user.id, 0]:
            return await query.answer("⚠️ Not your request", show_alert=True)
    except Exception:
        pass

    chat_id = query.message.chat.id
    req = query.from_user.id
    files, n_offset, total_results = await get_search_results(chat_id, query_input, offset=0, filter=True)
    if not files:
        BUTTONS[key] = None
        return await query.answer("🚫 ɴᴏ ꜰɪʟᴇꜱ ꜰᴏᴜɴᴅ 🚫", show_alert=True)

    temp.GETALL[key] = files
    settings = await get_settings(chat_id)
    btn: list[list[InlineKeyboardButton]] = []
    if settings.get("button"):
        btn.extend(
            [
                [
                    InlineKeyboardButton(
                        f"🎬 [{get_size(f.file_size)}] " +
                        clean_filename(f.file_name),
                        callback_data=f"file#{f.file_id}",
                    )
                ]
                for f in files
            ]
        )
    btn.insert(
        0,
        [
            InlineKeyboardButton(f"🎬 {await _ui_label(message.from_user.id, 'quality')}", callback_data=f"qualities#{key}"),
            InlineKeyboardButton(f"🌐 {await _ui_label(message.from_user.id, 'audio')}", callback_data=f"languages#{key}"),
            InlineKeyboardButton(f"📺 {await _ui_label(message.from_user.id, 'season')}", callback_data=f"seasons#{key}"),
        ],
    )
    btn.insert(
        0,
        [
            *_ad_btn(is_prem),
            _sendall_btn(key, is_prem),
        ],
    )
    if n_offset != "":
        try:
            if settings['max_btn']:
                btn.append(
                    [InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                        text=f"📑 1 / {math.ceil(int(total_results)/10)}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{n_offset}")]
                )

            else:
                btn.append(
                    [InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                        text=f"📑 1 / {math.ceil(int(total_results)/int(MAX_B_TN))}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{n_offset}")]
                )
        except KeyError:
            await save_group_settings(query.message.chat.id, 'max_btn', True)
            btn.append(
                [InlineKeyboardButton(f"📄 {await _ui_label(query.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                    text=f"📑 1 / {math.ceil(int(total_results)/10)}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(query.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{n_offset}")]
            )
    else:
        n_offset = 0
        btn.append(
            [InlineKeyboardButton(
                "↭  ɴᴏ ᴍᴏʀᴇ ᴘᴀɢᴇꜱ ᴀᴠᴀɪʟᴀʙʟᴇ ↭", callback_data="pages")]
        )
    if not settings.get("button"):
        curr_time = datetime.now(pytz.timezone("Asia/Kolkata")).time()
        time_difference = timedelta(
            hours=curr_time.hour,
            minutes=curr_time.minute,
            seconds=curr_time.second + curr_time.microsecond / 1_000_000,
        )
        remaining_seconds = f"{time_difference.total_seconds():.2f}"
        roaroicbot_title = clean_search_text(search_final)
        cap = await get_cap(settings, remaining_seconds, files, query, total_results, roaroicbot_title, offset=1)
        try:
            await query.message.edit_text(
                text=cap,
                reply_markup=InlineKeyboardMarkup(btn),
                disable_web_page_preview=True,
            )
        except MessageNotModified:
            pass
    else:
        try:
            await query.edit_message_reply_markup(InlineKeyboardMarkup(btn))
        except MessageNotModified:
            pass
    await query.answer()


@Client.on_callback_query()
async def cb_handler(client: Client, query: CallbackQuery):
    RoaroicData = query.data
    try:
        link = await client.create_chat_invite_link(int(REQST_CHANNEL))
    except:
        pass
    if query.data == "close_data":
        try:
            user = query.message.reply_to_message.from_user.id
        except:
            user = query.from_user.id
        if int(user) != 0 and query.from_user.id != int(user):
            return await query.answer(script.NT_ALRT_TXT, show_alert=True)
        await query.answer("ᴛʜᴀɴᴋs ꜰᴏʀ ᴄʟᴏsᴇ 🙈")
        await query.message.delete()
        try:
            await query.message.reply_to_message.delete()
        except:
            pass

    elif query.data == "pages":
        await query.answer("ᴛʜɪs ɪs ᴘᴀɢᴇs ʙᴜᴛᴛᴏɴ 😅")

    elif query.data == "hiding":
        await query.answer("ʙᴇᴄᴀᴜsᴇ ᴏғ ʟᴀɢᴛᴇ ғɪʟᴇs ɪɴ ᴅᴀᴛᴀʙᴀsᴇ,🙏\nɪᴛ ᴛᴀᴋᴇꜱ ʟɪᴛᴛʟᴇ ʙɪᴛ ᴛɪᴍᴇ",show_alert=True)

    elif query.data == "delallcancel":
        userid = query.from_user.id
        chat_type = query.message.chat.type
        if chat_type == enums.ChatType.PRIVATE:
            await query.message.reply_to_message.delete()
            await query.message.delete()
        elif chat_type in [enums.ChatType.GROUP, enums.ChatType.SUPERGROUP]:
            grp_id = query.message.chat.id
            st = await client.get_chat_member(grp_id, userid)
            if (st.status == enums.ChatMemberStatus.OWNER) or (str(userid) in ADMINS):
                await query.message.delete()
                try:
                    await query.message.reply_to_message.delete()
                except:
                    pass
            else:
                await query.answer("Tʜᴀᴛ's ɴᴏᴛ ғᴏʀ ʏᴏᴜ!!", show_alert=True)

    if query.data.startswith("file"):
        ident, file_id = query.data.split("#")
        user = query.message.reply_to_message.from_user.id if query.message.reply_to_message else query.from_user.id
        if int(user) != 0 and query.from_user.id != int(user):
            return await query.answer(script.ALRT_TXT.format(query.from_user.first_name), show_alert=True)
        await query.answer(url=f"https://t.me/{temp.U_NAME}?start=file_{query.message.chat.id}_{file_id}")

    elif query.data.startswith("sendfiles"):
        clicked = query.from_user.id
        ident, key = query.data.split("#")
        if SENDALL_PREMIUM_ONLY and clicked not in ADMINS and not await db.has_premium_access(clicked):
            await query.answer("🔒 Send All is a Premium feature!\n\nBuy Premium to get all files at once. Check /plan", show_alert=True)
            return
        settings = await get_settings(query.message.chat.id)
        try:
            await query.answer(url=f"https://telegram.me/{temp.U_NAME}?start=allfiles_{query.message.chat.id}_{key}")
            return
        except UserIsBlocked:
            await query.answer('Uɴʙʟᴏᴄᴋ ᴛʜᴇ ʙᴏᴛ ᴍᴀʜɴ !', show_alert=True)
        except PeerIdInvalid:
            await query.answer(url=f"https://telegram.me/{temp.U_NAME}?start=sendfiles3_{key}")
        except Exception as e:
            logger.exception(e)
            await query.answer(url=f"https://telegram.me/{temp.U_NAME}?start=sendfiles4_{key}")

    elif query.data.startswith("del"):
        ident, file_id = query.data.split("#")
        files_ = await get_file_details(file_id)
        if not files_:
            return await query.answer('Nᴏ sᴜᴄʜ ғɪʟᴇ ᴇxɪsᴛ.')
        files = files_[0]
        title = files.file_name
        size = get_size(files.file_size)
        f_caption = files.caption
        settings = await get_settings(query.message.chat.id)
        if CUSTOM_FILE_CAPTION:
            try:
                f_caption = CUSTOM_FILE_CAPTION.format(file_name='' if title is None else title,
                                                       file_size='' if size is None else size,
                                                       file_caption='' if f_caption is None else f_caption)
            except Exception as e:
                logger.exception(e)
            f_caption = f_caption
        if f_caption is None:
            f_caption = f"{files.file_name}"
        await query.answer(url=f"href='https://telegram.me/{temp.U_NAME}?start=file_{query.message.chat.id}_{file.file_id}")

    elif query.data.startswith("autofilter_delete"):
        await Media.collection.drop()
        if MULTIPLE_DB:    
            await Media2.collection.drop()
        await query.answer("Eᴠᴇʀʏᴛʜɪɴɢ's Gᴏɴᴇ")
        await query.message.edit('ꜱᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ ᴅᴇʟᴇᴛᴇᴅ ᴀʟʟ ɪɴᴅᴇxᴇᴅ ꜰɪʟᴇꜱ ✅')

    elif query.data.startswith("checksub"):
        try:
            ident, kk, file_id = query.data.split("#")
            btn = []
            chat = file_id.split("_")[0]
            settings = await get_settings(chat)
            fsub_channels = list(dict.fromkeys((settings.get('fsub', []) if settings else [])+ AUTH_CHANNELS)) 
            btn += await is_subscribed(client, query.from_user.id, fsub_channels)
            btn += await is_req_subscribed(client, query.from_user.id, AUTH_REQ_CHANNELS)
            if btn:
                btn.append([InlineKeyboardButton("🔄 ᴛʀʏ ᴀɢᴀɪɴ", callback_data=f"checksub#{kk}#{file_id}")])
                try:
                    await query.edit_message_reply_markup(reply_markup=InlineKeyboardMarkup(btn))
                except MessageNotModified:
                    pass
                await query.answer(
                    f"👋 Hello {query.from_user.first_name},\n\n"
                    "🛑 Yᴏᴜ ʜᴀᴠᴇ ɴᴏᴛ ᴊᴏɪɴᴇᴅ ᴀʟʟ ʀᴇǫᴜɪʀᴇᴅ ᴜᴘᴅᴀᴛᴇ Cʜᴀɴɴᴇʟs.\n"
                    "👉 Pʟᴇᴀsᴇ ᴊᴏɪɴ ᴇᴀᴄʜ ᴏɴᴇ ᴀɴᴅ ᴛʀʏ ᴀɢᴀɪɴ.\n",
                    show_alert=True
                )
                return
            await query.answer(url=f"https://t.me/{temp.U_NAME}?start={kk}_{file_id}")
            await query.message.delete()
        except Exception as e:
            await log_error(client, f"❌ Error in checksub callback:\n\n{repr(e)}")
            logger.error(f"❌ Error in checksub callback:\n\n{repr(e)}")


    elif query.data.startswith("killfilesdq"):
        ident, keyword = query.data.split("#", 1)
        await query.message.edit_text(f"<b>Fetching Files for your query {keyword} on DB... Please wait...</b>")
        files, total = await get_bad_files(keyword)
        await query.message.edit_text("<b>ꜰɪʟᴇ ᴅᴇʟᴇᴛɪᴏɴ ᴘʀᴏᴄᴇss ᴡɪʟʟ sᴛᴀʀᴛ ɪɴ 5 sᴇᴄᴏɴᴅs !</b>")
        await asyncio.sleep(5)
        deleted = 0
        deleted_names = []
        async with lock:
            try:
                for file in files:
                    file_ids = file.file_id
                    file_name = file.file_name
                    result = await Media.collection.delete_one({'_id': file_ids})
                    if not result.deleted_count and MULTIPLE_DB:
                        result = await Media2.collection.delete_one({'_id': file_ids})
                    if result.deleted_count:
                        deleted += result.deleted_count
                        deleted_names.append(file_name)
                        logger.info(
                            f"Deleted '{file_name}' from database for query '{keyword}'."
                        )
                    if deleted and deleted % 20 == 0:
                        await query.message.edit_text(
                            f"<b>ᴅᴇʟᴇᴛɪɴɢ ꜰɪʟᴇs... {deleted} files deleted. Please wait...</b>"
                        )

                if deleted_names:
                    from plugins.channel import sync_movie_updates_after_file_delete
                    await sync_movie_updates_after_file_delete(client, deleted_names)

            except Exception as e:
                logger.exception("Error in killfilesdq")
                await query.message.edit_text(f"Error: {e}")
            else:
                await query.message.edit_text(
                    f"<b>ᴅᴇʟᴇᴛɪᴏɴ ᴄᴏᴍᴘʟᴇᴛᴇ ✅\n\n"
                    f"Database files deleted: {deleted}\n"
                    f"Channel announcements updated/deleted automatically.</b>"
                )

    elif query.data.startswith("opnsetgrp"):
        ident, grp_id = query.data.split("#")
        userid = query.from_user.id if query.from_user else None
        st = await client.get_chat_member(grp_id, userid)
        if (
                st.status != enums.ChatMemberStatus.ADMINISTRATOR
                and st.status != enums.ChatMemberStatus.OWNER
                and str(userid) not in ADMINS
        ):
            await query.answer("ʏᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ ʀɪɢʜᴛꜱ ᴛᴏ ᴅᴏ ᴛʜɪꜱ !", show_alert=True)
            return
        title = query.message.chat.title
        settings = await get_settings(grp_id)
        if settings is not None:
            btn = await group_setting_buttons(int(grp_id))
            reply_markup = InlineKeyboardMarkup(btn)
            await query.message.edit_text(
                text=f"<b>ᴄʜᴀɴɢᴇ ʏᴏᴜʀ ꜱᴇᴛᴛɪɴɢꜱ ꜰᴏʀ {title} ᴀꜱ ʏᴏᴜ ᴡɪꜱʜ ⚙</b>",
                disable_web_page_preview=True,
                parse_mode=enums.ParseMode.HTML
            )
            await query.message.edit_reply_markup(reply_markup)

    elif query.data.startswith("opnsetpm"):
        ident, grp_id = query.data.split("#")
        userid = query.from_user.id if query.from_user else None
        st = await client.get_chat_member(grp_id, userid)
        if (
                st.status != enums.ChatMemberStatus.ADMINISTRATOR
                and st.status != enums.ChatMemberStatus.OWNER
                and str(userid) not in ADMINS
        ):
            await query.answer("Yᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ sᴜғғɪᴄɪᴀɴᴛ ʀɪɢʜᴛs ᴛᴏ ᴅᴏ ᴛʜɪs !", show_alert=True)
            return
        title = query.message.chat.title
        settings = await get_settings(grp_id)
        btn2 = [[
            InlineKeyboardButton(
                "ᴄʜᴇᴄᴋ ᴍʏ ᴅᴍ 🗳️", url=f"telegram.me/{temp.U_NAME}")
        ]]
        reply_markup = InlineKeyboardMarkup(btn2)
        await query.message.edit_text(f"<b>ʏᴏᴜʀ sᴇᴛᴛɪɴɢs ᴍᴇɴᴜ ғᴏʀ {title} ʜᴀs ʙᴇᴇɴ sᴇɴᴛ ᴛᴏ ʏᴏᴜ ʙʏ ᴅᴍ.</b>")
        await query.message.edit_reply_markup(reply_markup)
        if settings is not None:
            btn = await group_setting_buttons(int(grp_id))
            reply_markup = InlineKeyboardMarkup(btn)
            await client.send_message(
                chat_id=userid,
                text=f"<b>ᴄʜᴀɴɢᴇ ʏᴏᴜʀ ꜱᴇᴛᴛɪɴɢꜱ ꜰᴏʀ {title} ᴀꜱ ʏᴏᴜ ᴡɪꜱʜ ⚙</b>",
                reply_markup=reply_markup,
                disable_web_page_preview=True,
                parse_mode=enums.ParseMode.HTML,
                reply_to_message_id=query.message.id
            )

    elif query.data.startswith("show_option"):
        ident, from_user = query.data.split("#")
        btn = [[
            InlineKeyboardButton("❌ ᴜɴᴀᴠᴀɪʟᴀʙʟᴇ",
                                 callback_data=f"unavailable#{from_user}"),
            InlineKeyboardButton(
                "🟢 ᴜᴘʟᴏᴀᴅᴇᴅ 🟢", callback_data=f"uploaded#{from_user}")
        ], [
            InlineKeyboardButton("✅ ᴀʟʀᴇᴀᴅʏ ᴀᴠᴀɪʟᴀʙʟᴇ",
                                 callback_data=f"already_available#{from_user}")
        ], [
            InlineKeyboardButton("⏳ ɴᴏᴛ ʀᴇʟᴇᴀsᴇᴅ",
                                 callback_data=f"Not_Released#{from_user}"),
            InlineKeyboardButton("✏️ ᴛʏᴘᴇ ᴄᴏʀʀᴇᴄᴛ sᴘᴇʟʟɪɴɢ",
                                 callback_data=f"Type_Correct_Spelling#{from_user}")
        ], [
            InlineKeyboardButton("🈳 ɴᴏᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ɪɴ ʜɪɴᴅɪ",
                                 callback_data=f"Not_Available_In_The_Hindi#{from_user}")
        ]]
        btn2 = [[
            InlineKeyboardButton("👁 ᴠɪᴇᴡ ꜱᴛᴀᴛᴜs", url=f"{query.message.link}")
        ]]
        if query.from_user.id in ADMINS:
            user = await client.get_users(from_user)
            reply_markup = InlineKeyboardMarkup(btn)
            await query.message.edit_reply_markup(reply_markup)
            await query.answer("Hᴇʀᴇ ᴀʀᴇ ᴛʜᴇ ᴏᴘᴛɪᴏɴs !")
        else:
            await query.answer("Yᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ sᴜғғɪᴄɪᴀɴᴛ ʀɪɢʜᴛs ᴛᴏ ᴅᴏ ᴛʜɪs !", show_alert=True)

    elif query.data.startswith("unavailable"):
        ident, from_user = query.data.split("#")
        btn = [
            [InlineKeyboardButton("❌ ᴜɴᴀᴠᴀɪʟᴀʙʟᴇ",
                                  callback_data=f"unalert#{from_user}")]
        ]
        btn2 = [
            [InlineKeyboardButton('📢 ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ', url=link.invite_link),
             InlineKeyboardButton("👁 ᴠɪᴇᴡ ꜱᴛᴀᴛᴜs", url=f"{query.message.link}")]
        ]
        if query.from_user.id in ADMINS:
            user = await client.get_users(from_user)
            reply_markup = InlineKeyboardMarkup(btn)
            content = query.message.text
            await query.message.edit_text(f"<b><strike>{content}</strike></b>")
            await query.message.edit_reply_markup(reply_markup)
            await query.answer("Sᴇᴛ ᴛᴏ Uɴᴀᴠᴀɪʟᴀʙʟᴇ !")
            content = extract_request_content(query.message.text)
            try:
                await client.send_message(
                    chat_id=int(from_user),
                    text=f"<b>Hᴇʏ {user.mention},</b>\n\n<u>{content}</u> Hᴀs Bᴇᴇɴ Mᴀʀᴋᴇᴅ Aᴅ ᴜɴᴀᴠᴀɪʟᴀʙʟᴇ...💔\n\n#Uɴᴀᴠᴀɪʟᴀʙʟᴇ ⚠️",
                    reply_markup=InlineKeyboardMarkup(btn2)
                )
            except UserIsBlocked:
                await client.send_message(
                    chat_id=int(SUPPORT_CHAT_ID),
                    text=f"<b>Hᴇʏ {user.mention},</b>\n\n<u>{content}</u> Hᴀs Bᴇᴇɴ Mᴀʀᴋᴇᴅ Aᴅ ᴜɴᴀᴠᴀɪʟᴀʙʟᴇ...💔\n\n#Uɴᴀᴠᴀɪʟᴀʙʟᴇ ⚠️\n\n<small>Bʟᴏᴄᴋᴇᴅ? Uɴʙʟᴏᴄᴋ ᴛʜᴇ ʙᴏᴛ ᴛᴏ ʀᴇᴄᴇɪᴠᴇ ᴍᴇꜱꜱᴀɢᴇꜱ.</small></b>",
                    reply_markup=InlineKeyboardMarkup(btn2)
                )

    elif query.data.startswith("Not_Released"):
        ident, from_user = query.data.split("#")
        btn = [[InlineKeyboardButton(
            "⏳ ɴᴏᴛ ʀᴇʟᴇᴀsᴇᴅ", callback_data=f"nralert#{from_user}")]]
        btn2 = [[
            InlineKeyboardButton('📢 ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ', url=link.invite_link),
            InlineKeyboardButton("👁 ᴠɪᴇᴡ ꜱᴛᴀᴛᴜs", url=f"{query.message.link}")
        ]]
        if query.from_user.id in ADMINS:
            user = await client.get_users(from_user)
            reply_markup = InlineKeyboardMarkup(btn)
            content = query.message.text
            await query.message.edit_text(f"<b><strike>{content}</strike></b>")
            await query.message.edit_reply_markup(reply_markup)
            await query.answer("Sᴇᴛ ᴛᴏ Nᴏᴛ Rᴇʟᴇᴀꜱᴇᴅ !")
            content = extract_request_content(query.message.text)
            try:
                await client.send_message(
                    chat_id=int(from_user),
                    text=(
                        f"<b>Hᴇʏ {user.mention}\n\n"
                        f"<code>{content}</code>, ʏᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ʜᴀꜱ ɴᴏᴛ ʙᴇᴇɴ ʀᴇʟᴇᴀꜱᴇᴅ ʏᴇᴛ\n\n"
                        f"#CᴏᴍɪɴɢSᴏᴏɴ...🕊️✌️</b>"
                    ),
                    reply_markup=InlineKeyboardMarkup(btn2)
                )
            except UserIsBlocked:
                await client.send_message(
                    chat_id=int(SUPPORT_CHAT_ID),
                    text=(
                        f"<u>Hᴇʏ {user.mention}</u>\n\n"
                        f"<b><code>{content}</code>, ʏᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ʜᴀꜱ ɴᴏᴛ ʙᴇᴇɴ ʀᴇʟᴇᴀꜱᴇᴅ ʏᴇᴛ\n\n"
                        f"#CᴏᴍɪɴɢSᴏᴏɴ...🕊️✌️\n\n"
                        f"<small>Bʟᴏᴄᴋᴇᴅ? Uɴʙʟᴏᴄᴋ ᴛʜᴇ ʙᴏᴛ ᴛᴏ ʀᴇᴄᴇɪᴠᴇ ᴍᴇꜱꜱᴀɢᴇꜱ.</small></b>"
                    ),
                    reply_markup=InlineKeyboardMarkup(btn2)
                )
        else:
            await query.answer("Yᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ sᴜғғɪᴄɪᴀɴᴛ ʀɪɢʜᴛs ᴛᴏ ᴅᴏ ᴛʜɪs !", show_alert=True)

    elif query.data.startswith("Type_Correct_Spelling"):
        ident, from_user = query.data.split("#")
        btn = [[
            InlineKeyboardButton("✏️ ᴛʏᴘᴇ ᴄᴏʀʀᴇᴄᴛ sᴘᴇʟʟɪɴɢ",
                                 callback_data=f"wsalert#{from_user}")
        ]]
        btn2 = [[
            InlineKeyboardButton('📢 ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ', url=link.invite_link),
            InlineKeyboardButton("👁 ᴠɪᴇᴡ ꜱᴛᴀᴛᴜs", url=f"{query.message.link}")
        ]]
        if query.from_user.id in ADMINS:
            user = await client.get_users(from_user)
            reply_markup = InlineKeyboardMarkup(btn)
            content = query.message.text
            await query.message.edit_text(f"<b><strike>{content}</strike></b>")
            await query.message.edit_reply_markup(reply_markup)
            await query.answer("Sᴇᴛ ᴛᴏ Cᴏʀʀᴇᴄᴛ Sᴘᴇʟʟɪɴɢ !")
            content = extract_request_content(query.message.text)
            try:
                await client.send_message(
                    chat_id=int(from_user),
                    text=(
                        f"<b>Hᴇʏ {user.mention}\n\n"
                        f"Wᴇ Dᴇᴄʟɪɴᴇᴅ Yᴏᴜʀ Rᴇǫᴜᴇsᴛ <code>{content}</code>, Bᴇᴄᴀᴜsᴇ Yᴏᴜʀ Sᴘᴇʟʟɪɴɢ Wᴀs Wʀᴏɴɢ 😢\n\n"
                        f"#Wʀᴏɴɢ_Sᴘᴇʟʟɪɴɢ 😑</b>"
                    ),
                    reply_markup=InlineKeyboardMarkup(btn2)
                )
            except UserIsBlocked:
                await client.send_message(
                    chat_id=int(SUPPORT_CHAT_ID),
                    text=(
                        f"<u>Hᴇʏ {user.mention}</u>\n\n"
                        f"<b><code>{content}</code>, Bᴇᴄᴀᴜsᴇ Yᴏᴜʀ Sᴘᴇʟʟɪɴɢ Wᴀs Wʀᴏɴɢ 😢\n\n"
                        f"#Wʀᴏɴɢ_Sᴘᴇʟʟɪɴɢ 😑\n\n"
                        f"<small>Bʟᴏᴄᴋᴇᴅ? Uɴʙʟᴏᴄᴋ ᴛʜᴇ ʙᴏᴛ ᴛᴏ ʀᴇᴄᴇɪᴠᴇ ᴍᴇꜱꜱᴀɢᴇꜱ.</small></b>"
                    ),
                    reply_markup=InlineKeyboardMarkup(btn2)
                )
        else:
            await query.answer("Yᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ sᴜғғɪᴄɪᴀɴᴛ ʀɪɢʜᴛs ᴛᴏ ᴅᴏ ᴛʜɪs !", show_alert=True)

    elif query.data.startswith("Not_Available_In_The_Hindi"):
        ident, from_user = query.data.split("#")
        btn = [[
            InlineKeyboardButton(
                "🈳 ɴᴏᴛ ᴀᴠᴀɪʟᴀʙʟᴇ ɪɴ ʜɪɴᴅɪ", callback_data=f"hnalert#{from_user}")
        ]]
        btn2 = [[
            InlineKeyboardButton('📢 ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ', url=link.invite_link),
            InlineKeyboardButton("👁 ᴠɪᴇᴡ ꜱᴛᴀᴛᴜs", url=f"{query.message.link}")
        ]]
        if query.from_user.id in ADMINS:
            user = await client.get_users(from_user)
            reply_markup = InlineKeyboardMarkup(btn)
            content = query.message.text
            await query.message.edit_text(f"<b><strike>{content}</strike></b>")
            await query.message.edit_reply_markup(reply_markup)
            await query.answer("Sᴇᴛ ᴛᴏ Nᴏᴛ Aᴠᴀɪʟᴀʙʟᴇ Iɴ Hɪɴᴅɪ !")
            content = extract_request_content(query.message.text)
            try:
                await client.send_message(
                    chat_id=int(from_user),
                    text=(
                        f"<b>Hᴇʏ {user.mention}\n\n"
                        f"Yᴏᴜʀ Rᴇǫᴜᴇsᴛ <code>{content}</code> ɪs Nᴏᴛ Aᴠᴀɪʟᴀʙʟᴇ ɪɴ Hɪɴᴅɪ ʀɪɢʜᴛ ɴᴏᴡ. Sᴏ ᴏᴜʀ ᴍᴏᴅᴇʀᴀᴛᴏʀs ᴄᴀɴ'ᴛ ᴜᴘʟᴏᴀᴅ ɪᴛ\n\n"
                        f"#Hɪɴᴅɪ_ɴᴏᴛ_ᴀᴠᴀɪʟᴀʙʟᴇ ❌</b>"
                    ),
                    reply_markup=InlineKeyboardMarkup(btn2)
                )
            except UserIsBlocked:
                await client.send_message(
                    chat_id=int(SUPPORT_CHAT_ID),
                    text=(
                        f"<u>Hᴇʏ {user.mention}</u>\n\n"
                        f"<b><code>{content}</code> ɪs Nᴏᴛ Aᴠᴀɪʟᴀʙʟᴇ ɪɴ Hɪɴᴅɪ ʀɪɢʜᴛ ɴᴏᴡ. Sᴏ ᴏᴜʀ ᴍᴏᴅᴇʀᴀᴛᴏʀs ᴄᴀɴ'ᴛ ᴜᴘʟᴏᴀᴅ ɪᴛ\n\n"
                        f"#Hɪɴᴅɪ_ɴᴏᴛ_ᴀᴠᴀɪʟᴀʙʟᴇ ❌\n\n"
                        f"<small>Bʟᴏᴄᴋᴇᴅ? Uɴʙʟᴏᴄᴋ ᴛʜᴇ ʙᴏᴛ ᴛᴏ ʀᴇᴄᴇɪᴠᴇ ᴍᴇꜱꜱᴀɢᴇꜱ.</small></b>"
                    ),
                    reply_markup=InlineKeyboardMarkup(btn2)
                )
        else:
            await query.answer("Yᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ sᴜғғɪᴄɪᴀɴᴛ ʀɪɢʜᴛs ᴛᴏ ᴅᴏ ᴛʜɪs !", show_alert=True)

    elif query.data.startswith("uploaded"):
        ident, from_user = query.data.split("#")
        btn = [[
            InlineKeyboardButton(
                "🟢 ᴜᴘʟᴏᴀᴅᴇᴅ 🟢", callback_data=f"upalert#{from_user}")
        ]]
        btn2 = [[
            InlineKeyboardButton('📢 ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ', url=link.invite_link),
            InlineKeyboardButton("👁 ᴠɪᴇᴡ ꜱᴛᴀᴛᴜs", url=f"{query.message.link}")
        ], [
            InlineKeyboardButton("🔍 sᴇᴀʀᴄʜ ʜᴇʀᴇ", url=GRP_LNK)
        ]]
        if query.from_user.id in ADMINS:
            user = await client.get_users(from_user)
            reply_markup = InlineKeyboardMarkup(btn)
            content = query.message.text
            await query.message.edit_text(f"<b><strike>{content}</strike></b>")
            await query.message.edit_reply_markup(reply_markup)
            await query.answer("Sᴇᴛ ᴛᴏ Uᴘʟᴏᴀᴅᴇᴅ !")
            content = extract_request_content(query.message.text)
            try:
                await client.send_message(
                    chat_id=int(from_user),
                    text=(
                        f"<b>Hᴇʏ {user.mention},\n\n"
                        f"<u>{content}</u> Yᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ʜᴀꜱ ʙᴇᴇɴ ᴜᴘʟᴏᴀᴅᴇᴅ ʙʏ ᴏᴜʀ ᴍᴏᴅᴇʀᴀᴛᴏʀs.\n"
                        f"Kɪɴᴅʟʏ sᴇᴀʀᴄʜ ɪɴ ᴏᴜʀ Gʀᴏᴜᴘ.</b>\n\n"
                        f"#Uᴘʟᴏᴀᴅᴇᴅ✅"
                    ),
                    reply_markup=InlineKeyboardMarkup(btn2)
                )
            except UserIsBlocked:
                await client.send_message(
                    chat_id=int(SUPPORT_CHAT_ID),
                    text=(
                        f"<u>{content}</u>\n\n"
                        f"<b>Hᴇʏ {user.mention}, Yᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ʜᴀꜱ ʙᴇᴇɴ ᴜᴘʟᴏᴀᴅᴇᴅ ʙʏ ᴏᴜʀ ᴍᴏᴅᴇʀᴀᴛᴏʀs."
                        f"Kɪɴᴅʟʏ sᴇᴀʀᴄʜ ɪɴ ᴏᴜʀ Gʀᴏᴜᴘ.</b>\n\n"
                        f"#Uᴘʟᴏᴀᴅᴇᴅ✅\n\n"
                        f"<small>Bʟᴏᴄᴋᴇᴅ? Uɴʙʟᴏᴄᴋ ᴛʜᴇ ʙᴏᴛ ᴛᴏ ʀᴇᴄᴇɪᴠᴇ ᴍᴇꜱꜱᴀɢᴇꜱ.</small>"
                    ),
                    reply_markup=InlineKeyboardMarkup(btn2)
                )
        else:
            await query.answer("Yᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ sᴜғғɪᴄɪᴀɴᴛ ʀɪɢᴛs ᴛᴏ ᴅᴏ ᴛʜɪs !", show_alert=True)

    elif query.data.startswith("already_available"):
        ident, from_user = query.data.split("#")
        btn = [[
            InlineKeyboardButton("✅ ᴀʟʀᴇᴀᴅʏ ᴀᴠᴀɪʟᴀʙʟᴇ",
                                 callback_data=f"alalert#{from_user}")
        ]]
        btn2 = [[
            InlineKeyboardButton('📢 ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ', url=link.invite_link),
            InlineKeyboardButton("👁 ᴠɪᴇᴡ ꜱᴛᴀᴛᴜs", url=f"{query.message.link}")
        ], [
            InlineKeyboardButton("🔍 sᴇᴀʀᴄʜ ʜᴇʀᴇ", url=GRP_LNK)
        ]]
        if query.from_user.id in ADMINS:
            user = await client.get_users(from_user)
            reply_markup = InlineKeyboardMarkup(btn)
            content = query.message.text
            await query.message.edit_text(f"<b><strike>{content}</strike></b>")
            await query.message.edit_reply_markup(reply_markup)
            await query.answer("Sᴇᴛ ᴛᴏ Aʟʀᴇᴀᴅʏ Aᴠᴀɪʟᴀʙʟᴇ !")
            content = extract_request_content(query.message.text)
            try:
                await client.send_message(
                    chat_id=int(from_user),
                    text=(
                        f"<b>Hᴇʏ {user.mention},\n\n"
                        f"<u>{content}</u> Yᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ɪꜱ ᴀʟʀᴇᴀᴅʏ ᴀᴠᴀɪʟᴀʙʟᴇ ɪɴ ᴏᴜʀ ʙᴏᴛ'ꜱ ᴅᴀᴛᴀʙᴀꜱᴇ.\n"
                        f"Kɪɴᴅʟʏ sᴇᴀʀᴄʜ ɪɴ ᴏᴜʀ Gʀᴏᴜᴘ.</b>\n\n"
                        f"#Aᴠᴀɪʟᴀʙʟᴇ 💗"
                    ),
                    reply_markup=InlineKeyboardMarkup(btn2)
                )
            except UserIsBlocked:
                await client.send_message(
                    chat_id=int(SUPPORT_CHAT_ID),
                    text=(
                        f"<b>Hᴇʏ {user.mention},\n\n"
                        f"<u>{content}</u> Yᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ɪꜱ ᴀʟʀᴇᴀᴅʏ ᴀᴠᴀɪʟᴀʙʟᴇ ɪɴ ᴏᴜʀ ʙᴏᴛ'ꜱ ᴅᴀᴛᴀʙᴀꜱᴇ.\n"
                        f"Kɪɴᴅʟʏ sᴇᴀʀᴄʜ ɪɴ ᴏᴜʀ Gʀᴏᴜᴘ.</b>\n\n"
                        f"#Aᴠᴀɪʟᴀʙʟᴇ 💗\n"
                        f"<small>Bʟᴏᴄᴋᴇᴅ? Uɴʙʟᴏᴄᴋ ᴛʜᴇ ʙᴏᴛ ᴛᴏ ʀᴇᴄᴇɪᴠᴇ ᴍᴇꜱꜱᴀɢᴇꜱ.</small></i>"
                    ),
                    reply_markup=InlineKeyboardMarkup(btn2)
                )
        else:
            await query.answer("Yᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ sᴜғғɪᴄɪᴀɴᴛ ʀɪɢᴛs ᴛᴏ ᴅᴏ ᴛʜɪs !", show_alert=True)

    elif query.data.startswith("alalert"):
        ident, from_user = query.data.split("#")
        if int(query.from_user.id) == int(from_user):
            user = await client.get_users(from_user)
            await query.answer(
                f"Hᴇʏ {user.first_name}, Yᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ɪꜱ Aʟʀᴇᴀᴅʏ Aᴠᴀɪʟᴀʙʟᴇ ✅",
                show_alert=True
            )
        else:
            await query.answer("Yᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ sᴜғғɪᴄɪᴇɴᴛ ʀɪɢʜᴛs ᴛᴏ ᴅᴏ ᴛʜɪs ❌", show_alert=True)

    elif query.data.startswith("upalert"):
        ident, from_user = query.data.split("#")
        if int(query.from_user.id) == int(from_user):
            user = await client.get_users(from_user)
            await query.answer(
                f"Hᴇʏ {user.first_name}, Yᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ɪꜱ Uᴘʟᴏᴀᴅᴇᴅ 🔼",
                show_alert=True
            )
        else:
            await query.answer("Yᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ sᴜғғɪᴄɪᴇɴᴛ ʀɪɢʜᴛs ᴛᴏ ᴅᴏ ᴛʜɪs ❌", show_alert=True)

    elif query.data.startswith("unalert"):
        ident, from_user = query.data.split("#")
        if int(query.from_user.id) == int(from_user):
            user = await client.get_users(from_user)
            await query.answer(
                f"Hᴇʏ {user.first_name}, Yᴏᴜʀ ʀᴇǫᴜᴇꜱᴛ ɪꜱ Uɴᴀᴠᴀɪʟᴀʙʟᴇ ⚠️",
                show_alert=True
            )
        else:
            await query.answer("Yᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ sᴜғғɪᴄɪᴇɴᴛ ʀɪɢʜᴛs ᴛᴏ ᴅᴏ ᴛʜɪs ❌", show_alert=True)

    elif query.data.startswith("hnalert"):
        ident, from_user = query.data.split("#")  # Hindi Not Available
        if int(query.from_user.id) == int(from_user):
            user = await client.get_users(from_user)
            await query.answer(
                f"Hᴇʏ {user.first_name}, Tʜɪꜱ ɪꜱ Nᴏᴛ Aᴠᴀɪʟᴀʙʟᴇ ɪɴ Hɪɴᴅɪ ❌",
                show_alert=True
            )
        else:
            await query.answer("Nᴏᴛ ᴀʟʟᴏᴡᴇᴅ — ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴛʜᴇ ʀᴇǫᴜᴇꜱᴛᴇʀ ❌", show_alert=True)

    elif query.data.startswith("nralert"):
        ident, from_user = query.data.split("#")  # Not Released
        if int(query.from_user.id) == int(from_user):
            user = await client.get_users(from_user)
            await query.answer(
                f"Hᴇʏ {user.first_name}, Tʜᴇ Mᴏᴠɪᴇ/ꜱʜᴏᴡ ɪꜱ Nᴏᴛ Rᴇʟᴇᴀꜱᴇᴅ Yᴇᴛ 🆕",
                show_alert=True
            )
        else:
            await query.answer("Yᴏᴜ ᴄᴀɴ'ᴛ ᴅᴏ ᴛʜɪꜱ ᴀꜱ ʏᴏᴜ ᴀʀᴇ ɴᴏᴛ ᴛʜᴇ ᴏʀɪɢɪɴᴀʟ ʀᴇǫᴜᴇꜱᴛᴇʀ ❌", show_alert=True)

    elif query.data.startswith("wsalert"):
        ident, from_user = query.data.split("#")  # Wrong Spelling
        if int(query.from_user.id) == int(from_user):
            user = await client.get_users(from_user)
            await query.answer(
                f"Hᴇʏ {user.first_name}, Yᴏᴜʀ Rᴇǫᴜᴇꜱᴛ ᴡᴀꜱ ʀᴇᴊᴇᴄᴛᴇᴅ ᴅᴜᴇ ᴛᴏ ᴡʀᴏɴɢ sᴘᴇʟʟɪɴɢ ❗",
                show_alert=True
            )
        else:
            await query.answer("Yᴏᴜ ᴅᴏɴ'ᴛ ʜᴀᴠᴇ ᴘᴇʀᴍɪssɪᴏɴ ᴛᴏ sᴇᴇ ᴛʜɪꜱ ❌", show_alert=True)

    elif RoaroicData.startswith("generate_stream_link"):
        _, file_id = RoaroicData.split(":", 1)
        if STREAM_MODE and PREMIUM_STREAM_MODE and query.from_user.id not in ADMINS and not await db.has_premium_access(query.from_user.id):
            return await query.answer("🔒 Stream / Fast Download is for Premium users only. Check /plan", show_alert=True)
        # Telegram only accepts public http(s) hosts in URL buttons. If FQDN / RENDER_EXTERNAL_HOSTNAME
        # is not configured, URL becomes https://0.0.0.0/ and every button below gets rejected.
        if any(h in URL for h in ("0.0.0.0", "127.0.0.1", "localhost", "None")):
            logger.error(f"Stream URL is invalid ({URL}). Set the FQDN env var to your public domain.")
            return await query.answer(
                "⚠️ Stream server URL is not configured.\nAdmin: set FQDN env var to your public domain.",
                show_alert=True
            )
        try:
            await query.answer(MSG_ALRT)
        except Exception:
            pass
        try:
            user_id = query.from_user.id
            username = query.from_user.mention
            log_msg = await client.send_cached_media(chat_id=BIN_CHANNEL, file_id=file_id)
            name = get_name(log_msg)
            roaroicbot_stream = f"{URL}watch/{log_msg.id}/{quote_plus(name)}?hash={get_hash(log_msg)}"
            roaroicbot_download = f"{URL}{log_msg.id}/{quote_plus(name)}?hash={get_hash(log_msg)}"
        except Exception as e:
            logger.exception(e)
            await client.send_message(
                query.from_user.id,
                f"⚠️ Stream link generate nahi ho paya.\n\n<code>{e}</code>\n\nAdmin: BIN_CHANNEL check karo (bot admin hona chahiye).",
                parse_mode=enums.ParseMode.HTML
            )
            return
        # 1) Give the user their buttons first - this is what they clicked for.
        roaroicbot = None
        try:
            roaroicbot = await query.edit_message_reply_markup(
                reply_markup=InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton("🚀 Download ", url=roaroicbot_download),
                        InlineKeyboardButton('▶️ ᴡᴀᴛᴄʜ', url=roaroicbot_stream)
                    ],
                    [
                        InlineKeyboardButton('📌 ᴊᴏɪɴ ᴜᴘᴅᴀᴛᴇꜱ ᴄʜᴀɴɴᴇʟ 📌', url=UPDATE_CHNL_LNK)
                    ]
                ])
            )
        except MessageNotModified:
            pass
        except Exception as e:
            logger.exception(e)
            # buttons could not be edited -> send the links as a fresh message
            try:
                roaroicbot = await client.send_message(
                    query.from_user.id,
                    "🔗 ʏᴏᴜʀ ʟɪɴᴋꜱ ᴀʀᴇ ʀᴇᴀᴅʏ",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("🚀 Download ", url=roaroicbot_download),
                        InlineKeyboardButton('▶️ ᴡᴀᴛᴄʜ', url=roaroicbot_stream)
                    ]])
                )
            except Exception as e2:
                logger.exception(e2)
        # 2) Log message in BIN_CHANNEL is optional - never let it break the user flow.
        try:
            await log_msg.reply_text(
                text=f"•• ʟɪɴᴋ ɢᴇɴᴇʀᴀᴛᴇᴅ ꜰᴏʀ ɪᴅ #{user_id} \n•• ᴜꜱᴇʀɴᴀᴍᴇ : {username} \n\n•• ᖴᎥᒪᗴ Nᗩᗰᗴ : {name}",
                quote=True,
                disable_web_page_preview=True,
                reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🚀 ꜰᴀsᴛ ᴅᴏᴡɴʟᴏᴀᴅ", url=roaroicbot_download),
                                                    InlineKeyboardButton('▶️ ᴡᴀᴛᴄʜ ᴏɴʟɪɴᴇ', url=roaroicbot_stream)]])
            )
        except Exception as e:
            logger.exception(e)
        if roaroicbot:
            await asyncio.sleep(DELETE_TIME)
            try:
                await roaroicbot.delete()
            except Exception:
                pass
        return


    elif query.data == "prestream":
        await query.answer(text=script.PRE_STREAM_ALERT, show_alert=True)
        roaroicbot = await client.send_photo(
            chat_id=query.message.chat.id,
            photo="https://i.ibb.co/whf8xF7j/photo-2025-07-26-10-42-46-7531339305176793100.jpg",
            caption=script.PRE_STREAM,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🚀 Buy Premium 🚀", callback_data="premium_info")]
            ])
        )
        await asyncio.sleep(DELETE_TIME)
        await roaroicbot.delete()


    elif query.data == "pagesn1":
        await query.answer(text=script.PAGE_TXT, show_alert=True)

    elif query.data == "sinfo":
        await query.answer(text=script.SINFO, show_alert=True)

    elif query.data == "start":
        language = await db.get_language(query.from_user.id)
        try:
            from plugins.commands import _send_language_home
            # Restore Home on the same menu message; normal Back must not delete/recreate it.
            await _send_language_home(client, query.message, query.from_user, language or "en", edit_existing=True)
        except Exception:
            logger.exception("Could not render localized home menu")
        await query.answer()

    elif query.data == "donation":
        buttons = [[
                InlineKeyboardButton('🌲 Sᴇɴᴅ Dᴏɴᴀᴛᴇ Sᴄʀᴇᴇɴsʜᴏᴛ Hᴇʀᴇ', url=OWNER_LNK)
            ],[
                InlineKeyboardButton('⇍ ʙᴀᴄᴋ ⇏', callback_data='about')
            ]]
        reply_markup = InlineKeyboardMarkup(buttons)
        await query.message.edit_text(text="● ◌ ◌")
        await query.message.edit_text(text="● ● ◌")
        await query.message.edit_text(text="● ● ●")
        reply_markup = InlineKeyboardMarkup(buttons)
        await client.edit_message_media(
            query.message.chat.id,
            query.message.id,
            InputMediaPhoto('https://graph.org/file/99eebf5dbe8a134f548e0.jpg')
        )
        await query.message.edit_text(
            text=script.ROAROIC_DONATION.format(query.from_user.mention, QR_CODE, OWNER_UPI_ID),
            reply_markup=reply_markup,
            parse_mode=enums.ParseMode.HTML
        )

    elif query.data == "help":
        buttons = [[
            InlineKeyboardButton('💬 ' + await _ui_label(query.from_user.id, 'chat'), callback_data='ct:start')
        ],[
            InlineKeyboardButton('⇋ ' + await _ui_label(query.from_user.id, 'home') + ' ⇋', callback_data='start')
        ]]
        reply_markup = InlineKeyboardMarkup(buttons)
        await query.message.edit_text(
            text=script.HELP_TXT,
            reply_markup=reply_markup,
            parse_mode=enums.ParseMode.HTML
        )
    
    elif query.data == "about":
        buttons = [[
            InlineKeyboardButton('‼️ ' + await _ui_label(query.from_user.id, 'disclaimer') + ' ‼️', callback_data='disclaimer'),
            InlineKeyboardButton ('🪔 ' + await _ui_label(query.from_user.id, 'source'), callback_data='source'),
        ],[
            InlineKeyboardButton(await _ui_label(query.from_user.id, 'donation') + ' 💰', callback_data='donation'),
            InlineKeyboardButton('💬 ' + await _ui_label(query.from_user.id, 'chat'), callback_data='ct:start'),
        ],[
            InlineKeyboardButton('⇋ ' + await _ui_label(query.from_user.id, 'home') + ' ⇋', callback_data='start')
        ]]
        reply_markup = InlineKeyboardMarkup(buttons)
        await query.message.edit_text(
            text=script.ABOUT_TXT.format(temp.U_NAME, temp.B_NAME, OWNER_LNK),
            reply_markup=reply_markup,
            disable_web_page_preview=True,
            parse_mode=enums.ParseMode.HTML
        )

    elif query.data == "give_trial":
        try:
            user_id = query.from_user.id
            if await db.has_premium_access(user_id):
                await query.answer("👑 ʏᴏᴜ ᴀʟʀᴇᴀᴅʏ ʜᴀᴠᴇ ᴀɴ ᴀᴄᴛɪᴠᴇ ᴘʀᴇᴍɪᴜᴍ ᴘʟᴀɴ !\n\n📌 ᴄʜᴇᴄᴋ : /myplan", show_alert=True)
                return
            has_free_trial = await db.check_trial_status(user_id)
            if has_free_trial:
                await query.answer(
                    "🚸 ʏᴏᴜ'ᴠᴇ ᴀʟʀᴇᴀᴅʏ ᴄʟᴀɪᴍᴇᴅ ʏᴏᴜʀ ꜰʀᴇᴇ ᴛʀɪᴀʟ ᴏɴᴄᴇ !\n\n📌 ᴄʜᴇᴄᴋᴏᴜᴛ ᴏᴜʀ ᴘʟᴀɴꜱ ʙʏ : /plan",
                    show_alert=True
                )
                return
            else:
                await db.give_free_trial(user_id)
                await query.answer("✅ Trial activated!", show_alert=True)

                msg = await client.send_photo(
                    chat_id=query.message.chat.id,
                    photo="https://i.ibb.co/0jC8MSDZ/photo-2025-07-26-10-42-36-7531339283701956616.jpg",
                    caption=(
                        "<b>🥳 ᴄᴏɴɢʀᴀᴛᴜʟᴀᴛɪᴏɴꜱ\n\n"
                        "🎉 ʏᴏᴜ ᴄᴀɴ ᴜsᴇ ꜰʀᴇᴇ ᴛʀᴀɪʟ ꜰᴏʀ <u>5 ᴍɪɴᴜᴛᴇs</u> ꜰʀᴏᴍ ɴᴏᴡ !\n\n"
                        "ɴᴇᴇᴅ ᴘʀᴇᴍɪᴜᴍ 👉🏻 /plan</b>"
                    ),
                    parse_mode=enums.ParseMode.HTML,
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("🚀 Buy Premium 🚀", callback_data="premium_info")
                    ]])
                )
                await asyncio.sleep(DELETE_TIME)
                return await msg.delete()
        except Exception as e:
            logging.exception("Error in give_trial callback")



    elif query.data == "source":
        buttons = [[
            InlineKeyboardButton(await _ui_label(query.from_user.id, 'admin') + ' 📜', callback_data='ct:start'),
            InlineKeyboardButton('⇋ ' + await _ui_label(query.from_user.id, 'back') + ' ⇋', callback_data='about')
        ]]
        reply_markup = InlineKeyboardMarkup(buttons)
        await query.message.edit_text(
            text=script.SOURCE_TXT,
            reply_markup=reply_markup,
            parse_mode=enums.ParseMode.HTML
        )

    elif query.data == "ɢʀᴏᴜᴘ":
        buttons = [[
            InlineKeyboardButton(await _ui_label(query.from_user.id, 'search_group'), url='https://t.me/+LoJSMzUmcmQ2NWFl'),
            InlineKeyboardButton(await _ui_label(query.from_user.id, 'movie_group'), url='https://t.me/+LoJSMzUmcmQ2NWFl') 
        ],[
            InlineKeyboardButton('⇋ ' + await _ui_label(query.from_user.id, 'home') + ' ⇋', callback_data='start')
        ]]
        reply_markup = InlineKeyboardMarkup(buttons)
        await query.message.edit_text(
            text=script.GROUP_TXT,
            reply_markup=reply_markup,
            parse_mode=enums.ParseMode.HTML
        ) 
    
    elif query.data == "channel":
        buttons = [[
            InlineKeyboardButton(await _ui_label(query.from_user.id, 'update_channel') + ' ִֶָ🔄', url='https://t.me/+lxxH2tOszhQ2ZTE1'),
            InlineKeyboardButton(await _ui_label(query.from_user.id, 'main_channel') + ' ִֶָ🍿', url='https://t.me/FilmsChor'),
            InlineKeyboardButton(await _ui_label(query.from_user.id, 'movie_group') + ' 🎟️', url='https://t.me/+LoJSMzUmcmQ2NWFl') 
        ], [ InlineKeyboardButton('⇋ ʙᴀᴄᴋ ⇋', callback_data='start')
        ]]
        reply_markup = InlineKeyboardMarkup(buttons)
        await query.message.edit_text(
            text=script.CHANNEL_TXT,
            reply_markup=reply_markup,
            parse_mode=enums.ParseMode.HTML
        )

    elif query.data == "ref_point":
        await query.answer(f'You Have: {referdb.get_refer_points(query.from_user.id)} Refferal points.', show_alert=True)

    elif query.data == "disclaimer":
            btn = [[
                    InlineKeyboardButton("⇋ ʙᴀᴄᴋ ⇋", callback_data="about")
                  ]]
            reply_markup = InlineKeyboardMarkup(btn)
            await query.message.edit_text(
                text=(script.DISCLAIMER_TXT),
                reply_markup=reply_markup,
                parse_mode=enums.ParseMode.HTML
            )

    elif query.data == "premium_info":
        try:
            btn = [[
                InlineKeyboardButton('• ' + await _ui_label(query.from_user.id, 'buy') + ' •', callback_data='buy_info'),
            ],[
                InlineKeyboardButton('• ' + await _ui_label(query.from_user.id, 'refer') + ' •', callback_data='reffff'),
                InlineKeyboardButton(await _ui_label(query.from_user.id, 'trial') + ' •', callback_data='give_trial')
            ],[
                InlineKeyboardButton('⇋ ' + await _ui_label(query.from_user.id, 'home') + ' ⇋', callback_data='start')
            ]]
            reply_markup = InlineKeyboardMarkup(btn)
            await client.edit_message_media(
                chat_id=query.message.chat.id,
                message_id=query.message.id,
                media=InputMediaPhoto(media=SUBSCRIPTION, caption=script.BPREMIUM_TXT, parse_mode=enums.ParseMode.HTML),
                reply_markup=reply_markup
            )
        except Exception as e:
            logging.exception("Exception in 'premium_info' callback")


    elif query.data == "buy_info":
        try:
            btn = [[
                InlineKeyboardButton(await _ui_label(query.from_user.id, 'star'), callback_data='star_info'),
                InlineKeyboardButton(await _ui_label(query.from_user.id, 'upi'), callback_data='upi_info')
            ],[
                InlineKeyboardButton('⇋ ' + await _ui_label(query.from_user.id, 'premium') + ' ⇋', callback_data='premium_info')
            ]]
            reply_markup = InlineKeyboardMarkup(btn)
            await client.edit_message_media(
                chat_id=query.message.chat.id,
                message_id=query.message.id,
                media=InputMediaPhoto(media=SUBSCRIPTION, caption=script.PREMIUM_TEXT, parse_mode=enums.ParseMode.HTML),
                reply_markup=reply_markup
            )
        except Exception as e:
            logging.exception("Exception in 'buy_info' callback")

    elif query.data == "upi_info":
        try:
            btn = [[
                InlineKeyboardButton('• ' + await _ui_label(query.from_user.id, 'send_payment') + ' •', callback_data='ct:start'),
            ],[
                InlineKeyboardButton('⇋ ʙᴀᴄᴋ ⇋', callback_data='buy_info')
            ]]
            reply_markup = InlineKeyboardMarkup(btn)
            await client.edit_message_media(
                chat_id=query.message.chat.id,
                message_id=query.message.id,
                media=InputMediaPhoto(media=SUBSCRIPTION, caption=script.PREMIUM_UPI_TEXT.format(OWNER_UPI_ID), parse_mode=enums.ParseMode.HTML),
                reply_markup=reply_markup
            )
        except Exception as e:
            logging.exception("Exception in 'upi_info' callback")

    elif query.data == "star_info":
        try:
            btn = [
                InlineKeyboardButton(f"{stars}⭐", callback_data=f"buy_{stars}")
                for stars, days in STAR_PREMIUM_PLANS.items()
            ]
            buttons = [btn[i:i + 2] for i in range(0, len(btn), 2)]
            buttons.append([InlineKeyboardButton("⬅️ ʙᴀᴄᴋ", callback_data="buy_info")])
            reply_markup = InlineKeyboardMarkup(buttons)
            await client.edit_message_media(
                chat_id=query.message.chat.id,
                message_id=query.message.id,
                media=InputMediaPhoto(media=SUBSCRIPTION, caption=script.PREMIUM_STAR_TEXT, parse_mode=enums.ParseMode.HTML),
                reply_markup=reply_markup
            )
        except Exception as e:
            logging.exception("Exception in 'star' callback")


    elif query.data.startswith("grp_pm"):
        _, grp_id = query.data.split("#")
        user_id = query.from_user.id if query.from_user else None
        if not await is_check_admin(client, int(grp_id), user_id):
            return await query.answer(script.NT_ADMIN_ALRT_TXT, show_alert=True)

        btn = await group_setting_buttons(int(grp_id))
        roaroicbot_grp = await client.get_chat(int(grp_id))
        await query.message.edit(text=f"ᴄʜᴀɴɢᴇ ʏᴏᴜʀ ɢʀᴏᴜᴘ ꜱᴇᴛᴛɪɴɢꜱ ✅\nɢʀᴏᴜᴘ ɴᴀᴍᴇ - '{roaroicbot_grp.title}'</b>⚙", reply_markup=InlineKeyboardMarkup(btn))

    elif query.data.startswith("removegrp"):
        user_id = query.from_user.id
        data = query.data
        grp_id = int(data.split("#")[1])
        if not await is_check_admin(client, grp_id, query.from_user.id):
            return await query.answer(script.NT_ADMIN_ALRT_TXT, show_alert=True)
        await db.remove_group_connection(grp_id, user_id)
        await query.answer("Group removed from your connections.", show_alert=True)
        connected_groups = await db.get_connected_grps(user_id)
        if not connected_groups:
            await query.edit_message_text("Nᴏ Cᴏɴɴᴇᴄᴛᴇᴅ Gʀᴏᴜᴘs Fᴏᴜɴᴅ .")
            return
        group_list = []
        for group in connected_groups:
            try:
                Chat = await client.get_chat(group)
                group_list.append([
                    InlineKeyboardButton(
                        text=Chat.title, callback_data=f"grp_pm#{Chat.id}")
                ])
            except Exception as e:
                print(f"Error In PM Settings Button - {e}")
                pass
        await query.edit_message_text(
            "⚠️ ꜱᴇʟᴇᴄᴛ ᴛʜᴇ ɢʀᴏᴜᴘ ᴡʜᴏꜱᴇ ꜱᴇᴛᴛɪɴɢꜱ ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ ᴄʜᴀɴɢᴇ.\n\n"
            "ɪꜰ ʏᴏᴜʀ ɢʀᴏᴜᴘ ɪꜱ ɴᴏᴛ ꜱʜᴏᴡɪɴɢ ʜᴇʀᴇ,\n"
            "ᴜꜱᴇ /reload ɪɴ ᴛʜᴀᴛ ɢʀᴏᴜᴘ ᴀɴᴅ ɪᴛ ᴡɪʟʟ ᴀᴘᴘᴇᴀʀ ʜᴇʀᴇ.",
            reply_markup=InlineKeyboardMarkup(group_list)
        )

    elif query.data.startswith("setgs"):
        ident, set_type, status, grp_id = query.data.split("#")
        userid = query.from_user.id if query.from_user else None
        if not await is_check_admin(client, int(grp_id), userid):
            await query.answer(script.NT_ADMIN_ALRT_TXT, show_alert=True)
            return
        if status == "True":
            await save_group_settings(int(grp_id), set_type, False)
            await query.answer("ᴏꜰꜰ ✗")
        else:
            await save_group_settings(int(grp_id), set_type, True)
            await query.answer("ᴏɴ ✓")
        settings = await get_settings(int(grp_id))
        if settings is not None:
            btn = await group_setting_buttons(int(grp_id))
            reply_markup = InlineKeyboardMarkup(btn)
            await query.message.edit_reply_markup(reply_markup)
    try:
        await query.answer(MSG_ALRT)
    except Exception:
        pass


async def auto_filter(client, msg, spoll=False):
    is_prem = await _user_is_premium(getattr(getattr(msg, 'from_user', None), 'id', None))
    """
    Core auto_filter logic with timing/debug logging removed.
    """
    curr_time = datetime.now(pytz.timezone('Asia/Kolkata')).time()

    async def _schedule_delete(sent_obj, orig_msg, delay):
        try:
            await asyncio.sleep(delay)
            try:
                await sent_obj.delete()
            except Exception:
                pass
            try:
                await orig_msg.delete()
            except Exception:
                pass
        except Exception:
            # ignore scheduling errors
            pass

    # initialize to avoid NameError if reply_sticker fails
    m = None

    try:
        if not spoll:
            message = msg
            if message.text.startswith("/"):
                return
            if re.findall(r"((^\/|^,|^!|^\.|^[\U0001F600-\U000E007F]).*)", message.text):
                return
            if len(message.text) < 100:
                message_text = message.text or ""
                search = message_text.lower()

                stick_id = "CAACAgIAAxkBAAEPhm5o439f8A4sUGO2VcnBFZRRYxAxmQACtCMAAphLKUjeub7NKlvk2TYE"
                keyboard = InlineKeyboardMarkup(
                    [[InlineKeyboardButton(f'🔎 sᴇᴀʀᴄʜɪɴɢ {search}', callback_data="hiding")]]
                )
                try:
                    m = await message.reply_sticker(sticker=stick_id, reply_markup=keyboard)
                except Exception as e:
                    logger.exception("reply_sticker failed: %s", e)

                find = search.split(" ")
                search = ""
                removes = ["in", "upload", "series", "full",
                           "horror", "thriller", "mystery", "print", "file"]
                for x in find:
                    if x in removes:
                        continue
                    else:
                        search = search + x + " "
                search = re.sub(r"\b(pl(i|e)*?(s|z+|ease|se|ese|(e+)s(e)?)|((send|snd|giv(e)?|gib)(\sme)?)|movie(s)?|new|latest|bro|bruh|broh|helo|that|find|dubbed|link|venum|iruka|pannunga|pannungga|anuppunga|anupunga|anuppungga|anupungga|film|undo|kitti|kitty|tharu|kittumo|kittum|movie|any(one)|with\ssubtitle(s)?)", "", search, flags=re.IGNORECASE)
                search = re.sub(r"\s+", " ", search).strip()
                search = search.replace("-", " ")
                search = search.replace(":", "")

                files, offset, total_results = await get_search_results(message.chat.id, search, offset=0, filter=True)

                settings = await get_settings(message.chat.id)
                if not files:
                    if settings.get("spell_check"):
                        ai_sts = await m.edit('🤖 ᴘʟᴇᴀꜱᴇ ᴡᴀɪᴛ, ᴀɪ ɪꜱ ᴄʜᴇᴄᴋɪɴɢ ʏᴏᴜʀ ꜱᴘᴇʟʟɪɴɢ...')
                        is_misspelled = await ai_spell_check(chat_id=message.chat.id, wrong_name=search)

                        if is_misspelled:
                            await ai_sts.edit(f'✅ Aɪ Sᴜɢɢᴇsᴛᴇᴅ: <code>{is_misspelled}</code>\n🔍 Searching for it...')
                            message.text = is_misspelled
                            await ai_sts.delete()
                            return await auto_filter(client, message)
                        await ai_sts.delete()
                        result = await advantage_spell_chok(client, message)
                        return result
                    else:
                        try:
                            if m:
                                await m.delete()
                        except Exception:
                            pass
                        result = await advantage_spell_chok(client, message)
                        return result
            else:
                return
        else:
            # spoll branch
            message = msg.message.reply_to_message
            search, files, offset, total_results = spoll
            m = await message.reply_text(f'🔎 sᴇᴀʀᴄʜɪɴɢ {search}', reply_to_message_id=message.id)
            settings = await get_settings(message.chat.id)
            await msg.message.delete()

        key = f"{message.chat.id}-{message.id}"
        FRESH[key] = search
        temp.GETALL[key] = files
        temp.SHORT[message.from_user.id] = message.chat.id

        if settings.get('button'):
            btn = [
                [
                    InlineKeyboardButton(text=f"🎬 [{get_size(file.file_size)}] " + clean_filename(
                        file.file_name), callback_data=f'file#{file.file_id}'),
                ]
                for file in files
            ]
            btn.insert(0,
                       [
                           InlineKeyboardButton(
                               f"🎬 {await _ui_label(message.from_user.id, 'quality')}", callback_data=f"qualities#{key}"),
                           InlineKeyboardButton(
                               f"🌐 {await _ui_label(message.from_user.id, 'audio')}", callback_data=f"languages#{key}"),
                           InlineKeyboardButton(
                               f"📺 {await _ui_label(message.from_user.id, 'season')}",  callback_data=f"seasons#{key}")
                       ]
                       )
            btn.insert(0,
                       [
                           *_ad_btn(is_prem),
                           _sendall_btn(key, is_prem)

                       ])
        else:
            btn = []
            btn.insert(0,
                       [
                           InlineKeyboardButton(
                               f"🎬 {await _ui_label(message.from_user.id, 'quality')}", callback_data=f"qualities#{key}"),
                           InlineKeyboardButton(
                               f"🌐 {await _ui_label(message.from_user.id, 'audio')}", callback_data=f"languages#{key}"),
                           InlineKeyboardButton(
                               f"📺 {await _ui_label(message.from_user.id, 'season')}",  callback_data=f"seasons#{key}")
                       ]
                       )
            btn.insert(0,
                       [
                           *_ad_btn(is_prem),
                           _sendall_btn(key, is_prem)
                       ])

        if offset != "":
            req = message.from_user.id if message.from_user else 0
            if ULTRA_FAST_MODE:
                btn.append(
                    [InlineKeyboardButton(f"📄 {await _ui_label(message.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                        text=f"1 / {max(math.ceil(int(total_results)/10), 1)}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(message.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{offset}")]
                )
            else:
                try:
                    if settings['max_btn']:
                        btn.append(
                            [InlineKeyboardButton(f"📄 {await _ui_label(message.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                                text=f"📑 1 / {math.ceil(int(total_results)/10)}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(message.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{offset}")]
                        )
                    else:
                        btn.append(
                            [InlineKeyboardButton(f"📄 {await _ui_label(message.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                                text=f"📑 1 / {math.ceil(int(total_results)/int(MAX_B_TN))}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(message.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{offset}")]
                        )
                except KeyError:
                    await save_group_settings(message.chat.id, 'max_btn', True)
                    btn.append(
                        [InlineKeyboardButton(f"📄 {await _ui_label(message.from_user.id, 'page')}", callback_data="pages"), InlineKeyboardButton(
                            text=f"📑 1 / {math.ceil(int(total_results)/10)}", callback_data="pages"), InlineKeyboardButton(text=f"{await _ui_label(message.from_user.id, 'next')} ➡️", callback_data=f"next_{req}_{key}_{offset}")]
                    )
        else:
            btn.append([InlineKeyboardButton(
                text=f"↭ {await _ui_label(message.from_user.id, 'next')} ↭", callback_data="pages")])

        if settings.get('imdb'):
            imdb = await get_posterx(search, file=(files[0]).file_name) if TMDB_ON_SEARCH else await get_poster(search, file=(files[0]).file_name)
        else:
            imdb = None

        cur_time = datetime.now(pytz.timezone('Asia/Kolkata')).time()
        time_difference = timedelta(hours=cur_time.hour, minutes=cur_time.minute, seconds=(cur_time.second+(cur_time.microsecond/1000000))) - \
            timedelta(hours=curr_time.hour, minutes=curr_time.minute,
                      seconds=(curr_time.second+(curr_time.microsecond/1000000)))
        remaining_seconds = "{:.2f}".format(time_difference.total_seconds())

        TEMPLATE = script.IMDB_TEMPLATE_TXT
        settings = await get_settings(message.chat.id)
        if settings.get('template'):
            TEMPLATE = settings['template']

        if imdb:
            cap = TEMPLATE.format(
                query=search,
                title=imdb['title'],
                votes=imdb['votes'],
                aka=imdb["aka"],
                seasons=imdb["seasons"],
                box_office=imdb['box_office'],
                localized_title=imdb['localized_title'],
                kind=imdb['kind'],
                imdb_id=imdb["imdb_id"],
                cast=imdb['cast'],
                runtime=imdb['runtime'],
                countries=imdb['countries'],
                certificates=imdb['certificates'],
                languages=imdb['languages'],
                director=imdb['director'],
                writer=imdb['writer'],
                producer=imdb['producer'],
                composer=imdb['composer'],
                cinematographer=imdb['cinematographer'],
                music_team=imdb['music_team'],
                distributors=imdb['distributors'],
                release_date=imdb['release_date'],
                year=imdb['year'],
                genres=imdb['genres'],
                poster=imdb['poster'],
                plot=imdb['plot'] if settings.get('button') else "N/A",
                rating=imdb['rating'],
                url=imdb['url'],
                **locals()
            )
            temp.IMDB_CAP[message.from_user.id] = cap
            if not settings.get('button'):
                cap += "\n\n<b><u>Your Requested Files Are Here</u></b>\n\n"
                for idx, file in enumerate(files, start=1):
                    cap += f"<b>\n{idx}. <a href='https://telegram.me/{temp.U_NAME}?start=file_{message.chat.id}_{file.file_id}'>[{get_size(file.file_size)}] {clean_filename(file.file_name)}\n</a></b>"
        else:
            temp.IMDB_CAP[message.from_user.id] = None
            if ULTRA_FAST_MODE:
                if settings.get('button'):
                    cap = f"<b>🏷 ᴛɪᴛʟᴇ : <code>{search}</code>\n⏰ ʀᴇsᴜʟᴛ ɪɴ : <code>{remaining_seconds} Sᴇᴄᴏɴᴅs</code>\n\n📝 ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ : {message.from_user.mention}\n⚜️ ᴘᴏᴡᴇʀᴇᴅ ʙʏ : ⚡ {message.chat.title or temp.B_LINK or 'iP Update'} \n\n<u>Your Requested Files Are Here</u> \n\n</b>"
                else:
                    cap = f"<b>🏷 ᴛɪᴛʟᴇ : <code>{search}</code>\n⏰ ʀᴇsᴜʟᴛ ɪɴ : <code>{remaining_seconds} Sᴇᴄᴏɴᴅs</code>\n\n📝 ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ : {message.from_user.mention}\n⚜️ ᴘᴏᴡᴇʀᴇᴅ ʙʏ : ⚡ {message.chat.title or temp.B_LINK or 'iP Update'} \n\n<u>Your Requested Files Are Here</u> \n\n</b>"
                    for idx, file in enumerate(files, start=1):
                        cap += f"<b>\n{idx}. <a href='https://telegram.me/{temp.U_NAME}?start=file_{message.chat.id}_{file.file_id}'>[{get_size(file.file_size)}] {clean_filename(file.file_name)}\n</a></b>"
            else:
                if settings.get('button'):
                    cap = f"<b>🏷 ᴛɪᴛʟᴇ : <code>{search}</code>\n🧱 ᴛᴏᴛᴀʟ ꜰɪʟᴇꜱ : <code>{total_results}</code>\n⏰ ʀᴇsᴜʟᴛ ɪɴ : <code>{remaining_seconds} Sᴇᴄᴏɴᴅs</code>\n\n📝 ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ : {message.from_user.mention}\n⚜️ ᴘᴏᴡᴇʀᴇᴅ ʙʏ : ⚡ {message.chat.title or temp.B_LINK or 'iP Update'} \n\n<u>Your Requested Files Are Here</u> \n\n</b>"
                else:
                    cap = f"<b>🏷 ᴛɪᴛʟᴇ : <code>{search}</code>\n🧱 ᴛᴏᴛᴀʟ ꜰɪʟᴇꜱ : <code>{total_results}</code>\n⏰ ʀᴇsᴜʟᴛ ɪɴ : <code>{remaining_seconds} Sᴇᴄᴏɴᴅs</code>\n\n📝 ʀᴇǫᴜᴇsᴛᴇᴅ ʙʏ : {message.from_user.mention}\n⚜️ ᴘᴏᴡᴇʀᴇᴅ ʙʏ : ⚡ {message.chat.title or temp.B_LINK or 'iP Update'} \n\n<u>Your Requested Files Are Here</u> \n\n</b>"

                    for idx, file in enumerate(files, start=1):
                        cap += f"<b>\n{idx}. <a href='https://telegram.me/{temp.U_NAME}?start=file_{message.chat.id}_{file.file_id}'>[{get_size(file.file_size)}] {clean_filename(file.file_name)}\n</a></b>"

        sent = None
        try:
            if imdb and imdb.get('poster'):
                try:
                    if TMDB_ON_SEARCH:
                        photo = imdb.get('backdrop') if imdb.get('backdrop') and LANDSCAPE_POSTER else imdb.get('poster')
                    else:
                        photo = imdb.get('poster')
                    sent = await message.reply_photo(photo=photo, caption=cap, reply_markup=InlineKeyboardMarkup(btn), parse_mode=enums.ParseMode.HTML)
                    if m:
                        await m.delete()
                except (MediaEmpty, PhotoInvalidDimensions, WebpageMediaEmpty):
                    pic = imdb.get('poster')
                    poster = pic.replace('.jpg', "._V1_UX360.jpg")
                    sent = await message.reply_photo(photo=poster, caption=cap, reply_markup=InlineKeyboardMarkup(btn), parse_mode=enums.ParseMode.HTML)
                    if m:
                        await m.delete()
                except Exception as e:
                    logger.exception(e)
                    sent = await message.reply_text(text=cap, reply_markup=InlineKeyboardMarkup(btn), disable_web_page_preview=True, parse_mode=enums.ParseMode.HTML)
            else:
                sent = await message.reply_text(text=cap, reply_markup=InlineKeyboardMarkup(btn), disable_web_page_preview=True, parse_mode=enums.ParseMode.HTML)
                if m:
                    await m.delete()
        except Exception as e:
            logger.exception("Failed to send result: %s", e)
            return

        try:
            if settings.get('auto_delete'):
                asyncio.create_task(_schedule_delete(sent, message, DELETE_TIME))
        except KeyError:
            try:
                await save_group_settings(message.chat.id, 'auto_delete', True)
            except Exception:
                pass
            asyncio.create_task(_schedule_delete(sent, message, DELETE_TIME))
        return

    except Exception as e:
        logger.exception(e)
        return






async def ai_spell_check(chat_id, wrong_name):
    async def search_movie(wrong_name):
        search_results = imdb.search_movie(wrong_name)
        movie_list = [movie['title'] for movie in search_results]
        return movie_list
    movie_list = await search_movie(wrong_name)
    if not movie_list:
        return
    for _ in range(5):
        closest_match = process.extractOne(wrong_name, movie_list)
        if not closest_match or closest_match[1] <= 80:
            return
        movie = closest_match[0]
        files, _, _ = await get_search_results(chat_id=chat_id, query=movie)
        if files:
            return movie
        movie_list.remove(movie)


async def advantage_spell_chok(client, message):
    mv_id = message.id
    search = message.text
    chat_id = message.chat.id
    settings = await get_settings(chat_id)
    query = re.sub(
        r"\b(pl(i|e)*?(s|z+|ease|se|ese|(e+)s(e)?)|((send|snd|giv(e)?|gib)(\sme)?)|movie(s)?|new|latest|^h(e|a)?(l)*(o)*|mal(ayalam)?|t(h)?amil|file|that|find|und(o)*|kit(t(i|y)?)?o(w)?|thar(u)?(o)*w?|kittum(o)*|aya(k)*(um(o)*)?|full\smovie|any(one)|with\ssubtitle(s)?)",
        "", message.text, flags=re.IGNORECASE)
    query = query.strip() + " movie"
    try:
        movies = await get_poster(search, bulk=True)
    except:
        k = await message.reply(script.I_CUDNT.format(message.from_user.mention))
        await asyncio.sleep(60)
        await k.delete()
        try:
            await message.delete()
        except:
            pass
        return
    if not movies:
        google = search.replace(" ", "+")
        button = [
            [InlineKeyboardButton(
                "🔍 ᴄʜᴇᴄᴋ sᴘᴇʟʟɪɴɢ ᴏɴ ɢᴏᴏɢʟᴇ 🔍", url=f"https://www.google.com/search?q={google}")]
        ]
        k = await message.reply_text(text=script.I_CUDNT.format(search), reply_markup=InlineKeyboardMarkup(button), reply_to_message_id=message.id)
        await asyncio.sleep(60)
        await k.delete()
        try:
            await message.delete()
        except:
            pass
        return
    user = message.from_user.id if message.from_user else 0
    buttons = [
        [InlineKeyboardButton(text=movie.get('title'), callback_data=f"spol#{movie.movieID}#{user}")
         ] for movie in movies]

    buttons.append([InlineKeyboardButton(
        text="🚫 ᴄʟᴏsᴇ 🚫", callback_data='close_data')])
    d = await message.reply_text(text=script.CUDNT_FND.format(message.from_user.mention), reply_markup=InlineKeyboardMarkup(buttons), reply_to_message_id=message.id)
    await asyncio.sleep(60)
    await d.delete()
    try:
        await message.delete()
    except:
        pass
