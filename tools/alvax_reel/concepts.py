"""AlvaX "Design Yourself" Instagram reels: the stories they rotate through.

Scene kinds:
  ai      -> a cinematic AI picture ("prompt")
  mockup  -> the real AlvaX hoodie photo with a sample design printed in its real print area
             ("design": text + optional AI "emblem"; "pair": two colours side by side)
  screen  -> a real screenshot of alvaxpress.store/design ("step": product | design | review)
  cta     -> the end card (logo, alvaxpress.store/design, comment CUSTOM)
Voice text uses *stars* for the yellow keywords. People in AI pictures are always seen from behind.
"""

CTA_TEXT = "अपना पसंदीदा चुनिए *alvaxpress dot store* पर। और कस्टम डिज़ाइन चाहिए, तो हमें *व्हाट्सऐप* कीजिए।"

CONCEPTS = [
    {"id": "papa", "thumb": "पापा के लिए\n*ख़ास हुडी*", "hook": "पापा का बर्थडे? इस बार गिफ़्ट हो सिर्फ़ उनके लिए।",
     "caption": "Papa ka birthday aa raha hai? 🎂 Is baar watch ya shirt nahi, kuch aisa do jo sirf unke liye bana ho.\nUnki photo, aapke words, unka apna hoodie ❤️",
     "scenes": [
         {"kind": "ai", "text": "पापा का बर्थडे है, और गिफ़्ट फिर से वही *घड़ी या शर्ट*?",
          "prompt": "a young Indian woman seen from behind hiding a wrapped gift box behind her back, her Indian father in his fifties sitting on a sofa with his face completely hidden behind an open plain newspaper with no readable text, cosy Indian living room, warm evening light",
          "fx": [{"type": "label", "text": "Gift idea"}]},
         {"kind": "mockup", "text": "इस बार दीजिए ऐसा *हुडी*, जो सिर्फ़ उन्हीं के लिए बना हो।",
          "design": {"text": "WORLD'S BEST PAPA", "emblem": "a bold vintage badge illustration with a crown and a star, t-shirt print design, flat colours"},
          "color": 0, "fx": [{"type": "label", "text": "AlvaX Zip Hoodie"}]},
         {"kind": "ai", "text": "बस हमें *व्हाट्सऐप* पर फ़ोटो और नाम भेजिए, हम डिज़ाइन बनाकर दिखाएँगे।",
          "prompt": "close-up of hands holding a smartphone showing a chat app sending a photo of a folded black hoodie, no people on the screen, cosy room, warm light, no readable text",
          "fx": [{"type": "badge", "text": "WhatsApp us"}]},
         {"kind": "ai", "text": "और जब पापा इसे पहनेंगे, तो वो *मुस्कान* देखने लायक होगी।",
          "prompt": "an Indian father seen from behind wearing a black hoodie with a round star badge printed on the back, hugging his daughter whose face is hidden on his shoulder, birthday balloons, warm home light, no text"},
         {"kind": "cta", "text": CTA_TEXT}]},

    {"id": "couple", "thumb": "मैचिंग\n*हुडी*", "hook": "एनिवर्सरी आ रही है? गुलाब तो सब देते हैं।",
     "caption": "Anniversary aa rahi hai? 💑 Gulaab toh sab dete hain.\nIs baar do matching hoodies, aapki photo ya special date ke saath.",
     "scenes": [
         {"kind": "ai", "text": "*एनिवर्सरी* आ रही है? गुलाब तो सब देते हैं।",
          "prompt": "a young Indian couple seen from behind sitting on a hilltop at sunset sharing earphones, city lights far below, romantic warm light",
          "fx": [{"type": "label", "text": "Gift idea"}]},
         {"kind": "mockup", "text": "इस बार दीजिए *मैचिंग हुडी*, उस पर आपकी अपनी लाइन।",
          "pair": [{"color": 1, "design": {"text": "HIS"}}, {"color": 0, "design": {"text": "HERS"}}],
          "fx": [{"type": "label", "text": "His & Hers"}]},
         {"kind": "ai", "text": "उस पर आपकी फ़ोटो या कोई *ख़ास तारीख़*, जैसे पहली मुलाक़ात की।",
          "prompt": "a polaroid photo of a couple seen from behind at the sea, lying on a wooden table next to a small calendar with a circled date, warm light, no readable text"},
         {"kind": "ai", "text": "एक गिफ़्ट, जो हर बार पहनने पर वो दिन *याद* दिलाएगा।",
          "prompt": "a couple seen from behind walking on a beach at dusk holding hands, both wearing hoodies with printed designs on the back, golden light"},
         {"kind": "cta", "text": CTA_TEXT}]},

    {"id": "team", "thumb": "टीम का नाम\n*पीठ पर*", "hook": "कॉलेज फ़ेस्ट, जिम ग्रुप या ऑफ़िस टीम?",
     "caption": "College fest, gym squad ya office team? 🔥\nSabke liye same team hoodie, peeche aapki team ka naam. Ek piece bhi chalega, sau bhi!",
     "scenes": [
         {"kind": "ai", "text": "*कॉलेज फ़ेस्ट*, जिम ग्रुप या ऑफ़िस टीम?",
          "prompt": "a group of Indian college students seen from behind cheering in front of a festival stage, colourful lights and confetti, energetic",
          "fx": [{"type": "label", "text": "Team hoodies"}]},
         {"kind": "mockup", "text": "सबके लिए एक जैसी *टीम हुडी*, पीछे आपकी टीम का नाम।",
          "design": {"text": "SQUAD 2026", "emblem": "a fierce wolf head with lightning, bold sports team logo illustration, t-shirt print design, flat colours"},
          "color": 2},
         {"kind": "ai", "text": "और ख़ास बात, *कोई मिनिमम ऑर्डर नहीं*। एक पीस भी, सौ भी।",
          "prompt": "a row of friends seen from behind wearing matching navy hoodies with printed team designs on the back, standing on a sports field at golden hour",
          "fx": [{"type": "stamp", "text": "NO MINIMUM"}]},
         {"kind": "mockup", "text": "एक ही डिज़ाइन, और *हर किसी का साइज़* अलग।",
          "design": {"text": "SQUAD 2026"}, "color": 0, "fx": [{"type": "badge", "text": "S · M · L · XL · XXL"}]},
         {"kind": "cta", "text": "टीम ऑर्डर के लिए हमें *व्हाट्सऐप* कीजिए, या देखिए *alvaxpress dot store*।"}]},

    {"id": "pet", "thumb": "आपका पेट\n*आपके हुडी पर*", "hook": "आपका पेट आपकी जान है, है ना?",
     "caption": "Aapka pet aapki jaan hai na? 🐶❤️\nUski photo ab aapke hoodie par, har jagah aapke saath.",
     "scenes": [
         {"kind": "ai", "text": "आपका *पेट* आपकी जान है, है ना?",
          "prompt": "a happy golden retriever dog sitting on a sofa wearing a tiny party hat, cosy living room, soft warm light, cinematic",
          "fx": [{"type": "label", "text": "Pet lovers"}]},
         {"kind": "mockup", "text": "तो उसकी फ़ोटो रखिए *अपने हुडी पर*।",
          "design": {"text": "MY BEST FRIEND", "emblem": "a cute watercolor illustration of a golden retriever dog face, t-shirt print design"},
          "color": 1},
         {"kind": "ai", "text": "बस उसकी *एक फ़ोटो* हमें व्हाट्सऐप कीजिए, बाक़ी हम संभाल लेंगे।",
          "prompt": "close-up of a smartphone camera taking a photo of a golden retriever sitting on a rug, warm home light, no readable text",
          "fx": [{"type": "badge", "text": "WhatsApp us"}]},
         {"kind": "ai", "text": "अब वो हर जगह *आपके साथ*।",
          "prompt": "a person seen from behind wearing a hoodie with a dog illustration printed on the back, walking a golden retriever in a park at sunrise"},
         {"kind": "cta", "text": CTA_TEXT}]},

    {"id": "pod", "thumb": "सिर्फ़ 1 पीस?\n*हाँ, बनेगा*", "hook": "प्रिंट ऑन डिमांड क्या होता है?",
     "caption": "Print on demand kya hota hai? 🖨️\nAapka order aata hai, tabhi aapka piece print hota hai. Sirf 1 piece bhi order kar sakte ho, no waste, DTF print.",
     "scenes": [
         {"kind": "ai", "text": "बड़े ब्रांड हज़ारों कपड़े *पहले ही बना लेते हैं*, चाहे कोई ख़रीदे या नहीं।",
          "prompt": "a huge warehouse with tall piles of folded unsold t-shirts up to the ceiling, dim light, dust in the air, wasteful mood",
          "fx": [{"type": "label", "text": "Old way"}]},
         {"kind": "ai", "text": "*प्रिंट ऑन डिमांड* में उल्टा होता है। आपका ऑर्डर आता है, तभी आपका पीस छपता है।",
          "prompt": "a modern film printer printing a colourful design in a clean small print studio, close-up, warm light, no text",
          "fx": [{"type": "label", "text": "Print on demand"}]},
         {"kind": "mockup", "text": "यानी आप *सिर्फ़ एक पीस* भी ऑर्डर कर सकते हैं, अपने डिज़ाइन के साथ।",
          "design": {"text": "ONE OF ONE", "emblem": "a bold geometric number one inside a circle badge, streetwear t-shirt print design, flat colours"},
          "color": 1, "fx": [{"type": "counter", "from": 0, "to": 1, "unit": "PIECE"}]},
         {"kind": "ai", "text": "प्रिंट होता है *डीटीएफ* तकनीक से, गहरे रंग और लंबे समय तक टिकने वाला।",
          "prompt": "a heat press machine pressing a vivid print onto a black hoodie, a little steam, close-up, studio light",
          "fx": [{"type": "label", "text": "DTF print"}]},
         {"kind": "cta", "text": CTA_TEXT}]},

    {"id": "how", "thumb": "कस्टम हुडी\n*ऐसे ऑर्डर करें*", "hook": "अपना कस्टम हुडी कैसे बनवाएँ?",
     "caption": "Apna custom hoodie kaise banwayein? 👇\n1️⃣ WhatsApp par photo, naam ya idea bhejiye\n2️⃣ Hum design ka mockup bhejenge\n3️⃣ Pasand aaye toh order, UPI ya COD",
     "scenes": [
         {"kind": "ai", "text": "अपना *कस्टम हुडी* कैसे बनवाएँ? बस तीन स्टेप।",
          "prompt": "a stack of neatly folded black, beige and navy hoodies on a wooden table in a bright small print studio, soft daylight",
          "fx": [{"type": "label", "text": "Custom order"}]},
         {"kind": "ai", "text": "पहला, हमें *व्हाट्सऐप* पर अपनी फ़ोटो, नाम या आइडिया भेजिए।",
          "prompt": "close-up of hands holding a smartphone showing a chat app sending a photo of a folded black hoodie, no people on the screen, cosy room, warm light, no readable text",
          "fx": [{"type": "badge", "text": "Step 1 · WhatsApp"}]},
         {"kind": "mockup", "text": "दूसरा, हम आपको डिज़ाइन का *मॉकअप* भेजेंगे, प्रिंट से पहले।",
          "design": {"text": "MADE FOR YOU", "emblem": "a bold hand-drawn paint splash star, streetwear t-shirt print design, red and white"},
          "color": 0, "fx": [{"type": "badge", "text": "Step 2 · Mockup"}]},
         {"kind": "ai", "text": "तीसरा, पसंद आए तो ऑर्डर कीजिए, *यूपीआई या कैश ऑन डिलीवरी* से।",
          "prompt": "a delivery person seen from behind handing a parcel box at the door of an Indian home, evening light, happy mood, no text on the box",
          "fx": [{"type": "badge", "text": "Step 3 · Order"}, {"type": "stamp", "text": "COD"}]},
         {"kind": "cta", "text": CTA_TEXT}]},

    {"id": "faith", "thumb": "Faith. Fit.\n*Fearless.*", "hook": "Faith. Fit. Fearless. यही है अलवाएक्स।",
     "caption": "Faith. Fit. Fearless. 🦁\nApna mantra apni peeth par likhiye. Koi bhi font, koi bhi colour, aapki apni line.",
     "scenes": [
         {"kind": "ai", "text": "*Faith. Fit. Fearless.* यही है अलवाएक्स।",
          "prompt": "a man seen from behind training with heavy battle ropes in a dark gym, dramatic red light, sweat and dust, cinematic",
          "fx": [{"type": "label", "text": "AlvaX"}]},
         {"kind": "mockup", "text": "अपना *मंत्र* अपनी पीठ पर लिखिए।",
          "design": {"text": "FAITH. FIT. FEARLESS.", "emblem": "a bold lion head line-art illustration, t-shirt print design, black and red"},
          "color": 0},
         {"kind": "mockup", "text": "कोई भी *फ़ॉन्ट*, कोई भी रंग, आपकी अपनी लाइन।",
          "design": {"text": "NO LIMITS", "emblem": "a bold mountain peak with a rising sun, streetwear t-shirt print design, red and white"},
          "color": 2, "fx": [{"type": "badge", "text": "Your words"}]},
         {"kind": "ai", "text": "क्योंकि आपकी *कहानी* किसी और जैसी नहीं।",
          "prompt": "a woman seen from behind running up stadium steps at sunrise wearing a black hoodie with a printed design on the back, determined"},
         {"kind": "cta", "text": CTA_TEXT}]},
]
