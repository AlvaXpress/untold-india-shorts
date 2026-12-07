"""AlvaX "Design Yourself" Instagram reels: the stories they rotate through.

Scene kinds:
  ai      -> a cinematic AI picture ("prompt")
  mockup  -> the real AlvaX hoodie photo with a sample design printed in its real print area
             ("design": text + optional AI "emblem"; "pair": two colours side by side)
  screen  -> a real screenshot of alvax.in ("step": product | design | review)
  cta     -> the end card (logo, alvax.in, comment CUSTOM)
Voice text uses *stars* for the yellow keywords. People in AI pictures are always seen from behind.
"""

CTA_TEXT = "अपना पसंदीदा चुनिए *अलवा एक्स डॉट इन* पर। और कस्टम डिज़ाइन चाहिए, तो हमें *व्हाट्सऐप* कीजिए।"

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
         {"kind": "cta", "text": "टीम ऑर्डर के लिए हमें *व्हाट्सऐप* कीजिए, या देखिए *अलवा एक्स डॉट इन*।"}]},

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
     "caption": "Apna custom hoodie kaise banwayein? 👇\n1️⃣ WhatsApp par photo, naam ya idea bhejiye\n2️⃣ Hum design ka mockup bhejenge\n3️⃣ Pasand aaye toh order, UPI se · delivery poore India mein",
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
         {"kind": "ai", "text": "तीसरा, पसंद आए तो ऑर्डर कीजिए, *यूपीआई* से, डिलीवरी पूरे भारत में।",
          "prompt": "a delivery person seen from behind handing a parcel box at the door of an Indian home, evening light, happy mood, no text on the box",
          "fx": [{"type": "badge", "text": "Step 3 · Order"}, {"type": "stamp", "text": "ALL INDIA"}]},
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

# ---- print, fabric (GSM) and colour stories: facts from the store's own product list ----
MORE = [
    {"id": "dtf", "thumb": "हम प्रिंट\n*कैसे करते हैं*", "hook": "आपका डिज़ाइन हम कैसे प्रिंट करते हैं?",
     "tags": "#dtfprint #dtfprinting #howitsmade",
     "caption": "Hum aapka design kaise print karte hain? 🖨️\n1️⃣ Design DTF film par print hota hai\n2️⃣ Powder lagakar garam karke cure\n3️⃣ Heat press se kapde par\nResult: bright colours jo wash ke baad bhi tikte hain 💪",
     "scenes": [
         {"kind": "ai", "text": "आपका डिज़ाइन हम कैसे *प्रिंट* करते हैं? देखिए।",
          "prompt": "a small clean modern print studio with a wide film printer and a heat press machine on a workbench, warm light, cinematic, no text",
          "fx": [{"type": "label", "text": "Behind the scenes"}]},
         {"kind": "ai", "text": "पहले डिज़ाइन छपता है एक ख़ास *डीटीएफ फ़िल्म* पर, गहरे रंगों में।",
          "prompt": "close-up of a printer head printing a vivid colourful abstract design onto a clear transparent plastic film, macro photography, studio light, no text",
          "fx": [{"type": "badge", "text": "Step 1 · DTF film"}]},
         {"kind": "ai", "text": "फिर उस पर लगता है *पाउडर*, और गर्म करके उसे पक्का किया जाता है।",
          "prompt": "close-up of fine white powder being sprinkled over a freshly printed colourful design on clear film, macro, studio light, no text",
          "fx": [{"type": "badge", "text": "Step 2 · Powder + cure"}]},
         {"kind": "ai", "text": "अब *हीट प्रेस* से डिज़ाइन कपड़े पर दबाया जाता है।",
          "prompt": "a heat press machine closing down on a black hoodie lying flat, a little steam rising, close-up, dramatic studio light, no text",
          "fx": [{"type": "badge", "text": "Step 3 · Heat press"}]},
         {"kind": "mockup", "text": "फ़िल्म हटाइए, और तैयार है *चमकदार प्रिंट*, जो धुलाई के बाद भी टिकता है।",
          "design": {"text": "PRINTED WITH LOVE", "emblem": "a bold colourful paint splash heart, streetwear t-shirt print design, flat vivid colours"},
          "color": 0, "fx": [{"type": "stamp", "text": "DTF"}]},
         {"kind": "cta", "text": CTA_TEXT}]},

    {"id": "gsm", "thumb": "GSM\n*क्या होता है?*", "hook": "टी-शर्ट का जीएसएम क्या होता है?",
     "tags": "#gsm #fabricguide #tshirtquality",
     "caption": "GSM kya hota hai? 🤔\nGSM = 1 square metre kapde ka weight (grams). Jitna zyada GSM, utna mota kapda.\n👕 Regular tee: 180 GSM, 100% cotton\n🔥 Oversized tee: 220 GSM\n🧥 Hoodie: 320 GSM",
     "scenes": [
         {"kind": "ai", "text": "टी-शर्ट ख़रीदते वक़्त कभी *जीएसएम* देखा है?",
          "prompt": "close-up of a hand feeling the fabric of a stack of folded plain cotton t-shirts in different colours, soft daylight, no text",
          "fx": [{"type": "label", "text": "Fabric guide"}]},
         {"kind": "ai", "text": "जीएसएम मतलब, एक *स्क्वेयर मीटर* कपड़े का वज़न, ग्राम में। जितना ज़्यादा, उतना मोटा कपड़ा।",
          "prompt": "a neatly cut square piece of cotton fabric resting on a small digital kitchen scale on a wooden table, soft light, the display blurred, no readable text",
          "fx": [{"type": "badge", "text": "GSM = grams per m²"}]},
         {"kind": "ai", "text": "हमारी रेगुलर टी-शर्ट *180 जीएसएम*, सौ प्रतिशत कॉटन, रोज़ के लिए आरामदायक।",
          "prompt": "a plain white cotton t-shirt neatly folded on a light wooden table beside a small green plant, bright soft daylight, minimal, no text",
          "fx": [{"type": "counter", "from": 0, "to": 180, "unit": "GSM"}]},
         {"kind": "ai", "text": "ओवरसाइज़्ड टी *220 जीएसएम*, थोड़ी भारी और प्रीमियम फ़ील।",
          "prompt": "a young man seen from behind wearing a loose black oversized t-shirt with dropped shoulders, standing on a city rooftop at golden hour, no text",
          "fx": [{"type": "counter", "from": 0, "to": 220, "unit": "GSM"}]},
         {"kind": "mockup", "text": "और हुडी *320 जीएसएम*, मोटा और गरम, सर्दियों के लिए परफ़ेक्ट।",
          "design": {"text": "HEAVYWEIGHT", "emblem": "a bold vintage athletic badge with a lightning bolt, t-shirt print design, flat colours"},
          "color": 0, "fx": [{"type": "counter", "from": 0, "to": 320, "unit": "GSM"}]},
         {"kind": "cta", "text": CTA_TEXT}]},

    {"id": "colours", "thumb": "आपका रंग\n*कौन सा?*", "hook": "आपका फ़ेवरेट रंग कौन सा है?",
     "tags": "#colours #hoodieseason #streetwear",
     "caption": "Aapka favourite colour kaun sa hai? 🎨\nHoodies: Black, Beige, Navy\nT-shirts mein aur bhi: Maroon, Olive, Royal Blue aur bahut saare.\nComment mein apna colour batao 👇",
     "scenes": [
         {"kind": "ai", "text": "आपका *फ़ेवरेट रंग* कौन सा है?",
          "prompt": "rolls of colourful cotton fabric in maroon, olive green, navy, black, beige and royal blue stacked on shelves in a bright textile store, cinematic, no text",
          "fx": [{"type": "label", "text": "Pick your colour"}]},
         {"kind": "mockup", "text": "हमारे हुडी मिलते हैं *ब्लैक, बेज और नेवी* में।",
          "pair": [{"color": 0, "design": {"text": "ALVAX"}}, {"color": 1, "design": {"text": "ALVAX"}}, {"color": 2, "design": {"text": "ALVAX"}}]},
         {"kind": "ai", "text": "और टी-शर्ट में और भी रंग, *मरून, ऑलिव, रॉयल ब्लू*, और बहुत सारे।",
          "prompt": "a clothes rail with plain t-shirts on hangers in maroon, olive green, royal blue, black, white and yellow, bright boutique light, no text, no logos"},
         {"kind": "mockup", "text": "डार्क रंग हो या लाइट, आपका डिज़ाइन *हर रंग पर खिलता है*।",
          "design": {"text": "YOUR COLOUR", "emblem": "a bold rainbow paint brush stroke circle, streetwear t-shirt print design, vivid flat colours"},
          "color": 1, "fx": [{"type": "badge", "text": "Comment your colour"}]},
         {"kind": "cta", "text": CTA_TEXT}]},

    {"id": "oversized", "thumb": "ओवरसाइज़्ड\n*स्ट्रीट लुक*", "hook": "ओवरसाइज़्ड लुक चाहिए?",
     "tags": "#oversizedtshirt #streetwear #backprint",
     "caption": "Oversized look chahiye? 😎\nDrop shoulder, loose fit, 220 GSM ka mota kapda.\nPeeche bada back print, bilkul streetwear style 🔥",
     "scenes": [
         {"kind": "ai", "text": "*ओवरसाइज़्ड* लुक चाहिए?",
          "prompt": "a young Indian man seen from behind in a loose oversized t-shirt walking down a colourful city street at dusk, neon reflections, cinematic",
          "fx": [{"type": "label", "text": "Oversized tee"}]},
         {"kind": "ai", "text": "ड्रॉप शोल्डर, ढीला फ़िट, और *220 जीएसएम* का मोटा कपड़ा।",
          "prompt": "a black oversized t-shirt with dropped shoulders laid flat on a concrete floor, top view, soft studio light, no text",
          "fx": [{"type": "counter", "from": 0, "to": 220, "unit": "GSM"}]},
         {"kind": "ai", "text": "पीछे बड़ा सा *बैक प्रिंट*, बिल्कुल स्ट्रीटवियर स्टाइल।",
          "prompt": "a person seen from behind wearing a beige oversized t-shirt with a large colourful tiger illustration printed on the back, standing at a railway platform, golden hour",
          "fx": [{"type": "badge", "text": "Back print"}]},
         {"kind": "ai", "text": "कॉलेज हो, ट्रिप हो या *कैफ़े*, हर जगह कूल।",
          "prompt": "three friends seen from behind in oversized printed t-shirts sitting on the steps of a cafe terrace, warm evening light, relaxed"},
         {"kind": "cta", "text": CTA_TEXT}]},

    {"id": "winter", "thumb": "सर्दी आ गई\n*हुडी निकालो*", "hook": "सर्दी आ गई है!",
     "tags": "#winterwear #hoodieseason #winterfashion",
     "caption": "Sardi aa gayi! 🥶\n320 GSM ka mota hoodie, andar se soft.\nManali trip ho ya subah ki walk, apne design ke saath 🧥",
     "scenes": [
         {"kind": "ai", "text": "*सर्दी* आ गई है!",
          "prompt": "a foggy winter morning on a quiet Indian street, a person seen from behind in a hoodie holding a cup of chai, soft cold light, cinematic",
          "fx": [{"type": "label", "text": "Winter drop"}]},
         {"kind": "mockup", "text": "*320 जीएसएम* का मोटा हुडी, अंदर से मुलायम।",
          "design": {"text": "STAY WARM", "emblem": "a bold snow-capped mountain with a sun, streetwear t-shirt print design, flat colours"},
          "color": 0, "fx": [{"type": "counter", "from": 0, "to": 320, "unit": "GSM"}]},
         {"kind": "ai", "text": "मनाली ट्रिप हो या सुबह की *सैर*।",
          "prompt": "friends seen from behind in hoodies standing on a snowy hill in Himachal looking at pine forests and mountains, bright morning, cinematic"},
         {"kind": "mockup", "text": "और पीछे हो *आपका अपना डिज़ाइन*।",
          "design": {"text": "MOUNTAIN MODE", "emblem": "a bold pine tree and tent camping badge, vintage outdoor t-shirt print design, flat colours"},
          "color": 2},
         {"kind": "cta", "text": CTA_TEXT}]},

    {"id": "care", "thumb": "प्रिंट सालों\n*नया रखें*", "hook": "अपने प्रिंट को सालों तक नया रखना है?",
     "tags": "#laundrytips #printcare #clothcare",
     "caption": "Apna print saalon tak naya rakhna hai? ✨\n1️⃣ Ulta karke dhoiye\n2️⃣ Thande paani mein, bleach nahi\n3️⃣ Print par seedhi press nahi, ulti taraf se\nSave kar lo, kaam aayega 📌",
     "scenes": [
         {"kind": "ai", "text": "अपने प्रिंट को *सालों तक* नया रखना है?",
          "prompt": "a front-loading washing machine with a dark hoodie inside, bright clean laundry room, soft light, no text",
          "fx": [{"type": "label", "text": "Care tips"}]},
         {"kind": "ai", "text": "पहला, धोते वक़्त कपड़ा *उल्टा* करके धोइए।",
          "prompt": "close-up of hands turning a black hoodie inside out over a laundry basket, soft daylight, no text",
          "fx": [{"type": "badge", "text": "Tip 1 · Inside out"}]},
         {"kind": "ai", "text": "दूसरा, *ठंडे पानी* में धोइए, और ब्लीच से दूर रखिए।",
          "prompt": "a bucket of clear cold water with a hoodie soaking, droplets, blue soft light, close-up, no text",
          "fx": [{"type": "badge", "text": "Tip 2 · Cold wash"}]},
         {"kind": "ai", "text": "तीसरा, प्रिंट पर सीधी *इस्त्री* मत कीजिए, उल्टी तरफ़ से कीजिए।",
          "prompt": "an iron pressing the inside of a turned-out t-shirt on an ironing board, close-up, warm light, no text",
          "fx": [{"type": "badge", "text": "Tip 3 · Iron inside"}]},
         {"kind": "mockup", "text": "बस इतना, और आपका प्रिंट रहेगा *चमकदार*।",
          "design": {"text": "BUILT TO LAST", "emblem": "a bold shield with a star, streetwear t-shirt print design, flat colours"},
          "color": 1},
         {"kind": "cta", "text": CTA_TEXT}]},
]

# A new reel every day: a gift story, then a print/fabric/colour one, in turn.
_by = {x["id"]: x for x in CONCEPTS + MORE}
CONCEPTS = [_by[k] for k in ["papa", "dtf", "couple", "gsm", "team", "colours", "pet", "oversized",
                             "pod", "winter", "how", "care", "faith"]]

from hinglish import HINGLISH  # noqa: E402
for _c in CONCEPTS:
    _t, _caps = HINGLISH[_c["id"]]
    assert len(_caps) == len(_c["scenes"]), _c["id"]
    _c["cover"] = _t
    for _s, _cap in zip(_c["scenes"], _caps):
        _s["cap"] = _cap
